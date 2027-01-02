"""Write the methods paragraph and supplementary table for a per-cell count from RC1, e.g. rod bipolar divergence.

Reads Viking's public, read-only OData service for RC1; no account is needed. The count is **divergence** (for each
cell of ``--pre``, the cells of ``--post`` it makes a linked synapse onto) or **convergence** (for each cell of
``--post``, the cells of ``--pre`` that make a linked synapse onto it), from ``convergence.pathway``. The inclusion
rules are those of ``inclusion_grid.py`` (divergence) and ``convergence_grid.py`` (convergence), at their default
cuts unless given.

The script writes three files that belong with a paper:

* ``..._cells.csv``, the supplementary table: one row per cell of the measured class with a contact of the pathway,
  with its sections spanned, locations off the edge, contacts drawn, linked share, count, whether it was included and
  the first rule that left it out;
* ``..._provenance.json``: the service, when the reading started and ended (UTC), the rules, the Python and package
  versions, and for every script the run loaded its SHA-256 and git blob ID (``git log --find-object=<id>`` in a clone
  of the documentation repository gives the commit that holds that exact file);
* ``..._methods.txt``: the methods paragraph with every number filled in from this run.

Usage::

    python methods_table.py --measure divergence --pre RodBC --post "GAC Aii" --out .

Takes under a minute. Needs ``requests``, ``numpy`` and ``pandas`` and ``inclusion_grid.py``,
``convergence_grid.py``, ``odata_snapshot.py``, ``convergence.py``, ``terminal_completeness.py``,
``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

from compare_cell_class import ODATA
from convergence import MIN_LINKED, MIN_SECTIONS, pathway
from convergence_grid import partners_drawn
from odata_snapshot import now, software
from terminal_completeness import MIN_RIBBONS

HERE = Path(__file__).resolve().parent


def git_blob(path: Path) -> str:
    """The ID git gives a file's contents (``git hash-object``), found in history with ``git log --find-object``."""
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# [table]
def cell_table(result: dict[str, pd.DataFrame], measure: str, fragment: int, ribbons: int,
               linked: float) -> pd.DataFrame:
    """One row per cell of the measured class: its controls, its count, and the first rule that left it out."""
    if measure == "divergence":
        cells = result["pre"].rename(columns={"Outputs": "Contacts drawn"}).copy()
        cells["Count"] = cells["Divergence"]
        rules = [("fragment", (cells["Sections"] < fragment)), ("off the edge", cells["OffEdge"] > 0),
                 ("terminal not drawn", cells["Contacts drawn"] < ribbons),
                 ("not linked", cells["Linked %"].fillna(0) < linked)]
    else:
        cells = result["post"].rename(columns={"Inputs": "Contacts drawn"}).copy()
        cells["Count"] = partners_drawn(result, ribbons)  # the ribbon cut applies to the partners
        cells["Partners left out"] = cells["Convergence"] - cells["Count"]
        rules = [("fragment", cells["Sections"] < fragment), ("off the edge", cells["OffEdge"] > 0),
                 ("not linked", cells["Linked %"].fillna(0) < linked)]
    reason = pd.Series("", index=cells.index)
    for name, fails in reversed(rules):  # the first rule in the list wins
        reason[fails] = name
    cells["Included"] = reason == ""
    cells["Left out because"] = reason
    columns = ["Sections", "OffEdge", "Contacts drawn", "Linked %", "Count"]
    columns += ["Partners left out"] if measure == "convergence" else []
    out = cells[columns + ["Included", "Left out because"]]
    out.index = out.index.astype(int).rename("Cell")
    return out.sort_values(["Included", "Count"], ascending=[False, False])
# [/table]


def paragraph(table: pd.DataFrame, names: tuple[str, str], measure: str, cuts: dict, started: str,
              blobs: dict[str, str]) -> str:
    """The methods paragraph, with every number taken from this run."""
    pre, post = names
    kept = table[table["Included"]]
    counts, spans, linked = kept["Count"], kept["Sections"], kept["Linked %"]
    date = started[:10]
    if measure == "divergence":
        definition = (f"Divergence is the number of distinct {post} cells onto which a {pre} cell makes at least one "
                      f"synapse linked to a postsynaptic site on that cell.")
        rule = (f"A {pre} cell was included when it spans {cuts['fragment']} sections or more with no location "
                f"marked off the edge, has {cuts['ribbons']} or more output synapses drawn, and has "
                f"{cuts['linked']:g} % or more of them linked to a partner.")
        side = "output synapses"
    else:
        definition = (f"Convergence is the number of distinct {pre} cells that make at least one synapse linked to a "
                      f"postsynaptic site on a {post} cell; a {pre} partner counted only if it has "
                      f"{cuts['ribbons']} or more output synapses drawn.")
        rule = (f"A {post} cell was included when it spans {cuts['fragment']} sections or more with no location "
                f"marked off the edge and has {cuts['linked']:g} % or more of its postsynaptic sites linked to a "
                f"partner.")
        side = "postsynaptic sites"
    named = [name for name in blobs
             if name in ("convergence.py", "convergence_grid.py", "inclusion_grid.py", "methods_table.py")]
    scripts = ", ".join(named[:-1]) + f" and {named[-1]}" if len(named) > 1 else "".join(named)
    return (
        f"Annotations of volume RC1 (Anderson et al., 2011; Anderson et al., 2009) were read from its public OData "
        f"service ({ODATA}/) on {date} (UTC) with {scripts} (git blob IDs in the supplementary provenance file) "
        f"from the connectomes-docs repository. Cell classes are "
        f"the annotators' labels on that date; labels marked doubtful (with '?') were counted as unlabelled. "
        f"{definition} Synapses not linked to a partner do not count, so every value is a lower bound. {rule} "
        f"The rules were fixed from the cells' spans, contact counts and linked shares before the result was "
        f"computed. Of {len(table)} {post if measure == 'convergence' else pre} cells with a contact of this "
        f"pathway, {len(kept)} were included (Table S1 lists every cell and the first rule that left it out). "
        f"Included cells spanned {spans.median():g} sections (median; range {spans.min():g} to {spans.max():g}) "
        f"and had {linked.median():g} % of their {side} linked (median; range {linked.min():g} to "
        f"{linked.max():g} %). Median {measure} was {counts.median():g} (quartiles {counts.quantile(0.25):g} to "
        f"{counts.quantile(0.75):g}; range {counts.min():g} to {counts.max():g}; n = {len(kept)} cells)."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--measure", choices=("divergence", "convergence"), default="divergence")
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS, help=f"fragment cut (default {MIN_SECTIONS})")
    parser.add_argument("--min-ribbons", type=int, default=MIN_RIBBONS, help=f"ribbon cut (default {MIN_RIBBONS})")
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED, help=f"linking cut, %% (default {MIN_LINKED})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    started = now()
    try:
        result = pathway(args.pre, args.post, min_sections=0)  # no cut: the table applies them
    except ValueError as error:
        parser.error(str(error))
    finished = now()
    cuts = {"fragment": args.min_sections, "ribbons": args.min_ribbons, "linked": args.min_linked}
    table = cell_table(result, args.measure, args.min_sections, args.min_ribbons, args.min_linked)
    info = software()
    blobs = {name: git_blob(HERE / name) for name in info["scripts"]}
    info["scripts"] = {name: {"sha256": sha, "git_blob": blobs[name]} for name, sha in info["scripts"].items()}
    provenance = {"service": ODATA, "read_started_utc": started, "read_finished_utc": finished,
                  "measure": args.measure, "pre": args.pre, "post": args.post, "cuts": cuts, "software": info}
    text = paragraph(table, (args.pre, args.post), args.measure, cuts, started, blobs)

    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_methods_{args.measure}_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    table.to_csv(args.out / f"{stem}_cells.csv")
    (args.out / f"{stem}_provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    (args.out / f"{stem}_methods.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\nwrote {stem}_cells.csv, {stem}_provenance.json and {stem}_methods.txt in {args.out}")


if __name__ == "__main__":
    main()
