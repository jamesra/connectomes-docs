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

Usage::

    python cmp_intensity.py --cells 476 5107 6115 --out .
    python cmp_intensity.py --label "GAC Aii" --label RodBC --out . --figure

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
    for row in range(64):
        tiles = []
        for column in range(64):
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


# [measure]
def cmp_samples(cells: list[int], min_radius_um: float = MIN_RADIUS_UM, core: float = CORE) -> pd.DataFrame:
    """One row per cell, CMP section and channel: the soma core's mean grey value and its percentile in the section."""
    nm_per_px = get_all("Scale()")[0]["X"]["Value"]
    _, sections = cmp_sections()
    profiles = soma_profiles(cells, sorted(sections), min_radius_um * 1000 / nm_per_px)
    rows = []
    for loc in profiles.itertuples():
        for channel, folder in sorted(sections[loc.Section].items()):
            values = disc_pixels(folder, loc.X, loc.Y, core * loc.Radius)
            if values.size == 0:
                continue
            mean = float(values.mean())
            ref = reference(folder)
            rows.append({"Cell": loc.Cell, "Location": loc.Location, "Section": loc.Section, "Channel": channel,
                         "Radius_um": round(loc.Radius * nm_per_px / 1000, 2), "Pixels": int(values.size),
                         "Mean": round(mean, 1),
                         "Percentile": round(100 * np.searchsorted(ref, mean) / ref.size, 1)})
    return pd.DataFrame(rows, columns=["Cell", "Location", "Section", "Channel", "Radius_um", "Pixels", "Mean",
                                       "Percentile"])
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
    samples = cmp_samples(labels.index.tolist(), args.min_radius, args.core)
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
