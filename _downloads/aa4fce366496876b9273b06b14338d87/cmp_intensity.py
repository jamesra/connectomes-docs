"""Sample RC1's molecular (CMP) channels inside each cell's soma, from the public tiles and OData service.

RC1 carries light-microscope sections probed for small molecules (GABA, glycine, glutamate, glutamine, taurine,
aspartate, and the activity marker AGB), registered to the electron microscope sections. Each such section's channel
images are served as a tile pyramid (a ``<Tileset>`` in the volume file) in that section's own mosaic space, the
space of a location's ``X`` and ``Y`` (not ``VolumeX`` and ``VolumeY``). So a soma drawn on a CMP section can be
sampled with no transform: read the tiles under the circle and average the pixels.

For every cell given, the script takes its largest location on each CMP section (its soma profile, when the soma
crosses that section and is at least ``--min-radius`` µm in radius), averages each channel's pixels inside a disc of
``--core`` times the location's radius around its centre, and ranks that mean against all tissue pixels of the same
section and channel (``Percentile``). The images were contrast-stretched and sharpened for display, section by
section (Anderson et al. 2011), so the raw 0-255 ``Mean`` is not comparable across sections or channels; the
percentile is a rank within one section and channel, not a concentration.

End caps. The first and the last section of RC1 (0 and 371) are CMP sections that carry few or no soma locations
of their own. They are registered to the volume like every other section, so the neighbouring electron microscope
section (1 for section 0, 370 for section 371) shows the same tissue 70 nm away. By default, a cell that has no soma
profile on an end section is sampled there at the position of its largest soma profile on that neighbour, carried into
the end section's own mosaic space: neighbour mosaic -> volume (the neighbour's slice-to-volume ``.stos``) -> end
section mosaic (the inverse of the end section's ``.stos``). Section 0 has no ``.stos`` in RC1's volume file; its
mosaic is used as it is, which the soma positions confirm (the mean channel intensity under all section-1 somata peaks
at zero offset). Section 371 is registered by a grid transform (``371-1_ctrl...stos``, as section 370 is): its mosaic
is rotated by about 180 degrees and shifted against the reference section, and a section-370 position taken as it
is lands a median 7 µm from the same tissue on section 371 (the mean intensity under uncarried positions peaks about
7 µm from zero offset), so it goes through both transforms. The radius is the neighbour location's, as it
is. The percentile is still the rank within the end section and channel. ``--no-end-caps`` samples each section only
at the cell's own locations on it. In ``rc1_cmp_samples.csv`` the column ``PositionSection`` is the section whose
location was used. A volume with CMP sections at its start and stop follows the same convention.

Usage::

    python cmp_intensity.py --cells 476 5107 6115 --out .
    python cmp_intensity.py --label "GAC Aii" --label RodBC --out . --figure
    python cmp_intensity.py --label CBb3 --label CBb3n --out . --no-end-caps

writes ``rc1_cmp_samples.csv`` (one row per cell, section and channel) and ``rc1_cmp_cells.csv`` (one row per cell,
the median percentile of each channel over its sections) and, with ``--figure``, ``rc1_cmp_cells.png``. Needs
``requests``, ``numpy``, ``pandas`` and ``pillow`` (``matplotlib`` too for ``--figure``) and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import io
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from PIL import Image

from compare_cell_class import TIMEOUT_SECONDS, chunks, class_cells, get_all

VIKINGXML = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
#: How many Newton steps invert a section's grid transform (it is piecewise affine, so a few are exact).
INVERSE_STEPS = 20
#: Tile pyramid level sampled (downsample 32: one pixel is 32 mosaic pixels, about 70 nm; the finest level the
#: CMP images have on every section).
LEVEL = 32
#: Coarser level used for the section's own pixel distribution (whole section in 16 tiles).
REFERENCE_LEVEL = 128
TILE = 256
#: Default smallest soma radius sampled, in µm; smaller profiles are processes.
MIN_RADIUS_UM = 2.0
#: Default share of the radius sampled: the core of the soma, away from its membrane and the blur of the optical image.
CORE = 0.6
#: Most tile rows and columns read per section when its pixels are gathered; the loop stops at the first missing
#: tile. Provisional: a cap above any section's tile grid at this level.
MAX_TILES_PER_AXIS = 64
#: One connection reused for every tile: about three times faster than a new connection per tile.
SESSION = requests.Session()


# [channels]
def cmp_sections(url: str = VIKINGXML) -> tuple[str, dict[int, dict[str, str]]]:
    """The volume's base URL and, per section number, its CMP channels: channel name -> tile folder URL.

    A channel is a ``<Tileset>`` whose name ends in ``.VikingTEM``; its tiles are
    ``<volume>/<section path>/<tileset path>/<level, 3 digits>/X<column>_Y<row>.png``.
    """
    reply = requests.get(url, timeout=TIMEOUT_SECONDS)
    reply.raise_for_status()
    volume = ET.fromstring(reply.content)
    base = volume.get("path").rstrip("/")
    sections: dict[int, dict[str, str]] = {}
    for section in volume.iter("Section"):
        channels = {tileset.get("name").removesuffix(".VikingTEM"):
                    f"{base}/{section.get('Path')}/{tileset.get('path')}"
                    for tileset in section.findall("Tileset") if tileset.get("name", "").endswith(".VikingTEM")}
        if channels:
            sections[int(section.get("Number"))] = channels
    return base, sections
# [/channels]


# [transforms]
class Grid:
    """A grid ``.stos``: a regular lattice over a section's mosaic, each node paired with its volume position.

    Two triangles per lattice cell, as Viking builds them. ``forward`` maps mosaic -> volume; ``inverse`` maps back.
    """

    def __init__(self, text: str, spacing: float):
        parts = text.splitlines()[6].split()
        if parts[0].lower() != "gridtransform_double_2_2":
            raise ValueError(f"not a grid transform: {parts[0]}")
        values: dict[str, list[float]] = {}
        i = 1
        while i + 1 < len(parts):
            n = int(float(parts[i + 1]))
            values[parts[i]] = [float(v) for v in parts[i + 2: i + 2 + n]]
            i += 2 + n
        fp = values["fp"]
        self.w, self.h = int(round(fp[2])) + 1, int(round(fp[1])) + 1
        self.width, self.height = fp[5] * spacing, fp[6] * spacing
        self.control = np.array(values["vp"]).reshape(-1, 2) * spacing

    def forward(self, pts: np.ndarray) -> np.ndarray:
        fx = pts[:, 0] / self.width * (self.w - 1)
        fy = pts[:, 1] / self.height * (self.h - 1)
        ix = np.clip(np.floor(fx).astype(int), 0, self.w - 2)
        iy = np.clip(np.floor(fy).astype(int), 0, self.h - 2)
        tx, ty = (fx - ix)[:, None], (fy - iy)[:, None]
        c = self.control
        bl, br = c[ix + iy * self.w], c[ix + 1 + iy * self.w]
        tl, tr = c[ix + (iy + 1) * self.w], c[ix + 1 + (iy + 1) * self.w]
        return np.where((tx + ty) <= 1.0, bl + tx * (br - bl) + ty * (tl - bl),
                        tr + (1 - tx) * (tl - tr) + (1 - ty) * (br - tr))

    def inverse(self, volume: np.ndarray) -> np.ndarray:
        """Mosaic position of each volume position (Newton's method; the transform can rotate by 180 degrees)."""
        m = volume.copy()
        for _ in range(INVERSE_STEPS):
            f = self.forward(m)
            a, b = self.forward(m + [1.0, 0.0]) - f, self.forward(m + [0.0, 1.0]) - f
            det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
            r = volume - f
            m = m + np.stack([(r[:, 0] * b[:, 1] - r[:, 1] * b[:, 0]) / det,
                              (a[:, 0] * r[:, 1] - a[:, 1] * r[:, 0]) / det], axis=1)
        return m


def volume_transforms(sections: set[int], url: str = VIKINGXML) -> dict[int, Grid | None]:
    """The given sections' mosaic -> volume transforms in the volume's default ``StosGroup``.

    A section without a ``.stos`` (the reference section, and RC1's section 0) is left out: its mosaic is its volume
    space.
    """
    volume = ET.fromstring(requests.get(url, timeout=TIMEOUT_SECONDS).content)
    base = volume.get("path").rstrip("/")
    groups = list(volume.iter("StosGroup"))
    group = next((g for g in groups if g.get("Name") == volume.get("DefaultStosGroup")), groups[0])
    folder = f"{base}/{group.get('zip').removesuffix('.zip')}"
    result: dict[int, Grid | None] = {}
    for stos in group.iter("stos"):
        if int(stos.get("mappedSection")) not in sections:
            continue
        reply = requests.get(f"{folder}/{stos.get('path')}", timeout=TIMEOUT_SECONDS)
        reply.raise_for_status()
        result[int(stos.get("mappedSection"))] = Grid(reply.text, float(stos.get("pixelspacing", 1)))
    return result


def carry(points: np.ndarray, source: int, target: int, transforms: dict[int, Grid | None]) -> np.ndarray:
    """Mosaic positions on section ``source`` as mosaic positions on section ``target``, through the volume."""
    if transforms.get(source) is not None:
        points = transforms[source].forward(points)
    if transforms.get(target) is not None:
        points = transforms[target].inverse(points)
    return points
# [/transforms]


@lru_cache(maxsize=4096)
def tile(folder: str, level: int, column: int, row: int) -> np.ndarray | None:
    """One 256 x 256 tile as 8-bit grey values, or None where the pyramid has no tile."""
    reply = SESSION.get(f"{folder}/{level:03d}/X{column:03d}_Y{row:03d}.png", timeout=TIMEOUT_SECONDS)
    if reply.status_code == 404:
        return None
    reply.raise_for_status()
    return np.asarray(Image.open(io.BytesIO(reply.content)).convert("L"))


# [sample]
def disc_pixels(folder: str, x: float, y: float, radius: float, level: int = LEVEL) -> np.ndarray:
    """The pixel values inside a disc given in mosaic pixels (centre ``x``, ``y``), read from the tiles under it."""
    cx, cy, r = x / level, y / level, max(radius / level, 1.0)
    values = []
    for column in range(int((cx - r) // TILE), int((cx + r) // TILE) + 1):
        for row in range(int((cy - r) // TILE), int((cy + r) // TILE) + 1):
            image = tile(folder, level, column, row)
            if image is None:
                continue
            py, px = np.mgrid[0:TILE, 0:TILE]
            inside = (px + column * TILE + 0.5 - cx) ** 2 + (py + row * TILE + 0.5 - cy) ** 2 <= r * r
            values.append(image[inside])
    return np.concatenate(values) if values else np.array([], dtype=np.uint8)
# [/sample]


@lru_cache(maxsize=64)
def reference(folder: str, level: int = REFERENCE_LEVEL) -> np.ndarray:
    """Sorted tissue pixel values of one section and channel: the whole image, without the empty border.

    Outside the tissue the images are 0, and some have a band of 255 at their right and bottom edges; rows and
    columns holding nothing but those two values are left out, and so is every remaining 0.
    """
    rows = []
    for row in range(MAX_TILES_PER_AXIS):
        tiles = []
        for column in range(MAX_TILES_PER_AXIS):
            image = tile(folder, level, column, row)
            if image is None:
                break
            tiles.append(image)
        if not tiles:
            break
        rows.append(np.hstack(tiles))
    width = min(r.shape[1] for r in rows)
    whole = np.vstack([r[:, :width] for r in rows])
    blank = (whole == 0) | (whole == 255)
    keep = ~blank.all(axis=1)[:, None] & ~blank.all(axis=0)[None, :] & (whole > 0)
    return np.sort(whole[keep])


# [cells]
def soma_profiles(cells: list[int], sections: list[int], min_radius_px: float) -> pd.DataFrame:
    """Each cell's largest location on each CMP section, if its radius is at least ``min_radius_px`` mosaic pixels."""
    rows = []
    z_list = ",".join(map(str, sections))
    for chunk in chunks(cells):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk}) and Z in ({z_list}) "
                                                 f"and Radius ge {min_radius_px:.0f}",
                                      "$select": "ID,ParentID,Z,X,Y,Radius"})
    table = pd.DataFrame(rows, columns=["ID", "ParentID", "Z", "X", "Y", "Radius"])
    table = table.sort_values("Radius", ascending=False).drop_duplicates(["ParentID", "Z"])
    return table.rename(columns={"ID": "Location", "ParentID": "Cell", "Z": "Section"}).sort_values(["Cell", "Section"])
# [/cells]


# [endcaps]
def end_caps(profiles: pd.DataFrame, sections: dict[int, dict[str, str]], cells: list[int], min_radius_px: float,
             url: str = VIKINGXML) -> pd.DataFrame:
    """Soma profiles for the volume's end CMP sections, taken from the neighbouring section.

    For the first and the last section of the volume, when it is a CMP section: every cell without a profile of its
    own there gets its largest profile on the neighbouring section (the second and the second to last), carried
    into the end section's mosaic space. ``Section`` is the CMP section, ``PositionSection`` the neighbour.
    """
    volume = ET.fromstring(requests.get(url, timeout=TIMEOUT_SECONDS).content)
    numbers = sorted(int(s.get("Number")) for s in volume.iter("Section"))
    neighbours = {end: near for end, near in ((numbers[0], numbers[1]), (numbers[-1], numbers[-2]))
                  if end in sections}
    if not neighbours:
        return profiles.iloc[0:0]
    transforms = volume_transforms(set(neighbours) | set(neighbours.values()), url)
    found = soma_profiles(cells, sorted(set(neighbours.values())), min_radius_px)
    rows = []
    for end, near in neighbours.items():
        own = set(profiles.loc[profiles["Section"] == end, "Cell"])
        use = found[(found["Section"] == near) & ~found["Cell"].isin(own)].copy()
        if use.empty:
            continue
        use[["X", "Y"]] = carry(use[["X", "Y"]].to_numpy(float), near, end, transforms)
        use["PositionSection"] = near
        use["Section"] = end
        rows.append(use)
    return pd.concat(rows) if rows else profiles.iloc[0:0]
# [/endcaps]


# [measure]
def cmp_samples(cells: list[int], min_radius_um: float = MIN_RADIUS_UM, core: float = CORE,
                use_end_caps: bool = True) -> pd.DataFrame:
    """One row per cell, CMP section and channel: the soma core's mean grey value and its percentile in the section.

    With ``use_end_caps`` (the default), a cell without a soma profile on the volume's first or last section, when
    that is a CMP section, is sampled there at its largest profile on the neighbouring section (see the module text).
    """
    nm_per_px = get_all("Scale()")[0]["X"]["Value"]
    _, sections = cmp_sections()
    min_radius_px = min_radius_um * 1000 / nm_per_px
    profiles = soma_profiles(cells, sorted(sections), min_radius_px)
    profiles["PositionSection"] = profiles["Section"]
    if use_end_caps:
        profiles = pd.concat([profiles, end_caps(profiles, sections, cells, min_radius_px)])
    rows = []
    for loc in profiles.itertuples():
        for channel, folder in sorted(sections[loc.Section].items()):
            values = disc_pixels(folder, loc.X, loc.Y, core * loc.Radius)
            if values.size == 0:
                continue
            mean = float(values.mean())
            ref = reference(folder)
            rows.append({"Cell": loc.Cell, "Location": loc.Location, "Section": loc.Section,
                         "PositionSection": loc.PositionSection, "Channel": channel,
                         "Radius_um": round(loc.Radius * nm_per_px / 1000, 2), "Pixels": int(values.size),
                         "Mean": round(mean, 1),
                         "Percentile": round(100 * np.searchsorted(ref, mean) / ref.size, 1)})
    return pd.DataFrame(rows, columns=["Cell", "Location", "Section", "PositionSection", "Channel", "Radius_um",
                                       "Pixels", "Mean", "Percentile"])
# [/measure]


def per_cell(samples: pd.DataFrame, labels: pd.Series) -> pd.DataFrame:
    """One row per cell: its label and the median percentile of each channel over the sections where it was sampled."""
    table = samples.pivot_table(index="Cell", columns="Channel", values="Percentile", aggfunc="median").round(1)
    table.insert(0, "Sections", samples.groupby("Cell")["Section"].apply(lambda s: " ".join(map(str, sorted(set(s))))))
    table.insert(0, "Label", labels.reindex(table.index))
    return table


def draw(table: pd.DataFrame, path: Path) -> None:
    """One panel per channel: each cell's percentile, grouped by label.

    A channel is drawn only when at least two labels have three or more cells on it; the others are in the table.
    """
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    import matplotlib.pyplot as plt

    named = table.assign(Label=table["Label"].fillna("(no label)"))
    channels = [c for c in table.columns if c not in ("Label", "Sections")
                and (named.groupby("Label")[c].count() >= 3).sum() >= 2]
    labels = sorted(named["Label"].unique(), key=str.lower)
    markers = "osD^v<>Ph*X"
    colours = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000", "#F0E442"]
    fig, axes = plt.subplots(len(channels), 1, figsize=(7.5, 1.5 + 1.6 * len(channels)), sharex=True, squeeze=False)
    rng = np.random.default_rng(0)
    for ax, channel in zip(axes[:, 0], channels):
        for i, label in enumerate(labels):
            values = table.loc[table["Label"].fillna("(no label)") == label, channel].dropna()
            ax.scatter(values, i + rng.uniform(-0.15, 0.15, len(values)), s=28, marker=markers[i % len(markers)],
                       color=colours[i % len(colours)], alpha=0.8)
        ax.set_yticks(range(len(labels)), labels, fontsize=10)
        ax.set_ylim(-0.6, len(labels) - 0.4)
        ax.set_title(channel, loc="left", fontsize=11)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1, 0].set_xlim(0, 100)
    axes[-1, 0].set_xlabel("soma core, percentile of the section's tissue pixels (one point per cell)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cells", type=int, nargs="*", default=[], help="cell IDs")
    parser.add_argument("--label", action="append", default=[], help="every cell with this label (repeatable)")
    parser.add_argument("--min-radius", type=float, default=MIN_RADIUS_UM,
                        help=f"smallest soma radius sampled, µm (default {MIN_RADIUS_UM:g})")
    parser.add_argument("--core", type=float, default=CORE,
                        help=f"share of the radius sampled around the centre (default {CORE:g})")
    parser.add_argument("--no-end-caps", action="store_true",
                        help="do not sample the first and last section at the neighbouring section's soma positions")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the cells by label (needs matplotlib)")
    args = parser.parse_args()
    labels = pd.Series(dtype=object)
    for label in args.label:
        labels = pd.concat([labels, class_cells(label)["Label"]])
    if args.cells:
        rows = []
        for chunk in chunks(args.cells):
            rows += get_all("Structures", {"$filter": f"ID in ({chunk})", "$select": "ID,Label"})
        labels = pd.concat([labels, pd.DataFrame(rows, columns=["ID", "Label"]).set_index("ID")["Label"]])
    if labels.empty:
        parser.error("give --cells or --label")
    labels = labels[~labels.index.duplicated()]
    samples = cmp_samples(labels.index.tolist(), args.min_radius, args.core, not args.no_end_caps)
    if samples.empty:
        raise SystemExit(f"none of the {len(labels)} cells has a soma profile of radius >= {args.min_radius:g} µm "
                         "on a CMP section")
    table = per_cell(samples, labels)
    args.out.mkdir(parents=True, exist_ok=True)
    samples.to_csv(args.out / "rc1_cmp_samples.csv", index=False)
    table.to_csv(args.out / "rc1_cmp_cells.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.max_rows", 60):
        print(f"{len(table)} of {len(labels)} cells have a soma on a CMP section; percentile per channel:")
        print(table)
    print(f"wrote rc1_cmp_samples.csv and rc1_cmp_cells.csv in {args.out}")
    if args.figure:
        draw(table, args.out / "rc1_cmp_cells.png")
        print(f"wrote {args.out / 'rc1_cmp_cells.png'}")


if __name__ == "__main__":
    main()
