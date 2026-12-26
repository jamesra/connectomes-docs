"""Test whether the somata of two RC1 cell classes are placed independently of each other.

Reads Viking's public, read-only OData service for RC1; no account is needed. Somata (the widest circle or outline
on each cell) and the region (the convex hull of every location marked Off Edge) come from ``mosaic_regularity.py``.

Two measures of how one class's somata sit relative to the other's:

* **Cross nearest-neighbour distance**: from each soma of one class to the nearest soma of the other, averaged over
  the somata further from the edge than from that neighbour (so no nearer one can hide beyond the edge). Both
  directions, ``--a`` to ``--b`` and ``--b`` to ``--a``.
* **Cross density recovery profile**: the density of ``--b`` somata in 5 µm rings around each ``--a`` soma, as a
  ratio of ``--b``'s mean density, with each ring's area counted only inside the region. 1 means ``--b`` somata
  are as common there as anywhere; below 1 near the centre, ``--b`` somata keep away from ``--a`` somata.

The null hypothesis keeps each class's own pattern and breaks only the relation between them: the ``--b`` pattern
is shifted as a whole by a random vector, 20 to 80 µm long in a random direction, and only the part of the region
covered both by the data and by the shifted data is used (the region intersected with its shifted copy). This is
the random shift test of Lotwick and Silverman (1982), with the window cut instead of wrapped round a torus, since
the region is not a rectangle. Each measure's p-value is two-sided: twice the smaller share of shifts at or beyond
the observed value on either side.

Usage::

    python class_independence.py --a "GAC Aii" --b CBb5 --out . --figure

prints the measures and writes ``rc1_<a>_x_<b>_cross.csv`` (one row per ring of the cross profile, with the
shifts' 2.5th and 97.5th percentiles) and with ``--figure`` ``rc1_<a>_x_<b>_cross.png``. Needs ``requests``,
``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``mosaic_regularity.py`` with the scripts it reads
(``edge_effects.py``, ``compare_cell_class.py``, ``partner_classes.py``, ``morphometrics.py``, ``cable_distance.py``,
``synapse_density.py``, ``cell_skeleton.py``) in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import label_stem
from edge_effects import distance_inside, nm_per_px, volume_edge
from morphometrics import polygon_area
from mosaic_regularity import BIN_UM, MAX_UM, MIN_SOMA_UM, RING_SAMPLES_PER_UM, somata
from stats_common import CI_HIGH_PCT, CI_LOW_PCT, PERM_TOLERANCE, SEED

#: Random shifts of the second pattern; the smallest possible p-value is 2 / (RUNS + 1).
RUNS = 1000
#: Length of the random shifts (µm). Shorter shifts keep part of the relation they should break; longer ones leave
#: too little of RC1's region (about 250 µm across) in common.
SHIFT_MIN_UM = 20.0
SHIFT_MAX_UM = 80.0


def intersect(polygon: np.ndarray, region: np.ndarray) -> np.ndarray:
    """The part of a convex ``polygon`` inside the convex, counter-clockwise ``region`` (Sutherland-Hodgman)."""
    out = polygon
    for a, b in zip(region, np.roll(region, -1, axis=0)):
        normal = np.array([b[1] - a[1], a[0] - b[0]])  # points out of a counter-clockwise polygon
        limit = float(normal @ a)
        kept = []
        for start, end in zip(out, np.roll(out, -1, axis=0)):
            start_in, end_in = normal @ start <= limit, normal @ end <= limit
            if start_in:
                kept.append(start)
            if start_in != end_in:
                t = (limit - normal @ start) / (normal @ (end - start))
                kept.append(start + t * (end - start))
        out = np.array(kept)
        if len(out) < 3:
            return np.empty((0, 2))
    return out


# [cross]
def cross_nnd(points: np.ndarray, others: np.ndarray, window: np.ndarray) -> float:
    """Mean distance from each of ``points`` to its nearest of ``others``, over the reference points only.

    A reference point lies further from the window's edge than from its nearest other point.
    """
    d = np.linalg.norm(points[:, None, :] - others[None, :, :], axis=2).min(axis=1)
    reference = distance_inside(points, window) >= d
    return float(d[reference].mean()) if reference.sum() >= 3 else float("nan")


def cross_profile(centres: np.ndarray, others: np.ndarray, window: np.ndarray, radii: np.ndarray) -> np.ndarray:
    """Density of ``others`` in each ring around the ``centres``, divided by their mean density in the window.

    Each ring's area counts only where it lies inside the window, so a ring that crosses the edge is not read as
    empty. 1 in every ring: the two patterns ignore each other.
    """
    d = np.linalg.norm(centres[:, None, :] - others[None, :, :], axis=2)
    counts = np.array([((d >= r0) & (d < r1)).sum() for r0, r1 in zip(radii[:-1], radii[1:])])
    area = np.zeros(len(radii) - 1)
    for k, (r0, r1) in enumerate(zip(radii[:-1], radii[1:])):
        r = (r0 + r1) / 2
        angles = np.linspace(0, 2 * np.pi, max(36, int(2 * np.pi * r * RING_SAMPLES_PER_UM)), endpoint=False)
        ring = (centres[:, None, :] + r * np.column_stack([np.cos(angles), np.sin(angles)])[None]).reshape(-1, 2)
        area[k] = (distance_inside(ring, window) >= 0).mean() * len(centres) * np.pi * (r1 * r1 - r0 * r0)
    density = len(others) / polygon_area(window)
    return counts / area / density


def measures(a: np.ndarray, b: np.ndarray, region: np.ndarray, shift: np.ndarray, radii: np.ndarray) -> np.ndarray:
    """Cross NND a to b, b to a, and the ring ratios, with ``b`` shifted by ``shift``.

    Only the window covered by both the data and the shifted data is used: the region and its shifted copy.
    """
    window = intersect(region + shift, region) if shift.any() else region
    moved = b + shift
    a_in, b_in = a[distance_inside(a, window) >= 0], moved[distance_inside(moved, window) >= 0]
    if min(len(a_in), len(b_in)) < 3:
        return np.full(2 + len(radii) - 1, np.nan)
    return np.r_[cross_nnd(a_in, b_in, window), cross_nnd(b_in, a_in, window),
                 cross_profile(a_in, b_in, window, radii)]


def shift_test(a: np.ndarray, b: np.ndarray, region: np.ndarray, runs: int = RUNS,
               seed: int = SEED, bin_um: float = BIN_UM, max_um: float = MAX_UM) -> tuple[np.ndarray, np.ndarray]:
    """The observed measures, and the same for ``runs`` random shifts of ``b`` (one row per shift)."""
    radii = np.arange(0, max_um + bin_um / 2, bin_um)
    rng = np.random.default_rng(seed)
    length = np.sqrt(rng.uniform(SHIFT_MIN_UM ** 2, SHIFT_MAX_UM ** 2, runs))  # uniform over the annulus' area
    angle = rng.uniform(0, 2 * np.pi, runs)
    shifts = np.column_stack([length * np.cos(angle), length * np.sin(angle)])
    observed = measures(a, b, region, np.zeros(2), radii)
    return observed, np.array([measures(a, b, region, s, radii) for s in shifts])


def two_sided(observed: np.ndarray, null: np.ndarray) -> np.ndarray:
    """Twice the smaller share of shifts at or beyond the observed value on either side, at most 1."""
    n = np.sum(~np.isnan(null), axis=0)
    low = (np.nansum(null <= observed + PERM_TOLERANCE, axis=0) + 1) / (n + 1)
    high = (np.nansum(null >= observed - PERM_TOLERANCE, axis=0) + 1) / (n + 1)
    return np.minimum(1.0, 2 * np.minimum(low, high))
# [/cross]


def load(label: str, min_soma_um: float) -> tuple[pd.DataFrame, int]:
    """The somata of ``label`` and how many of its cells have none."""
    table, left_out = somata(label, min_soma_um)
    if len(table) < 3:
        raise ValueError(f"{len(table)} somata of {label!r} with a radius of {min_soma_um} um or more; need 3")
    return table, len(left_out)


def draw(points: tuple[np.ndarray, np.ndarray], region: np.ndarray, profile: pd.DataFrame, null: np.ndarray,
         observed: np.ndarray, a: str, b: str, path: Path) -> None:
    """Map of both classes (top), the cross profile with the shifts' 95 % band (middle), the cross NND (bottom)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 1, figsize=(7.5, 13.5), gridspec_kw={"height_ratios": [1.5, 1.2, 0.8]})
    ax = axes[0]
    ring = np.vstack([region, region[:1]])
    ax.plot(ring[:, 0], ring[:, 1], color="0.4", lw=1, ls="--", label="volume edge (Off Edge marks)")
    ax.scatter(points[0][:, 0], points[0][:, 1], s=30, marker="o", color="#1b4f72", label=a)
    ax.scatter(points[1][:, 0], points[1][:, 1], s=34, marker="^", color="#c45a00", label=b)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_xlabel("X (µm)")
    ax.set_ylabel("Y (µm)")
    ax.set_title(f"{len(points[0])} {a} and {len(points[1])} {b} somata", fontsize=11)
    ax.legend(fontsize=9, frameon=False, loc="upper left", bbox_to_anchor=(0, -0.12), ncol=3)

    ax = axes[1]
    edges = np.r_[profile["From_um"].to_numpy(), profile["To_um"].iloc[-1]]
    ax.fill_between(edges, np.r_[profile["Shift2.5"], profile["Shift2.5"].iloc[-1]],
                    np.r_[profile["Shift97.5"], profile["Shift97.5"].iloc[-1]], step="post", color="0.82",
                    label="95 % of random shifts")
    ax.stairs(profile["Ratio"], edges, baseline=None, color="#c45a00", lw=2, label=f"{b} around {a}")
    ax.axhline(1, color="black", lw=0.8, ls="--")
    ax.set_xlabel(f"distance from a {a} soma (µm)")
    ax.set_ylabel(f"{b} density / mean density")
    ax.set_xlim(0, float(profile["To_um"].max()))
    ax.set_ylim(0, max(2.0, float(np.nanmax(profile[["Ratio", "Shift97.5"]].to_numpy())) * 1.1))
    ax.set_title("cross density recovery profile (rings clipped to the region)", fontsize=11)
    ax.legend(fontsize=9, frameon=False, loc="upper right")

    ax = axes[2]
    for row, name in enumerate([f"{a} to nearest {b}", f"{b} to nearest {a}"]):
        values = null[:, row][~np.isnan(null[:, row])]
        low, mid, high = np.percentile(values, [CI_LOW_PCT, 50, CI_HIGH_PCT])
        y = 1 - row
        ax.plot([low, high], [y, y], color="0.6", lw=8, solid_capstyle="butt")
        ax.plot([mid], [y], marker="|", color="0.25", ms=16)
        ax.plot([observed[row]], [y], marker="D", color="#c45a00", ms=9)
    ax.set_yticks([1, 0], [f"{a} to nearest {b}", f"{b} to nearest {a}"])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlabel("mean cross nearest-neighbour distance (µm)")
    ax.set_title("Orange: the somata. Grey: 95 % of random shifts, tick at their median", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help='first class label, exactly as in RC1, e.g. "GAC Aii"')
    parser.add_argument("--b", required=True, help="second class label, e.g. CBb5")
    parser.add_argument("--min-soma-um", type=float, default=MIN_SOMA_UM,
                        help=f"smallest radius of a soma's widest circle, µm (default {MIN_SOMA_UM})")
    parser.add_argument("--runs", type=int, default=RUNS, help=f"random shifts (default {RUNS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    if args.a == args.b:
        parser.error("give two different labels")
    region = volume_edge() * nm_per_px() / 1000
    try:
        (ta, left_a), (tb, left_b) = load(args.a, args.min_soma_um), load(args.b, args.min_soma_um)
    except ValueError as error:
        parser.error(str(error))
    both = ta.index.intersection(tb.index)
    if len(both):
        parser.error(f"{len(both)} cells carry both labels")
    a, b = (t[["X_um", "Y_um"]].to_numpy(float) for t in (ta, tb))
    observed, null = shift_test(a, b, region, args.runs)
    p = two_sided(observed, null)
    radii = np.arange(0, MAX_UM + BIN_UM / 2, BIN_UM)
    profile = pd.DataFrame({"From_um": radii[:-1], "To_um": radii[1:], "Ratio": observed[2:].round(3),
                            "Shift2.5": np.nanpercentile(null[:, 2:], CI_LOW_PCT, axis=0).round(3),
                            "Shift97.5": np.nanpercentile(null[:, 2:], CI_HIGH_PCT, axis=0).round(3),
                            "p": p[2:].round(4)})

    print(f"{args.a}: {len(a)} somata ({left_a} cells with no soma left out); "
          f"{args.b}: {len(b)} somata ({left_b} left out)")
    names = [f"mean distance {args.a} to nearest {args.b} (um)", f"mean distance {args.b} to nearest {args.a} (um)"]
    for k, name in enumerate(names):
        column = null[:, k][~np.isnan(null[:, k])]
        print(f"{name}: {observed[k]:.2f}; random shifts: median {np.median(column):.2f}, "
              f"95 % {np.percentile(column, CI_LOW_PCT):.2f} to {np.percentile(column, CI_HIGH_PCT):.2f}; p = {p[k]:.4f}")
    outside = profile[(profile["Ratio"] < profile["Shift2.5"]) | (profile["Ratio"] > profile["Shift97.5"])]
    print(f"rings outside the shifts' 95 % band: "
          f"{', '.join(f'{r.From_um:g}-{r.To_um:g} um' for r in outside.itertuples()) or 'none'} "
          f"of {len(profile)} (about 1 in 20 is expected by chance)")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(args.a)}_x_{label_stem(args.b)}"
    profile.to_csv(args.out / f"{stem}_cross.csv", index=False)
    print(f"wrote {args.out / f'{stem}_cross.csv'}")
    if args.figure:
        draw((a, b), region, profile, null, observed, args.a, args.b, args.out / f"{stem}_cross.png")
        print(f"wrote {args.out / f'{stem}_cross.png'}")


if __name__ == "__main__":
    main()
