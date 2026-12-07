"""Compare synapse size between two RC1 cell classes with cell and annotator as random effects.

Reads Viking's public, read-only OData service for RC1; no account is needed. Every contact of one type (for example
Ribbon Synapse) on the cells of two classes becomes one row: the length of its longest line (the contact's extent on
the section where it is widest), its cell, and the anonymous annotator who drew that line (``A01`` drew the most
contact lines in RC1; ids as in ``synapse_length_agreement.py``). Contacts of one cell are not independent, and
neither are contacts drawn by one annotator. A linear mixed model on the log of the length gives both a random
intercept, crossed (an annotator draws on many cells, a cell has contacts by many annotators), so the class
difference and its 95 % interval take both into account.

* ``contact_sizes()``: one row per contact of one type on two classes: longest line, cell, class, annotator;
* ``class_models()``: the class difference (per cent of length) and its 95 % interval from five models: contacts as
  independent samples, one mean per cell, cell as a random effect, cell and annotator as crossed random effects, and
  cell as a random effect with each annotator as a fixed offset (the check);
* ``annotator_effects()``: each annotator's random effect in the crossed model, in per cent of length, with how many
  contacts of each class they drew.

Usage::

    python annotator_mixed_model.py --a CBb5 --b CBb6 --type "Ribbon Synapse" --out . --figure

prints the models and writes ``rc1_<a>_vs_<b>_<type>_models.csv``, ``rc1_<a>_vs_<b>_<type>_annotators.csv`` and,
with ``--figure``, ``rc1_<a>_vs_<b>_<type>_models.png``. Needs ``requests``, ``numpy``, ``pandas`` and
``statsmodels`` (``matplotlib`` too for ``--figure``), with ``synapse_length_agreement.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.tools.sm_exceptions import ConvergenceWarning

from compare_cell_class import label_stem, percent
from synapse_length_agreement import contact_lines


# [contacts]
def contact_sizes(sections: pd.DataFrame, contact_type: str, a: str, b: str) -> pd.DataFrame:
    """One row per contact of ``contact_type`` on cells labelled ``a`` or ``b``: its longest line and who drew it.

    ``sections`` is ``contact_lines()``: one row per contact and section. Contacts whose longest line has no known
    annotator are left out.
    """
    mine = sections[(sections["Type"] == contact_type) & sections["Label"].isin([a, b])]
    longest = mine.loc[mine.groupby("ParentID")["Length_um"].idxmax()]
    longest = longest[longest["Annotator"] != "unknown"].copy()
    longest["Sections"] = longest["ParentID"].map(mine.groupby("ParentID").size())
    longest["LogLength"] = np.log(longest["Length_um"])
    longest["IsB"] = (longest["Label"] == b).astype(float)
    longest["Cell"] = longest["Cell"].astype(int).astype(str)  # a category, not a number
    return longest[["ParentID", "Cell", "Label", "Annotator", "Length_um", "Sections", "LogLength", "IsB"]]
# [/contacts]


# [models]
def class_models(contacts: pd.DataFrame) -> tuple[pd.DataFrame, object]:
    """The difference of class b from class a, in per cent of length, with its 95 % interval, from five models.

    Returns the table and the fitted crossed model (for ``annotator_effects``).
    """
    data = contacts.assign(Everything=1)
    per_cell = data.groupby("Cell").agg(LogLength=("LogLength", "mean"), IsB=("IsB", "first"))
    models = {
        "contacts as independent": lambda: smf.ols("LogLength ~ IsB", data).fit(),
        "one mean per cell": lambda: smf.ols("LogLength ~ IsB", per_cell).fit(),
        "cell random": lambda: smf.mixedlm("LogLength ~ IsB", data, groups="Cell").fit(reml=True),
        # One group holding every contact, with a variance component per factor: crossed random effects.
        "cell + annotator random": lambda: smf.mixedlm(
            "LogLength ~ IsB", data, groups="Everything",
            vc_formula={"Cell": "0 + C(Cell)", "Annotator": "0 + C(Annotator)"}).fit(reml=True),
        # The check: each annotator's own fixed offset, no assumption that annotators are a random sample.
        "cell random + annotator fixed": lambda: smf.mixedlm(
            "LogLength ~ IsB + C(Annotator)", data, groups="Cell").fit(reml=True),
    }
    fits, notes = {}, {}
    for name, make in models.items():
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            fits[name] = make()
        notes[name] = "; ".join(sorted({str(w.message).split(".")[0] for w in caught
                                        if issubclass(w.category, ConvergenceWarning)}))
    rows = {}
    for name, fit in fits.items():
        low, high = fit.conf_int().loc["IsB"]
        row = {"Difference_pct": percent(fit.params["IsB"]), "Low_pct": percent(low), "High_pct": percent(high),
               "Samples": int(fit.nobs), "Converged": getattr(fit, "converged", True), "Warning": notes[name]}
        if name.startswith("cell"):
            if fit.model.k_vc:  # crossed: the cell and annotator variances are variance components
                components = dict(zip(fit.model.exog_vc.names, fit.vcomp))
            else:  # cell is the grouping factor
                components = {"Cell": float(np.asarray(fit.cov_re).ravel()[0])}
            row |= {"Cell_var": components["Cell"], "Annotator_var": components.get("Annotator", np.nan),
                    "Residual_var": fit.scale}
        rows[name] = row
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "Model"
    out.insert(3, "Width_pct", out["High_pct"] - out["Low_pct"])
    rounded = out.round({"Difference_pct": 1, "Low_pct": 1, "High_pct": 1, "Width_pct": 1})
    return rounded.round({"Cell_var": 4, "Annotator_var": 4, "Residual_var": 4}), fits["cell + annotator random"]
# [/models]


def annotator_effects(crossed, contacts: pd.DataFrame) -> pd.DataFrame:
    """Each annotator's random intercept in the crossed model, in per cent of length, and their contacts per class."""
    effects = pd.Series(crossed.random_effects[1])
    effects = effects[effects.index.str.startswith("Annotator")]
    effects.index = effects.index.str.extract(r"\[(A\d+)\]\]$", expand=False)
    counts = pd.crosstab(contacts["Annotator"], contacts["Label"])
    out = counts.assign(Effect_pct=percent(effects).reindex(counts.index))
    out.index.name = "Annotator"
    return out.round({"Effect_pct": 1}).sort_values("Effect_pct")


def draw(models: pd.DataFrame, annotators: pd.DataFrame, title: str, a: str, b: str, path: Path) -> None:
    """Top: the class difference and its interval from each model. Bottom: each annotator's random effect."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 10), gridspec_kw={"height_ratios": [1, 2]})
    ax = axes[0]
    y = np.arange(len(models))[::-1]
    ax.errorbar(models["Difference_pct"], y, xerr=[models["Difference_pct"] - models["Low_pct"],
                                                   models["High_pct"] - models["Difference_pct"]],
                fmt="o", color="#2f6f4f", ecolor="#8fb8a0", capsize=3, ms=6)
    ax.axvline(0, color="0.6", lw=1, ls="--")
    ax.set_yticks(y, [f"{name} (n = {row.Samples})" for name, row in models.iterrows()], fontsize=9)
    ax.set_xlabel(f"{b} against {a}: longest line, % (estimate, 95 % interval)")
    ax.set_title(title, fontsize=11)

    ax = axes[1]
    order = annotators[annotators[[a, b]].sum(axis=1) >= 5].sort_values("Effect_pct")
    y = np.arange(len(order))
    ax.scatter(order["Effect_pct"], y, s=24, color="#2f6f4f")
    ax.axvline(0, color="0.6", lw=1, ls="--")
    ax.set_yticks(y, [f"{who}: {int(row[a])} {a}, {int(row[b])} {b}" for who, row in order.iterrows()], fontsize=8)
    ax.set_xlabel("annotator random effect, % of length")
    ax.set_title("each annotator with 5 or more contacts", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help="first class label, e.g. CBb5")
    parser.add_argument("--b", required=True, help="second class label, e.g. CBb6")
    parser.add_argument("--type", default="Ribbon Synapse", help="contact type (default: Ribbon Synapse)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the intervals and annotator effects")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    contacts = contact_sizes(contact_lines(), args.type, args.a, args.b)
    for label in (args.a, args.b):
        mine = contacts[contacts["Label"] == label]
        if mine["Cell"].nunique() < 2:
            raise SystemExit(f"{label}: {mine['Cell'].nunique()} cells with {args.type} lines; need at least 2")
        print(f"{label}: {len(mine)} contacts on {mine['Cell'].nunique()} cells, by {mine['Annotator'].nunique()} "
              f"annotators; longest line median {mine['Length_um'].median():.3f} um")

    models, crossed = class_models(contacts)
    annotators = annotator_effects(crossed, contacts)
    stem = f"rc1_{label_stem(args.a)}_vs_{label_stem(args.b)}_{label_stem(args.type)}"
    models.to_csv(args.out / f"{stem}_models.csv")
    annotators.to_csv(args.out / f"{stem}_annotators.csv")
    with pd.option_context("display.width", 200):
        print(models.to_string())
        print(annotators.to_string())
    print(f"wrote {stem}_models.csv and {stem}_annotators.csv in {args.out}")
    if args.figure:
        draw(models, annotators, f"{args.type}: {args.b} against {args.a}", args.a, args.b,
             args.out / f"{stem}_models.png")
        print(f"wrote {stem}_models.png")


if __name__ == "__main__":
    main()
