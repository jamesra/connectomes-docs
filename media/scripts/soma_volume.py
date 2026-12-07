"""Measure soma volume from the cross-sections drawn on each section (Cavalieri), and how much circles inflate it.

Reads Viking's public, read-only OData service for RC1; no account is needed. RC1's sections run parallel to the
retinal layers, so each section cuts a soma en face. On each section an annotator drew the soma as a circle or an
outline (a polygon traced along the membrane). Cavalieri's principle gives the volume of any shape cut into parallel
slices a known distance apart: the sum of the slices' areas times their spacing (Gundersen and Jensen 1987). With
every section of a soma drawn, the sum is exact apart from how well each drawn shape matches the soma.

``soma_volumes(label)`` measures, per cell of one class:

* ``Volume_um3``: the soma's volume, sum of area x spacing over the soma's sections. The soma is the run of sections
  around its widest cross-section where the cell stays at least half as wide (``soma_size.height_run``); on each
  section the widest circle or outline counts. A section drawn after a gap stands for the sections half-way to its
  neighbours, so a soma drawn on every third section is measured too;
* ``Sections``, ``Spacing``: how many sections of the run carry a shape, and the median step between them;
* ``CircleShare``: the share of the volume that comes from circles rather than outlines;
* ``Sphere_um3``: the volume of a sphere with the widest cross-section's diameter, the common shortcut, and
  ``SphereRatio``, that sphere against the Cavalieri volume;
* ``Keep``, ``Reason`` from ``soma_size.soma_table`` (soma cut by an end or the edge), and ``HeightOpen``: the run
  reaches the first or last section, so the volume is a lower bound.

``outline_inflation()`` measures what a circle would have added. For every outline of a cell in RC1 at least
``MIN_SOMA_UM`` wide (radius of the circle of equal area), it compares the outline's area with two circles drawn on
it: the **fitted circle** (centred on the outline, radius its mean distance to the outline, what a careful
annotator's circle approaches) and the **covering circle** (the smallest circle that holds the whole outline, what an
annotator drawing a circle to take in the whole soma draws). ``outlined_soma_volumes()`` sums them over the somata
traced with outlines, giving the volume each kind of circle would have measured.

Usage::

    python soma_volume.py --label "GAC Aii" --out . --figure

prints the summary and writes ``rc1_<label>_soma_volume.csv`` (one row per cell), ``rc1_outline_inflation.csv`` (one
row per outline), ``rc1_outlined_soma_volumes.csv`` (one row per soma traced with outlines) and, with ``--figure``,
``rc1_soma_volume.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``),
``soma_circle_agreement.py`` (the glia labels) and the scripts ``soma_size.py`` reads, in the same folder. Python 3.10
or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all
from edge_effects import nm_per_px
from soma_circle_agreement import GLIA, NO_CLASS
from soma_size import HEIGHT_SHARE, cross_sections, height_run, soma_table
from z_truncation import MIN_SOMA_UM, volume_ends

#: Outline shapes: polygon (4) and smoothed outline (6). Circles are 1.
OUTLINE_SHAPES = (4, 6)
#: A soma counts as traced with outlines when at least this share of its volume comes from outlines.
OUTLINED_SHARE = 0.9


# [cavalieri]
def cavalieri_weights(z: np.ndarray) -> np.ndarray:
    """Sections each drawn section stands for: half-way to each neighbour; an end one as far beyond as before it.

    With every section drawn every weight is 1, and with every k-th section drawn every weight is k: the volume is
    then Cavalieri's spacing x sum of areas (Gundersen and Jensen 1987).
    """
    z = np.sort(np.asarray(z, dtype=float))
    if len(z) == 1:
        return np.ones(1)
    gaps = np.diff(z)
    before = np.concatenate([[gaps[0]], gaps])
    after = np.concatenate([gaps, [gaps[-1]]])
    return (before + after) / 2


def soma_run(profile: pd.DataFrame) -> pd.DataFrame:
    """The sections of one cell's soma: around its widest cross-section, at least half as wide, gaps stepped over."""
    widest = profile.loc[profile["Radius_um"].idxmax()]
    low, high = height_run(profile, int(widest["Z"]), float(widest["Radius_um"]))
    run = profile[profile["Z"].between(low, high) & (profile["Radius_um"] >= HEIGHT_SHARE * widest["Radius_um"])]
    return run.sort_values("Z")


def slabs(run: pd.DataFrame, area_um2: pd.Series, dz_um: float) -> pd.Series:
    """Each drawn section's share of the Cavalieri volume (µm³): its area x the sections it stands for x thickness.

    Their sum is the volume.
    """
    return area_um2.loc[run.index] * cavalieri_weights(run["Z"].to_numpy()) * dz_um
# [/cavalieri]


# [volumes]
def soma_volumes(label: str, min_soma_um: float = MIN_SOMA_UM) -> pd.DataFrame:
    """One row per cell labelled exactly ``label``: Cavalieri soma volume, the sphere shortcut, and whether to keep."""
    table = soma_table(label, min_soma_um)
    dz = volume_ends()[2]
    sections = cross_sections(table.index.tolist())
    sections["Area_um2"] = np.pi * sections["Radius_um"] ** 2
    rows = {}
    for cell, profile in sections.groupby("ParentID"):
        if table.loc[cell, "Reason"] == "no soma traced":
            continue
        run = soma_run(profile)
        slab = slabs(run, sections["Area_um2"], dz)
        rows[cell] = {"Volume_um3": slab.sum(), "Sections": len(run),
                      "Spacing": float(np.median(np.diff(run["Z"]))) if len(run) > 1 else np.nan,
                      "CircleShare": slab[run["TypeCode"] == 1].sum() / slab.sum()}
    out = table[["Label", "Diameter_um", "Height_um", "HeightOpen", "Keep", "Reason"]].join(
        pd.DataFrame.from_dict(rows, orient="index"))
    out["Sphere_um3"] = np.pi / 6 * out["Diameter_um"] ** 3
    out["SphereRatio"] = out["Sphere_um3"] / out["Volume_um3"]
    return out.round({"Volume_um3": 1, "Sphere_um3": 1, "SphereRatio": 2, "CircleShare": 2})
# [/volumes]


def ring(wkt: str) -> np.ndarray:
    """The outer ring of a POLYGON or CURVEPOLYGON's well-known text, as an (n, 2) array."""
    first = re.search(r"\(\s*\(?\s*([-\d.eE+ ,]+)\)", wkt.replace("CIRCULARSTRING", "").replace("COMPOUNDCURVE", ""))
    if not first:
        raise ValueError(f"no ring in {wkt[:60]!r}")
    points = np.array([[float(v) for v in pair.split()[:2]] for pair in first.group(1).split(",")])
    return points[:-1] if len(points) > 1 and np.allclose(points[0], points[-1]) else points


# [circles]
def covering_circle(points: np.ndarray) -> tuple[np.ndarray, float]:
    """The smallest circle holding every point (Welzl's algorithm, iterative); its centre and radius."""
    pts = points[np.random.default_rng(0).permutation(len(points))]

    def circle2(a, b):
        return (a + b) / 2, float(np.linalg.norm(a - b) / 2)

    def circle3(a, b, c):
        d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        if abs(d) < 1e-12:
            return max((circle2(p, q) for p, q in ((a, b), (a, c), (b, c))), key=lambda t: t[1])
        sa, sb, sc = a @ a, b @ b, c @ c
        centre = np.array([sa * (b[1] - c[1]) + sb * (c[1] - a[1]) + sc * (a[1] - b[1]),
                           sa * (c[0] - b[0]) + sb * (a[0] - c[0]) + sc * (b[0] - a[0])]) / d
        return centre, float(np.linalg.norm(a - centre))

    def inside(circle, p):
        return np.linalg.norm(p - circle[0]) <= circle[1] * (1 + 1e-9) + 1e-9

    circle = (pts[0], 0.0)
    for i in range(1, len(pts)):
        if inside(circle, pts[i]):
            continue
        circle = (pts[i], 0.0)
        for j in range(i):
            if inside(circle, pts[j]):
                continue
            circle = circle2(pts[i], pts[j])
            for k in range(j):
                if not inside(circle, pts[k]):
                    circle = circle3(pts[i], pts[j], pts[k])
    return circle


def fitted_radius(points: np.ndarray) -> float:
    """Mean distance from the outline's area centroid to the outline, sampled evenly along the outline."""
    closed = np.vstack([points, points[:1]])
    x, y = closed[:, 0], closed[:, 1]
    cross = x[:-1] * y[1:] - x[1:] * y[:-1]
    area = cross.sum() / 2
    centre = np.array([((x[:-1] + x[1:]) * cross).sum(), ((y[:-1] + y[1:]) * cross).sum()]) / (6 * area)
    seg = np.diff(closed, axis=0)
    length = np.linalg.norm(seg, axis=1)
    mid = closed[:-1] + seg / 2
    return float((np.linalg.norm(mid - centre, axis=1) * length).sum() / length.sum())
# [/circles]


# [inflation]
def outline_inflation(min_radius_um: float = MIN_SOMA_UM) -> pd.DataFrame:
    """Every outline of a cell in RC1 at least ``min_radius_um`` wide: its area and the two circles' areas (µm²)."""
    um = nm_per_px() / 1000
    rows = get_all("Locations", {"$filter": f"TypeCode in {OUTLINE_SHAPES} and Radius ge {min_radius_um / um:.0f}",
                                 "$select": "ID,ParentID,Z,Radius,TypeCode,MosaicShape"})
    shapes = pd.DataFrame(rows).set_index("ID")
    labels = []
    for chunk in chunks(shapes["ParentID"]):
        labels += get_all("Structures", {"$filter": f"TypeID eq 1 and ID in ({chunk})", "$select": "ID,Label"})
    labels = pd.DataFrame(labels, columns=["ID", "Label"]).set_index("ID")["Label"].fillna("").str.rstrip()
    shapes = shapes[shapes["ParentID"].isin(labels.index)].copy()  # cells only
    shapes["Label"] = shapes["ParentID"].map(labels)
    shapes["Group"] = np.select([shapes["Label"].isin(GLIA), shapes["Label"].isin(NO_CLASS)],
                                ["glia", "unlabelled"], default="neuron")
    shapes["Area_um2"] = np.pi * (shapes["Radius"] * um) ** 2  # Viking's Radius is sqrt(area / pi)
    fitted, covering = [], []
    for wkt in shapes["MosaicShape"].map(lambda shape: shape["Geometry"]["WellKnownText"]):
        points = ring(wkt)
        fitted.append(np.pi * (fitted_radius(points) * um) ** 2)
        covering.append(np.pi * (covering_circle(points)[1] * um) ** 2)
    shapes["Fitted_um2"], shapes["Covering_um2"] = fitted, covering
    shapes["FittedRatio"] = shapes["Fitted_um2"] / shapes["Area_um2"]
    shapes["CoveringRatio"] = shapes["Covering_um2"] / shapes["Area_um2"]
    return shapes.drop(columns=["MosaicShape", "Radius"]).round(3).sort_index()


def outlined_soma_volumes(shapes: pd.DataFrame, min_soma_um: float = MIN_SOMA_UM) -> pd.DataFrame:
    """Per soma traced with outlines: its Cavalieri volume from the outlines, and from either circle on each."""
    dz = volume_ends()[2]
    sections = cross_sections(shapes["ParentID"].unique().tolist())
    rows = {}
    for cell, profile in sections.groupby("ParentID"):
        if profile["Radius_um"].max() < min_soma_um:
            continue
        run = soma_run(profile)
        outlined = run.merge(shapes.reset_index(), on=["ParentID", "Z", "TypeCode"], how="left")
        outlined = outlined.sort_values("Area_um2").drop_duplicates("Z", keep="last").set_index("Z").loc[run["Z"]]
        area = pd.Series(np.pi * run["Radius_um"].to_numpy() ** 2, index=run.index)
        # An outline counts when it is the widest shape on its section and at least min_radius_um wide.
        is_outline = run["TypeCode"].isin(OUTLINE_SHAPES).to_numpy() & outlined["Area_um2"].notna().to_numpy()
        slab = slabs(run, area, dz)
        if slab[is_outline].sum() < OUTLINED_SHARE * slab.sum():
            continue
        fitted = area.where(~is_outline, outlined["Fitted_um2"].to_numpy())
        covering = area.where(~is_outline, outlined["Covering_um2"].to_numpy())
        mine = shapes[shapes["ParentID"] == cell]
        rows[cell] = {"Label": mine["Label"].iloc[0], "Group": mine["Group"].iloc[0], "Sections": len(run),
                      "Volume_um3": slab.sum(), "Fitted_um3": slabs(run, fitted, dz).sum(),
                      "Covering_um3": slabs(run, covering, dz).sum()}
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "ID"
    out["FittedRatio"] = out["Fitted_um3"] / out["Volume_um3"]
    out["CoveringRatio"] = out["Covering_um3"] / out["Volume_um3"]
    return out.round(2).sort_index()
# [/inflation]


def draw(volumes: pd.DataFrame, shapes: pd.DataFrame, path: Path) -> None:
    """Left: Cavalieri volume against the sphere shortcut. Right: area of each kind of circle against the outline."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 9.5))
    ax = axes[0]
    kept = volumes[volumes["Keep"] & (volumes["HeightOpen"] == False)].dropna(subset=["Volume_um3"])  # noqa: E712
    ax.scatter(kept["Volume_um3"], kept["Sphere_um3"], s=28, color="#2f6f4f",
               label=f"{kept['Label'].iloc[0]}: whole somata (n = {len(kept)})")
    top = float(max(kept["Volume_um3"].max(), kept["Sphere_um3"].max())) * 1.08
    ax.plot([0, top], [0, top], color="0.5", lw=1, ls="--", label="sphere = Cavalieri volume")
    ax.set_xlim(0, top)
    ax.set_ylim(0, top)
    ax.set_aspect("equal")
    ax.set_xlabel("Cavalieri volume: sum of drawn areas x 70 nm (µm³)")
    ax.set_ylabel("sphere with the widest diameter (µm³)")
    ax.set_title("soma volume: summed sections against the sphere shortcut", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper left")

    ax = axes[1]
    shapes = shapes[shapes["Group"] == "neuron"]
    bins = np.linspace(0.9, 3.0, 43)
    ax.hist(shapes["FittedRatio"].clip(upper=3), bins=bins, histtype="step", lw=1.8, color="#2f6f4f",
            label=f"fitted circle (median {shapes['FittedRatio'].median():.2f})")
    ax.hist(shapes["CoveringRatio"].clip(upper=3), bins=bins, histtype="step", lw=1.8, color="#c45a00",
            label=f"covering circle (median {shapes['CoveringRatio'].median():.2f})")
    ax.axvline(1, color="0.5", lw=1, ls="--")
    ax.set_xlabel("circle area / outline area (values above 3 shown at 3)")
    ax.set_ylabel("outlines")
    ax.set_title(f"{len(shapes)} outlines on RC1 neurons, at least {MIN_SOMA_UM:.0f} µm in radius: a circle on each",
                 fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper center")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help='cell class label, exactly as in RC1, e.g. "GAC Aii"')
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the volumes and the circle inflation")
    args = parser.parse_args()
    try:
        volumes = soma_volumes(args.label)
    except ValueError as error:
        parser.error(str(error))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{args.label.replace(' ', '_')}_soma_volume"
    volumes.to_csv(args.out / f"{stem}.csv")
    whole = volumes[volumes["Keep"] & (volumes["HeightOpen"] == False)].dropna(subset=["Volume_um3"])  # noqa: E712
    print(f"{args.label}: {len(volumes)} cells, {len(whole)} with a whole soma and a closed run of sections")
    for column in ("Volume_um3", "Sphere_um3", "SphereRatio", "CircleShare", "Sections"):
        values = whole[column]
        print(f"  {column}: median {values.median():.2f} (quartiles {values.quantile(0.25):.2f} to "
              f"{values.quantile(0.75):.2f})")
    shapes = outline_inflation()
    shapes.to_csv(args.out / "rc1_outline_inflation.csv")
    print(f"outlines at least {MIN_SOMA_UM} um in radius on cells: {len(shapes)} on {shapes['ParentID'].nunique()} "
          "cells; circle area / outline area, median (quartiles):")
    for group, rows in shapes.groupby("Group"):
        print(f"  {group}: {len(rows)} outlines on {rows['ParentID'].nunique()} cells; " + "; ".join(
            f"{column} {rows[column].median():.2f} ({rows[column].quantile(0.25):.2f} to "
            f"{rows[column].quantile(0.75):.2f})" for column in ("FittedRatio", "CoveringRatio")))
    somata = outlined_soma_volumes(shapes)
    somata.to_csv(args.out / "rc1_outlined_soma_volumes.csv")
    with pd.option_context("display.width", 200):
        print(f"somata traced with outlines: {len(somata)}")
        print(somata.to_string())
    print(f"wrote {stem}.csv, rc1_outline_inflation.csv and rc1_outlined_soma_volumes.csv in {args.out}")
    if args.figure:
        draw(volumes, shapes, args.out / "rc1_soma_volume.png")
        print("wrote rc1_soma_volume.png")


if __name__ == "__main__":
    main()
