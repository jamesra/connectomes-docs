"""Measure the mosaic of one RC1 cell class: soma density, nearest-neighbour regularity and density recovery profile.

Reads Viking's public, read-only OData service for RC1; no account is needed. A cell's soma is the widest circle or
outline drawn on it (lines and points are not counted: their ``Radius`` is not a cross-section); cells whose widest
circle or outline is narrower than ``--min-soma-um`` (radius) were traced without their soma and are left out. Positions are the somata's ``VolumeX`` and ``VolumeY`` in µm, seen en face
(RC1's sections run parallel to the retinal layers).

The region is the volume's lateral edge from ``edge_effects.py``: the convex hull of every location marked Off Edge.
Two measures, each corrected for that edge:

* **Regularity index** (Wässle and Riemann 1978): the mean nearest-neighbour distance divided by its standard
  deviation. A soma closer to the edge than to its nearest neighbour may have a nearer neighbour beyond the edge,
  so it is left out as a reference cell (it still counts as a neighbour). The index of random points depends on
  their number and the region's shape (Cook 1996), so the script draws ``--runs`` random patterns with the same
  number of somata in the same region, once with no constraint and once with somata no closer than one soma
  diameter, and gives the share of random patterns at least as regular.
* **Density recovery profile** (Rodieck 1991): the density of other somata in rings around each soma. Each ring's
  area is counted only where it lies inside the region, so rings that cross the edge are not read as empty. From
  it, the effective radius (the radius of the empty zone around a soma) and the packing factor (that radius
  against the largest possible for the density, 1 for a perfect hexagonal array).

Usage::

    python mosaic_regularity.py --label "GAC Aii" --out . --figure

prints the measures and writes ``rc1_<label>_mosaic.csv`` (one row per soma), ``rc1_<label>_drp.csv`` (one row
per ring), ``rc1_<label>_no_soma.csv`` (the cells left out, at their widest location, furthest from a soma first)
and, with ``--figure``, ``rc1_<label>_mosaic.png``. OData compares labels without regard to case, so only
cells whose label is spelled exactly as given are kept. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib``
too for ``--figure``) and ``edge_effects.py`` with the scripts it reads (``compare_cell_class.py``,
``partner_classes.py``, ``morphometrics.py``, ``cable_distance.py``, ``synapse_density.py``, ``cell_skeleton.py``)
in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, class_cells, get_all, label_stem
from edge_effects import distance_inside, nm_per_px, volume_edge
from morphometrics import polygon_area

#: Smallest radius (µm) of a cell's widest circle or outline for it to count as a soma.
MIN_SOMA_UM = 2.0
#: Location shapes that have an area: circle (1), polygon (4) and smoothed outline (6).
AREA_TYPECODES = (1, 4, 6)
#: Width of the density recovery profile's rings (µm), and how far out they go.
BIN_UM = 5.0
MAX_UM = 60.0
#: Random patterns drawn for the baseline.
RUNS = 1000
#: Rejection-sampling attempts allowed per random point in ``random_inside`` before it gives up. PROVISIONAL: no
#: measurement behind 1000; a run that hits it would settle the value (it would stop with an error).
ATTEMPTS_PER_POINT = 1000
#: Points per µm of ring circumference used to measure how much of a ring lies inside the region.
RING_SAMPLES_PER_UM = 2.0


# [somata]
def somata(label: str, min_soma_um: float = MIN_SOMA_UM) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The somata of the cells labelled exactly ``label``, and the cells left out for having none."""
    cells = class_cells(label)
    cells = cells[cells["Label"] == label]  # OData's "eq" ignores case; keep the exact label only
    if cells.empty:
        raise ValueError(f"no cell is labelled {label!r}; labels are case- and space-sensitive")
    rows = []
    for chunk in chunks(cells.index):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})",
                                      "$select": "ParentID,VolumeX,VolumeY,Z,Radius,TypeCode"})
    rows = pd.DataFrame(rows, columns=["ParentID", "VolumeX", "VolumeY", "Z", "Radius", "TypeCode"])
    # The soma is the widest circle or outline; a line's Radius is half its length (Location.sql), not a
    # cross-section. A cell with no such shape keeps its widest location of any kind, with radius 0, as a spot.
    widest = rows.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    areas = rows[rows["TypeCode"].isin(AREA_TYPECODES)]
    largest = areas.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    largest = largest.reindex(widest.index).fillna({"Radius": 0}).combine_first(widest)
    um = nm_per_px() / 1000
    table = pd.DataFrame({"X_um": largest["VolumeX"] * um, "Y_um": largest["VolumeY"] * um,
                          "Z": largest["Z"], "Radius_um": largest["Radius"] * um}).round(2)
    table.index.name = "ID"
    has_soma = table["Radius_um"] >= min_soma_um
    left_out = table.reindex(cells.index.difference(table[has_soma].index))
    return table[has_soma].sort_index(), left_out
# [/somata]


def nearest(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each point's distance to its nearest other point, and that point's index."""
    d = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
    np.fill_diagonal(d, np.inf)
    return d.min(axis=1), d.argmin(axis=1)


# [regularity]
def regularity(points: np.ndarray, edge: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    """Edge-corrected regularity index: mean / SD of the nearest-neighbour distances of the reference somata.

    A reference soma lies further from the edge than from its nearest neighbour, so no nearer neighbour can be
    hidden beyond the edge. Returns the index, every soma's nearest-neighbour distance, and which are references.
    """
    nnd, _ = nearest(points)
    reference = distance_inside(points, edge) >= nnd
    kept = nnd[reference]
    index = float(kept.mean() / kept.std(ddof=1)) if len(kept) > 2 else float("nan")
    return index, nnd, reference
# [/regularity]


def random_inside(n: int, edge: np.ndarray, rng: np.random.Generator, min_distance: float = 0.0) -> np.ndarray:
    """``n`` uniform random points inside the convex region, none closer than ``min_distance`` to another."""
    low, high = edge.min(axis=0), edge.max(axis=0)
    points = np.empty((0, 2))
    for _ in range(ATTEMPTS_PER_POINT * n):
        candidate = rng.uniform(low, high, size=(1, 2))
        if distance_inside(candidate, edge)[0] < 0:
            continue
        if min_distance and len(points) and np.linalg.norm(points - candidate, axis=1).min() < min_distance:
            continue
        points = np.vstack([points, candidate])
        if len(points) == n:
            return points
    raise RuntimeError(f"could not place {n} points {min_distance:.1f} um apart in the region")


def empty_share(points: np.ndarray, edge: np.ndarray, radius: float, step: float = 2.0) -> float:
    """Share (%) of the region, on a ``step`` µm grid, further than ``radius`` from every point."""
    low, high = edge.min(axis=0), edge.max(axis=0)
    gx, gy = np.meshgrid(np.arange(low[0], high[0], step), np.arange(low[1], high[1], step))
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    grid = grid[distance_inside(grid, edge) >= 0]
    nearest_point = np.full(len(grid), np.inf)
    for p in points:
        nearest_point = np.minimum(nearest_point, np.linalg.norm(grid - p, axis=1))
    return float((nearest_point > radius).mean() * 100)


# [drp]
def ring_area_inside(centres: np.ndarray, edge: np.ndarray, radii: np.ndarray) -> np.ndarray:
    """Area (µm²) of each ring between consecutive ``radii`` around each centre that lies inside the region."""
    out = np.zeros((len(centres), len(radii) - 1))
    for k, (r0, r1) in enumerate(zip(radii[:-1], radii[1:])):
        r = (r0 + r1) / 2
        angles = np.linspace(0, 2 * np.pi, max(36, int(2 * np.pi * r * RING_SAMPLES_PER_UM)), endpoint=False)
        circle = np.column_stack([np.cos(angles), np.sin(angles)]) * r
        for i, c in enumerate(centres):
            inside = (distance_inside(c + circle, edge) >= 0).mean()
            out[i, k] = inside * np.pi * (r1 * r1 - r0 * r0)
    return out


def density_recovery_profile(points: np.ndarray, edge: np.ndarray, bin_um: float = BIN_UM,
                             max_um: float = MAX_UM) -> pd.DataFrame:
    """Density (somata per mm²) of other somata in rings around each soma, ring areas clipped to the region."""
    radii = np.arange(0, max_um + bin_um / 2, bin_um)
    d = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
    np.fill_diagonal(d, np.inf)
    counts = np.array([((d >= r0) & (d < r1)).sum() for r0, r1 in zip(radii[:-1], radii[1:])])
    area = ring_area_inside(points, edge, radii).sum(axis=0)
    return pd.DataFrame({"From_um": radii[:-1], "To_um": radii[1:], "Pairs": counts,
                         "Density_per_mm2": (counts / area * 1e6).round(1)})


@dataclass
class Packing:
    """Rodieck's measures from a density recovery profile."""

    density_per_mm2: float
    effective_radius_um: float
    maximal_radius_um: float
    packing_factor: float


def packing(drp: pd.DataFrame, density_per_mm2: float) -> Packing:
    """Effective radius, maximal radius and packing factor (Rodieck 1991).

    The empty zone is the rings, from the centre out, whose density stays below the mean density. Its volume is the
    number of somata missing there: the sum over those rings of (mean density - ring density) x full ring area. The
    effective radius is the radius of a disc holding that many somata at the mean density. The maximal radius is the
    spacing of a hexagonal array at the mean density; the packing factor is (effective / maximal radius)².
    """
    mean = density_per_mm2 / 1e6  # per µm²
    missing = 0.0
    for row in drp.itertuples():
        ring = row.Density_per_mm2 / 1e6
        if ring >= mean:
            break
        missing += (mean - ring) * np.pi * (row.To_um ** 2 - row.From_um ** 2)
    effective = float(np.sqrt(missing / (np.pi * mean)))
    maximal = float(np.sqrt(2 / (np.sqrt(3) * mean)))
    return Packing(round(density_per_mm2, 1), round(effective, 1), round(maximal, 1),
                   round((effective / maximal) ** 2, 2))
# [/drp]


# [measure]
def measure(label: str, min_soma_um: float = MIN_SOMA_UM, runs: int = RUNS, seed: int = 1,
            bin_um: float = BIN_UM, max_um: float = MAX_UM) -> dict:
    """Every measure for one class: the soma table, the profile, the packing and the random baselines."""
    table, left_out = somata(label, min_soma_um)
    if len(table) < 3:
        raise ValueError(f"{len(table)} somata of {label!r} with a radius of {min_soma_um} um or more; need 3")
    um = nm_per_px() / 1000
    edge = volume_edge() * um
    points = table[["X_um", "Y_um"]].to_numpy(float)
    index, nnd, reference = regularity(points, edge)
    table["Edge_um"] = distance_inside(points, edge).round(1)
    table["NND_um"] = nnd.round(1)
    table["Reference"] = reference
    # Cells left out with no soma, placed at their widest location: one far from every soma may be a missing soma.
    left_out = left_out.dropna(subset=["X_um"])
    spots = left_out[["X_um", "Y_um"]].to_numpy(float)
    left_out["Edge_um"] = distance_inside(spots, edge).round(1)
    left_out["NearestSoma_um"] = np.linalg.norm(spots[:, None, :] - points[None, :, :], axis=2).min(axis=1).round(1)
    area_um2 = polygon_area(edge)
    holes = empty_share(points, edge, float(np.median(nnd)))
    density = len(points) / area_um2 * 1e6
    drp = density_recovery_profile(points, edge, bin_um, max_um)
    diameter = float(2 * table["Radius_um"].median())
    rng = np.random.default_rng(seed)
    baselines = {}
    for name, spacing in (("random", 0.0), (f"random, somata {diameter:.1f} um apart", diameter)):
        baselines[name] = np.array([regularity(random_inside(len(points), edge, rng, spacing), edge)[0]
                                    for _ in range(runs)])
    return {"label": label, "table": table, "left_out": left_out, "edge": edge, "area_um2": area_um2,
            "holes": holes, "index": index, "drp": drp, "packing": packing(drp, density), "baselines": baselines}
# [/measure]


def report(result: dict) -> str:
    """The printed summary."""
    table, pk = result["table"], result["packing"]
    lines = [f"{result['label']}: {len(table)} somata kept, {len(result['left_out'])} cells left out with no soma; "
             f"region {result['area_um2'] / 1e6:.4f} mm2",
             f"density {pk.density_per_mm2} somata/mm2",
             f"nearest neighbour: median {table['NND_um'].median():.1f} um; "
             f"{int(table['Reference'].sum())} reference somata (further from the edge than from their neighbour)",
             f"regularity index {result['index']:.2f}"]
    for name, values in result["baselines"].items():
        lines.append(f"  {name}: median {np.median(values):.2f}, 95th percentile {np.percentile(values, 95):.2f}; "
                     f"{(values >= result['index']).mean():.3f} of {len(values)} patterns as regular or more")
    lines.append(f"{result['holes']:.0f} % of the region is further than the median nearest-neighbour distance from "
                 "every soma (near 0 for a class found everywhere; high: the class was not searched everywhere)")
    lines.append(f"effective radius {pk.effective_radius_um} um, maximal radius {pk.maximal_radius_um} um, "
                 f"packing factor {pk.packing_factor}")
    return "\n".join(lines)


def draw(result: dict, path: Path) -> None:
    """Map of the somata in the region, the density recovery profile, and the regularity against random patterns."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    table, edge, drp, pk = result["table"], result["edge"], result["drp"], result["packing"]
    fig, axes = plt.subplots(3, 1, figsize=(7.5, 13), gridspec_kw={"height_ratios": [1.3, 1, 1]})
    ax = axes[0]
    ring = np.vstack([edge, edge[:1]])
    ax.plot(ring[:, 0], ring[:, 1], color="0.4", lw=1, ls="--", label="volume edge (Off Edge marks)")
    ref = table["Reference"]
    ax.scatter(table.loc[ref, "X_um"], table.loc[ref, "Y_um"], s=28, color="#c45a00", marker="o",
               label="soma, reference")
    ax.scatter(table.loc[~ref, "X_um"], table.loc[~ref, "Y_um"], s=28, facecolors="none", edgecolors="#c45a00",
               marker="o", label="soma, nearer the edge than its neighbour")
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_xlabel("X (µm)")
    ax.set_ylabel("Y (µm)")
    ax.set_title(f"{result['label']}: {len(table)} somata, {pk.density_per_mm2:.0f} per mm²", fontsize=11)
    ax.legend(loc="upper left", fontsize=8, frameon=False, bbox_to_anchor=(0, -0.12), ncol=2)

    ax = axes[1]
    ax.bar(drp["From_um"], drp["Density_per_mm2"], width=drp["To_um"] - drp["From_um"], align="edge",
           color="#8fb3d9", edgecolor="white")
    ax.axhline(pk.density_per_mm2, color="black", lw=1, label=f"mean density {pk.density_per_mm2:.0f}/mm²")
    ax.axvline(pk.effective_radius_um, color="#c45a00", lw=1.5, ls="--",
               label=f"effective radius {pk.effective_radius_um} µm")
    ax.set_xlabel("distance from a soma (µm)")
    ax.set_ylabel("somata per mm²")
    ax.set_title("density recovery profile (rings clipped to the volume edge)", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="lower right")

    ax = axes[2]
    colours = ["#6b6b6b", "#2f6f4f"]
    bins = np.linspace(1, max(5.0, result["index"] + 0.5), 50)
    for (name, values), colour in zip(result["baselines"].items(), colours):
        ax.hist(values, bins=bins, histtype="step", lw=1.5, color=colour, label=name)
    ax.axvline(result["index"], color="#c45a00", lw=2, label=f"{result['label']}: {result['index']:.2f}")
    ax.set_xlabel("regularity index (mean / SD of nearest-neighbour distance)")
    ax.set_ylabel("random patterns")
    ax.set_title(f"same number of somata in the same region, {len(next(iter(result['baselines'].values())))} "
                 "patterns each", fontsize=11)
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help='cell class label, exactly as in RC1, e.g. "GAC Aii"')
    parser.add_argument("--min-soma-um", type=float, default=MIN_SOMA_UM,
                        help=f"smallest radius of a soma's widest circle, µm (default {MIN_SOMA_UM})")
    parser.add_argument("--bin-um", type=float, default=BIN_UM, help=f"ring width, µm (default {BIN_UM})")
    parser.add_argument("--max-um", type=float, default=MAX_UM, help=f"outermost ring, µm (default {MAX_UM})")
    parser.add_argument("--runs", type=int, default=RUNS, help=f"random patterns per baseline (default {RUNS})")
    parser.add_argument("--seed", type=int, default=1, help="seed of the random patterns (default 1)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the map, profile and baselines")
    args = parser.parse_args()
    try:
        result = measure(args.label, args.min_soma_um, args.runs, args.seed, args.bin_um, args.max_um)
    except ValueError as error:
        parser.error(str(error))
    print(report(result))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_{label_stem(args.label)}"
    result["table"].to_csv(f"{stem}_mosaic.csv")
    result["drp"].to_csv(f"{stem}_drp.csv", index=False)
    result["left_out"].sort_values("NearestSoma_um", ascending=False).to_csv(f"{stem}_no_soma.csv")
    print(f"wrote {stem.name}_mosaic.csv, {stem.name}_drp.csv and {stem.name}_no_soma.csv in {args.out}")
    if args.figure:
        draw(result, Path(f"{stem}_mosaic.png"))
        print(f"wrote {stem.name}_mosaic.png")


if __name__ == "__main__":
    main()
