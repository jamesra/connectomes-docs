"""Estimate how many cells per class a comparison of two RC1 cell classes needs, by simulation.

Reads Viking's public, read-only OData service for RC1; no account is needed. The script fits the crossed mixed model
of ``annotator_mixed_model.py`` to one contact type on two classes (by default the longest ribbon line of ``CBb5``
and ``CBb6``) and takes three variances from it: between cells, between annotators, and between contacts of one cell
and annotator. It then simulates many studies of ``n`` cells per class with a true difference between the classes,
tests each with one value per cell (Welch's t-test on each cell's mean log length), and counts how often the test
finds the difference at p < 0.05: the power.

Each simulated cell copies a real RC1 cell of the two classes: its number of contacts and the share of them each
anonymous annotator drew. Annotator effects are drawn once per simulated study and shared by every cell that
annotator worked on, as in the real volume.

* ``variance_components()``: the three variances and one template per real cell (contacts, annotator shares);
* ``simulate()``: power for each scenario, difference and number of cells per class;
* ``cells_needed()``: the fewest cells per class that reach the target power (80 %), per scenario and difference.

The scenarios:

* ``annotators as in RC1``: cells, annotators and contacts as the fit found them;
* ``annotator part removed``: the annotator variance set to 0, the best an analysis that models the annotator
  (``annotator_mixed_model.py``'s crossed model) could do;
* ``one annotator per class``: every cell of class a drawn by one annotator, every cell of class b by another. With
  no true difference, its power is the false-positive rate.

Usage::

    python class_sample_size.py --a CBb5 --b CBb6 --type "Ribbon Synapse" --out . --figure

prints the variances and the cells needed, and writes ``rc1_<a>_vs_<b>_<type>_power.csv`` (one row per scenario,
difference and number of cells), ``rc1_<a>_vs_<b>_<type>_cells_needed.csv`` and, with ``--figure``,
``rc1_<a>_vs_<b>_<type>_power.png``. Needs ``requests``, ``numpy``, ``pandas`` and ``statsmodels`` (``matplotlib``
too for ``--figure``), with ``annotator_mixed_model.py``, ``synapse_length_agreement.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from annotator_mixed_model import class_models, contact_sizes
from compare_cell_class import label_stem
from synapse_length_agreement import contact_lines

#: True differences between the classes, in per cent of length.
DIFFERENCES = (10, 15, 20, 30)
#: Cells per class to simulate.
CELLS = (3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50)
#: Simulated studies per scenario, difference and number of cells.
STUDIES = 2000
#: Significance level of each test, and the power a study should reach.
ALPHA, TARGET = 0.05, 0.8
SEED = 1
SCENARIOS = ("annotators as in RC1", "annotator part removed", "one annotator per class")


# [components]
def variance_components(contacts: pd.DataFrame) -> tuple[dict[str, float], list[pd.Series]]:
    """The crossed model's variances (log length), and per real cell its annotators' shares of its contacts."""
    models, _ = class_models(contacts)
    crossed = models.loc["cell + annotator random"]
    variances = {"cell": float(crossed["Cell_var"]), "annotator": float(crossed["Annotator_var"]),
                 "residual": float(crossed["Residual_var"])}
    templates = [cell["Annotator"].value_counts() for _, cell in contacts.groupby("Cell")]
    return variances, templates
# [/components]


# [simulate]
def per_cell_means(rng: np.random.Generator, n: int, templates: list[pd.Series], effects: dict[str, float],
                   variances: dict[str, float], own: str | None) -> np.ndarray:
    """``STUDIES`` x ``n`` simulated per-cell mean log lengths for one class, around 0.

    ``own`` names one annotator who drew every contact of the class; None copies real cells' annotator mixes.
    """
    picks = rng.integers(0, len(templates), (STUDIES, n))
    contacts = np.array([t.sum() for t in templates])[picks]
    if own is None:
        names = sorted({who for t in templates for who in t.index})
        shares = np.array([[t.get(who, 0) / t.sum() for who in names] for t in templates])  # template x annotator
        per_template = np.column_stack([effects[who] for who in names]) @ shares.T  # study x template
        annotator = np.take_along_axis(per_template, picks, axis=1)
    else:
        annotator = np.repeat(effects[own][:, None], n, axis=1)
    cell = rng.normal(0, np.sqrt(variances["cell"]), (STUDIES, n))
    residual = rng.normal(0, 1, (STUDIES, n)) * np.sqrt(variances["residual"] / contacts)
    return cell + annotator + residual


def simulate(variances: dict[str, float], templates: list[pd.Series], differences=DIFFERENCES,
             cells=CELLS) -> pd.DataFrame:
    """Power (share of simulated studies with p < ``ALPHA``) per scenario, true difference and cells per class.

    Each study tests one value per cell (the cell's mean log length) with Welch's t-test.
    """
    rng = np.random.default_rng(SEED)
    annotators = sorted({who for t in templates for who in t.index} | {"own a", "own b"})
    rows = []
    for scenario in SCENARIOS:
        spread = 0.0 if scenario == "annotator part removed" else np.sqrt(variances["annotator"])
        own = ("own a", "own b") if scenario == "one annotator per class" else (None, None)
        for difference in (0, *differences):
            for n in cells:
                effects = {who: rng.normal(0, spread, STUDIES) for who in annotators}
                a = per_cell_means(rng, n, templates, effects, variances, own[0])
                b = per_cell_means(rng, n, templates, effects, variances, own[1]) + np.log(1 + difference / 100)
                p = stats.ttest_ind(a, b, axis=1, equal_var=False).pvalue
                rows.append({"Scenario": scenario, "Difference_pct": difference, "Cells": n,
                             "Power": float(np.mean(p < ALPHA))})
    return pd.DataFrame(rows)


def cells_needed(power: pd.DataFrame, target: float = TARGET) -> pd.DataFrame:
    """The fewest simulated cells per class with power at least ``target``; empty where none reached it."""
    reached = power[(power["Power"] >= target) & (power["Difference_pct"] > 0)]
    needed = reached.groupby(["Scenario", "Difference_pct"])["Cells"].min().unstack("Difference_pct")
    differences = sorted(set(power["Difference_pct"]) - {0})
    return needed.reindex(index=list(SCENARIOS[:2]), columns=differences).astype("Int64")
# [/simulate]


def draw(power: pd.DataFrame, title: str, path: Path) -> None:
    """Top: power against cells per class for each difference, two scenarios. Bottom: false positives."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 9), gridspec_kw={"height_ratios": [3, 2]})
    ax = axes[0]
    colours = ["#1b4f72", "#2e86c1", "#c45a00", "#7d3c98"]
    markers = ["o", "s", "^", "D"]
    for difference, colour, marker in zip(sorted(set(power["Difference_pct"]) - {0}), colours, markers):
        for scenario, style in (("annotators as in RC1", "-"), ("annotator part removed", ":")):
            mine = power[(power["Scenario"] == scenario) & (power["Difference_pct"] == difference)]
            ax.plot(mine["Cells"], mine["Power"], style, color=colour, marker=marker, ms=4,
                    label=f"{difference} %, {scenario}")
    ax.axhline(TARGET, color="0.5", lw=1, ls="--")
    ax.set_xscale("log")
    ax.set_xticks(CELLS, [str(n) for n in CELLS])
    ax.set_xlabel("cells per class")
    ax.set_ylabel("power (share of studies with p < 0.05)")
    ax.set_ylim(0, 1.02)
    ax.set_title(title, fontsize=11)
    ax.legend(fontsize=7.5, frameon=False, ncol=2, loc="upper left")

    ax = axes[1]
    for scenario, colour, marker in (("annotators as in RC1", "#1b4f72", "o"),
                                     ("one annotator per class", "#c45a00", "^")):
        mine = power[(power["Scenario"] == scenario) & (power["Difference_pct"] == 0)]
        ax.plot(mine["Cells"], mine["Power"], "-", color=colour, marker=marker, ms=4, label=scenario)
    ax.axhline(ALPHA, color="0.5", lw=1, ls="--")
    ax.set_xscale("log")
    ax.set_xticks(CELLS, [str(n) for n in CELLS])
    ax.set_xlabel("cells per class")
    ax.set_ylabel("false positives (no true difference)")
    ax.set_ylim(0, max(0.2, power.loc[power["Difference_pct"] == 0, "Power"].max() * 1.1))
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help="first class label, e.g. CBb5")
    parser.add_argument("--b", required=True, help="second class label, e.g. CBb6")
    parser.add_argument("--type", default="Ribbon Synapse", help="contact type (default: Ribbon Synapse)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the power curves")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    contacts = contact_sizes(contact_lines(), args.type, args.a, args.b)
    if contacts.groupby("Label")["Cell"].nunique().reindex([args.a, args.b]).fillna(0).min() < 2:
        raise SystemExit(f"need at least 2 cells with {args.type} lines in each of {args.a} and {args.b}")
    variances, templates = variance_components(contacts)
    print(f"{len(contacts)} contacts on {len(templates)} cells by {contacts['Annotator'].nunique()} annotators; "
          "variances of log length: " + ", ".join(f"{k} {v:.4f}" for k, v in variances.items()))
    power = simulate(variances, templates)
    needed = cells_needed(power)
    stem = f"rc1_{label_stem(args.a)}_vs_{label_stem(args.b)}_{label_stem(args.type)}"
    power.to_csv(args.out / f"{stem}_power.csv", index=False)
    needed.to_csv(args.out / f"{stem}_cells_needed.csv")
    print(f"cells per class for {TARGET:.0%} power, by true difference (%):")
    print(needed.to_string())
    false_positive = power[power["Difference_pct"] == 0].pivot(index="Cells", columns="Scenario", values="Power")
    print("false positives with no true difference:")
    print(false_positive[[SCENARIOS[0], SCENARIOS[2]]].to_string())
    print(f"wrote {stem}_power.csv and {stem}_cells_needed.csv in {args.out}")
    if args.figure:
        draw(power, f"{args.type}: {args.b} against {args.a}, variances from RC1", args.out / f"{stem}_power.png")
        print(f"wrote {stem}_power.png")


if __name__ == "__main__":
    main()
