---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/annotator_mixed_model.py
  - connectomes-docs:media/scripts/synapse_length_agreement.py (contact_lines)
  - connectomes-docs:media/scripts/compare_cell_class.py (anonymous_annotators, percent)
  - "statsmodels 0.15: statsmodels.formula.api.mixedlm (groups, vc_formula for crossed variance components, REML), ols"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Username: last username to modify the row; Radius: STLength / 2 of a line)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; every Structure of the five contact types with its cell; every cell's Label; every Location with TypeCode 3 or 5 with its Radius and Username; 2026-12-07)"
---

# Put annotator variance into class comparisons

Compare a synapse measure between two cell classes with a linear mixed model that treats both the cell and the
annotator as random effects, so that the confidence interval accounts for who drew the contacts. The example
compares the ribbon synapse lengths of RC1's ON cone bipolar classes `CBb5` and `CBb6`. The script reads RC1's public
OData service and needs no account and no Viking. It shows annotators only as anonymous ids.

A class has many contacts on each cell, and a few annotators drew most of them. Contacts on one cell share that
cell's biology, and contacts drawn by one annotator share that person's habits. If you treat every contact as an
independent sample, the interval comes out far too narrow. If you take one value per cell
([Compare two cell classes statistically](compare-two-cell-classes-statistically.md)), the cells are independent, but
a class that one long-drawing annotator traced more often still looks larger. With cell and annotator as crossed
random effects, the model handles both: one annotator works on many cells, and one cell has contacts drawn by many
annotators.

[Measure how consistently annotators size synapses](measure-how-consistently-annotators-size-synapses.md) measures
the drawing alone, on contacts that two annotators shared. This page puts the annotator into the test itself.

## What the script fits

`annotator_mixed_model.py` takes every contact of one type on the cells of two classes and keeps its longest line:
the contact's length on the section where it is widest (Viking keeps a line's length as twice its `Radius`). Each
row is one contact, with its cell and the anonymous annotator who drew that line. `A01` drew the most contact lines
in RC1, as on the synapse page. Contacts whose longest line has no user name are left out. The model works on the
natural log of the length, so the class difference is a ratio, given in per cent.

| Model | Treats as samples | What it ignores |
|---|---|---|
| `contacts as independent` | Every contact (ordinary least squares) | That contacts of one cell, or of one annotator, are alike |
| `one mean per cell` | One mean log length per cell | Who drew the contacts |
| `cell random` | Contacts, with a random intercept per cell | Who drew the contacts |
| `cell + annotator random` | Contacts, with crossed random intercepts for cell and annotator | Nothing named here |
| `cell random + annotator fixed` | As `cell random`, with a fixed offset per annotator | The check: it does not assume that the annotators are a random sample |

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/annotator_mixed_model.py
:language: python
:start-after: "# [models]"
:end-before: "# [/models]"
```

statsmodels has no separate syntax for crossed random effects. The script puts every contact into one group
(`Everything`) and gives cell and annotator a variance component each (`vc_formula`). The fit uses restricted maximum
likelihood (REML).

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas statsmodels matplotlib
   ```

2. Download {download}`annotator_mixed_model.py <../../media/scripts/annotator_mixed_model.py>`,
   {download}`synapse_length_agreement.py <../../media/scripts/synapse_length_agreement.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python annotator_mixed_model.py --a CBb5 --b CBb6 --type "Ribbon Synapse" --out . --figure
   ```

   It takes about a minute, most of it reading every contact line in RC1. It prints the contacts per class, one row
   per model and one row per annotator. It writes `rc1_CBb5_vs_CBb6_Ribbon_Synapse_models.csv`,
   `rc1_CBb5_vs_CBb6_Ribbon_Synapse_annotators.csv` and `rc1_CBb5_vs_CBb6_Ribbon_Synapse_models.png`.

Any two labels and any contact type in `compare_cell_class.CONTACTS` work: `--type Postsynapse`, `--type
Conventional` or `--type "Gap Junction"`. The labels and how many cells carry each are under "Find cells" in
[Query annotations with OData](query-annotations-with-odata.md).

| Column | Means |
|---|---|
| `Difference_pct`, `Low_pct`, `High_pct` | Class b's longest line against class a's, in per cent, with the 95 % interval |
| `Width_pct` | The interval's width, in percentage points |
| `Samples` | Rows the model saw: contacts, or cells for `one mean per cell` |
| `Converged`, `Warning` | Whether the fit converged, and statsmodels' convergence warning if it gave one; don't read a row that says `False` |
| `Cell_var`, `Annotator_var`, `Residual_var` | Variance of the log length between cells, between annotators, and between contacts of one cell and annotator |
| `Effect_pct` (annotators file) | Each annotator's random intercept in the crossed model, in per cent of length, beside their contacts per class |

## Read the result

```{figure} ../_static/figures/annotator-model/rc1_CBb5_vs_CBb6_Ribbon_Synapse_models.png
:alt: Two panels. Top, five horizontal intervals, one per model, of the difference in longest ribbon line of CBb6 against CBb5, in per cent, all left of a dashed zero line; the contacts-as-independent interval is narrow and the other four wide. Bottom, a dot per anonymous annotator with 5 or more contacts at their random effect: four annotators near minus 20 percent, six between plus 22 and plus 36 percent.
:width: 90%

The difference in longest ribbon line between `CBb6` and `CBb5` from five models (top), and each annotator's random
effect in the crossed model (bottom), from `annotator_mixed_model.py --a CBb5 --b CBb6 --figure` (RC1 OData,
2026-12-07).
```

Text version: top, contacts as independent: minus 16 percent, interval minus 18 to minus 14. One mean per cell: minus 22, from minus 33 to minus 9. Cell random: minus 21, from minus 32 to minus 9. Cell plus annotator random: minus 14.5, from minus 22 to minus 6.5. Cell random plus annotator fixed: minus 14, from minus 21 to minus 6. Bottom, dots are labelled with the annotator's CBb5 and CBb6 contacts. A01, A03, A04 and A06, who drew most contacts in both classes, sit between minus 23 and minus 17 percent; A02, A05, A07, A09, A12 and A13 sit between plus 22 and plus 36 percent; A02 drew twice, and A07 four and a half times, as many CBb5 as CBb6 contacts.

What RC1 showed (2026-12-07): 3,053 ribbon synapses on 25 `CBb5` cells and 2,366 on 17 `CBb6` cells, drawn by 19
annotators in each class.

- **Contacts as independent samples: far too sure.** -16 % (95 % interval -18 to -14 %). The interval is 4.5
  percentage points wide because it counts 5,419 contacts as 5,419 independent observations.
- **Cell as a random effect: as wide as one value per cell.** -21 % (-32 to -9 %), almost the same as one mean per
  cell (-22 %, -33 to -9 %). The 42 cells, not the contacts, set the precision.
- **Cell and annotator: a smaller difference, a narrower interval.** -14.5 % (-22 to -6.5 %), 15 percentage points
  wide instead of 23. Two things changed:
  - **The estimate moved toward zero.** The annotators split into two groups: A01, A03, A04 and A06, whose contacts
    are 17 to 23 % shorter than average, and A02, A05, A07 and A09, whose contacts are 25 to 36 % longer. A02 drew
    twice, and A07 four and a half times, as many `CBb5` as `CBb6` contacts. Without the annotator term, part of
    their surplus length was credited to `CBb5`.
  - **The interval narrowed.** The cell model counted every difference between cells as cell variance
    (`Cell_var` 0.053). The crossed model gives about two thirds of it to the annotators who drew those cells: the
    variance between cells drops to 0.018, and the class difference is measured against that.
- **The check agrees.** With each annotator as a fixed offset, the difference is -14 % (-21 to -6 %).

So in RC1, `CBb6` ribbons are shorter than `CBb5` ribbons by about a seventh, not a fifth, and the interval does not
include zero. Whether the annotator term widens or narrows the interval depends on the data: it narrows it when
annotators explain variation that looked like cell-to-cell variation, and widens it when a few annotators drew most
of one class.

## Why the annotator effect is larger here than on the synapse page

On [Measure how consistently annotators size synapses](measure-how-consistently-annotators-size-synapses.md), most
annotators draw within a few per cent of each other on the same contact. Here, the annotator effects run from about
-23 to +36 %. The two numbers measure different things:

- The synapse page compares annotators **on the same contact**: how they draw.
- The mixed model compares the contacts each annotator drew **on the same cells**: how they draw, and which contacts
  they drew. An annotator who drew every small ribbon of a terminal has shorter contacts on average than one who
  drew only the clear, large ones. Most `CBb5` and `CBb6` ribbons were drawn by one annotator alone, so the model
  cannot separate the two.

Both are reasons to keep the annotator in the model: a class that one annotator traced completely and another class
that a second annotator traced selectively differ in contact size for a reason that has nothing to do with the
cells.

## Fit the model to your own table

`contact_sizes()` and `class_models()` work on any table with `LogLength`, `IsB`, `Cell` and `Annotator` columns.
Start `python` in the folder and paste:

% check: run
```python
from annotator_mixed_model import annotator_effects, class_models, contact_sizes
from synapse_length_agreement import contact_lines

sections = contact_lines()
contacts = contact_sizes(sections, "Postsynapse", "CBb5", "CBb6")
models, crossed = class_models(contacts)
print(models[["Difference_pct", "Low_pct", "High_pct", "Warning"]])
print(annotator_effects(crossed, contacts))
```

`contact_lines()` reads every contact line once (about a minute); keep `sections` and call `contact_sizes` for each
contact type and pair of classes you test. To use your own measure, build the same columns: one row per measurement,
the log of the value in `LogLength`, 1.0 for class b in `IsB`, and the cell ID as text in `Cell`.

## Report

- The model (log length; class as a fixed effect; cell and annotator as crossed random intercepts; REML; statsmodels
  version), the class difference with its 95 % interval, and the number of contacts, cells and annotators.
- The `cell random` result beside it, so a reader sees what the annotator term changed.
- Annotators only as anonymous ids, and the date of the query
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)). The ids are ranks on that date.

## Limits

- **Few annotators.** A handful of annotators drew most contacts, so `Annotator_var` is estimated from few
  levels and is uncertain. The interval for the class difference does not include that uncertainty. The fixed
  annotator model is the check; if the two disagree, report both.
- **Last person to change the line.** Viking keeps on each shape the user name of the last person to change it
  (`Username`), so a reviewer's correction is credited to the reviewer.
- **The longest line is one section.** It is the contact's extent where it is widest, drawn by one person. The
  server's contact area sums every section, often drawn by several people, and has no single annotator; for areas
  use [Measure synapse size and position across a class](measure-synapse-size-and-position.md) with one value per
  cell.
- **Annotator and tracing extent are tangled.** If one annotator traced the far ends of the terminals, where ribbons
  are smaller, the annotator effect holds that too. Check the cells' tracing in
  [Compare the cells of one class](../tutorials/compare-cells-of-one-class.md).
- **One volume.** The cells are from one retina, and the model says nothing about variation between animals.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'statsmodels'` | statsmodels is not installed | Install the packages (step 1) |
| `ModuleNotFoundError: No module named 'synapse_length_agreement'` | A helper script is not in the folder | Download all three scripts into one folder (step 2) |
| `CBb7: 0 cells with Ribbon Synapse lines; need at least 2` | The label or the type has no contacts drawn as lines | Check the label's spelling and the contact type |
| `The MLE may be on the boundary of the parameter space` in `Warning` | During the fit a variance came close to zero | Read `Cell_var` and `Annotator_var`: if one is about 0, that factor adds little, and the model gives about the result of the simpler one. Report both |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
