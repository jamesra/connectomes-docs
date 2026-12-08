---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/connectivity_matrix.py (cell_classes: --min-cells rows, (other labels), (no label) with doubtful labels; matrix_links fetch=; matrices)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (get_all)"
  - "connectomes-docs:media/scripts/case_series.py (memo)"
  - "connectomes-docs:source/explanation/which-labels-to-trust.md (broad labels AC, GC, CB, BC)"
  - "connectomes-docs:source/how-to/export-cmp-channel-intensities-per-cell.md (yAC GABAergic, GAC glycinergic)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; 2026-12-07)"
---

# Check generic labels in a connectivity matrix

Build RC1's class-by-class matrix twice, once with cells labelled only by a broad class (`AC`, `yAC`, `GAC`, `BC`,
`CB`, `GC`) as their own rows and columns and once with them folded into `(no label)`, and see which numbers change.
It reuses the code of [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md);
read that first. It reads RC1's public OData service; no account and no Viking.

## Why it matters

`connectivity_matrix.py` gives a label its own row and column when at
least `--min-cells` cells carry it. In RC1 the broad labels have thousands of cells, so they get rows and columns
like any class. But an `AC` row is not a cell type: it holds every amacrine cell nobody has classified yet, of many
types. Its links are partners that are traced and still unclassified, like `(no label)`.

The squares between two narrow classes are the same either way. What changes is everything you compute **over a
row or column**:

- the share of a class's links that reach a classified partner;
- a share **among labelled partners** ("of the AII cells' labelled inputs, what share comes from rod bipolar cells");
- which partner class looks largest in a row.

Which labels are broad depends on the volume and the question
([Which labels to trust](../explanation/which-labels-to-trust.md)). In RC1, `AC`, `GC`, `CB` and `BC` name only a
cell family, `yAC` (GABAergic) and `GAC` (glycinergic) only a transmitter
([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md)). `CBa` and `CBb`
name only OFF or ON; add them for a question about cone bipolar types.

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`case_series.py <../../media/scripts/case_series.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>` and
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>` into the folder. Only the first three build
   the matrix; `case_series.py` holds `memo`, which reads each query once for both versions, and needs the other
   three.

## 2. Build both matrices

Start `python` in the folder and paste:

% check: run
```python
import pandas as pd

from case_series import memo
from compare_cell_class import get_all
from connectivity_matrix import NO_LABEL, OTHER, matrices, matrix_links

GENERIC = {"AC", "yAC", "GAC", "BC", "CB", "GC"}  # labels that name only a broad class
fetch = memo(get_all)  # one download for both versions


def generic_as_unlabelled(path, params=None):
    """The same data with every cell labelled exactly one of GENERIC given no label."""
    rows = fetch(path, params)
    if path == "Structures":
        rows = [{**row, "Label": None} if (row.get("Label") or "").strip() in GENERIC else row
                for row in rows]
    return rows


links, _ = matrix_links(min_cells=15, fetch=fetch)
folded, _ = matrix_links(min_cells=15, fetch=generic_as_unlabelled)
chem, gap = matrices(links)  # broad labels as their own rows and columns
chem_folded, gap_folded = matrices(folded)  # broad labels inside (no label)
chemical = links[links["Kind"] == "chemical"]
broad = chemical["PreClass"].isin(GENERIC) | chemical["PostClass"].isin(GENERIC)
print(f"Rows and columns that fold into (no label): {', '.join(sorted(set(chem.index) - set(chem_folded.index)))}; "
      f"{broad.sum()} of {len(chemical)} synapse links have a broad label at one end")
```

`chem` is the matrix of the tutorial. `chem_folded` reads the same data with every cell labelled exactly one of
`GENERIC` given no label, so `connectivity_matrix.py` puts it in `(no label)`. Labels with a subclass (`yAC Ai`,
`GAC Aii`) are not touched. Both are tables you can save with `chem.to_csv(...)`.

## 3. See where each class's links go

Paste:

% check: run
```python
def partner_kind(label):
    """What a partner's label says: a class, a broad label, no label, or a rare label."""
    if label in GENERIC:
        return "broad label"
    return {NO_LABEL: "no label", OTHER: "other labels"}.get(label, "class")


for side, own, partner in (("outputs", "PreClass", "PostClass"), ("inputs", "PostClass", "PreClass")):
    kinds = chemical.groupby([own, chemical[partner].map(partner_kind)]).size().unstack(fill_value=0)
    share = (100 * kinds.div(kinds.sum(axis=1), axis=0)).round().astype(int)
    share.insert(0, "Links", kinds.sum(axis=1))
    classes = [c for c in share.index if partner_kind(c) == "class"]
    print(f"\nLinked {side} of each class by the partner's label (% of the class's links):")
    print(share.loc[classes, ["Links", "class", "broad label", "no label", "other labels"]].to_string())
```

For each class with its own row, the share of its linked synapses whose partner has a class, a broad label, no label,
or a label too rare for its own row (`(other labels)`). With the broad labels folded, the `broad label` and
`no label` columns add up to the new `(no label)` share.

On 2026-12-07, a selection:

| Class | Linked outputs | To a class | To a broad label | To no label | Linked inputs | From a class | From a broad label | From no label |
|---|---|---|---|---|---|---|---|---|
| `RodBC` | 1371 | 91 % | 4 % | 5 % | 1239 | 44 % | 35 % | 21 % |
| `GAC Aii` | 618 | 56 % | 20 % | 7 % | 2256 | 52 % | 45 % | 2 % |
| `yAC Ai` | 568 | 99 % | 0 % | 0 % | 459 | 58 % | 29 % | 13 % |
| `CBa` | 478 | 21 % | 57 % | 10 % | 465 | 55 % | 32 % | 9 % |
| `CBb5` | 2533 | 0 % | 32 % | 62 % | 1708 | 0 % | 65 % | 34 % |
| `CBb3n` | 1347 | 0 % | 37 % | 57 % | 1710 | 0 % | 76 % | 22 % |

The rest of each row is `(other labels)`. Of RC1's 22683 synapse links, 12695 have a broad label at one end.

What it shows:

- **Rod bipolar outputs are classified.** 91 % go to a class (mostly `GAC Aii` and `yAC Ai`); folding changes little.
- **AII inputs are half broad.** 45 % of the links onto AII cells come from cells labelled only `AC` or another broad
  label. They are amacrine inputs of unknown type, not a class called `AC`.
- **ON cone bipolar rows hold almost no class.** Of 2533 linked `CBb5` outputs on 2026-12-07, 2 go to a class
  (`CBb5`, `GAC Aii`); the rest sit in the `AC`, `GC`, `yAC`, `GAC`, `(other labels)` and `(no label)` columns. The
  row says how much is linked, not to which types.

## 4. Compare a share among labelled partners both ways

Paste:

% check: run
```python
def labelled_share(matrix, row, column):
    """Of the row class's links to a labelled partner, the % that go to ``column``."""
    return round(100 * matrix.at[row, column] / matrix.loc[row].drop(NO_LABEL).sum())


for name, now in (("broad labels as classes", chem), ("broad labels as no label", chem_folded)):
    print(f"\n{name}: of RodBC's links to labelled partners, {labelled_share(now, 'RodBC', 'GAC Aii')} % go to "
          f"GAC Aii; of GAC Aii's links from labelled partners, {labelled_share(now.T, 'GAC Aii', 'RodBC')} % "
          f"come from RodBC")
print(pd.DataFrame({"as classes": gap.loc["GAC Aii"], "as no label": gap_folded.loc["GAC Aii"]})
      .fillna(0).astype(int).query("`as classes` > 0 or `as no label` > 0"))
```

On 2026-12-07:

| Share | Broad labels as classes | Broad labels as no label |
|---|---|---|
| `RodBC` links to labelled partners that go to `GAC Aii` | 76 % | 79 % |
| `GAC Aii` links from labelled partners that come from `RodBC` | 45 % | 82 % |

The same 987 links give 45 % or 82 %. As classes, the `AC` inputs onto AII cells count as labelled partners that
are not rod bipolar cells; as no label, they drop out of the denominator. Neither is "the" answer: 45 % treats every
broad partner as known not to be a rod bipolar cell, 82 % assumes the broad partners are like the classified ones.

The last print is the AII row of the gap junction matrix both ways. Gap junctions to `CB`, `AC` and `BC` cells
(24 on 2026-12-07) move into `(no label)`; the `CBb…` and `GAC Aii` squares stay the same.

## 5. Report it

1. **Say how broad labels were counted**, e.g. "cells labelled only `AC`, `yAC`, `GAC`, `BC`, `CB` or `GC` were
   counted as unclassified partners".
2. **Give both values** for any share among labelled partners or any row or column total, when they differ as in
   step 4.
3. **Don't name a broad row as a type.** An `AC` row or column is "amacrine cells not yet classified".
4. **Worth a check in Viking** when a few broad partners decide a result: list them and have an annotator classify
   them ([List the generic-labelled partners to check in Viking for cells near a cut](list-the-generic-labelled-partners-to-check-in-viking-for-cells-near-a-cut.md)).

## Read it with care

- **Exact labels only.** `GENERIC` matches the whole label. List the labels your volume uses before choosing the
  set: `chem.index` shows those with their own row.
- **Folding is not relabelling.** The broad cells stay in the matrix, inside `(no label)`; no square between two
  classes gains a link.
- **Rows that fold disappear.** The `AC`, `GAC` and other broad rows are gone from `chem_folded`, and with them
  the outputs of those cells, which now sit in the `(no label)` row.
- **Counts are lower bounds.** Only linked synapses count, as in the tutorial.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'convergence'` (or another script) | A script is missing from the folder | Download every script in step 1 |
| `KeyError: 'GAC Aii'` | The class has fewer than `--min-cells` cells, or the name is misspelled | Labels are case- and space-sensitive; check `chem.index` |
| `Rows and columns that fold into (no label):` is empty | No label in `GENERIC` has its own row | Check the spelling of the labels in `GENERIC` |
| The numbers differ from this page | Annotators have traced, linked and classified more since 2026-12-07 | Nothing: the code reads the current data |
