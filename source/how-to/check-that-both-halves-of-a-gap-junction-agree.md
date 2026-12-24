---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - connectomes-docs:media/scripts/gap_junction_halves.py
  - connectomes-docs:media/scripts/pre_post_lengths.py (COPY_TOLERANCE, iqr)
  - connectomes-docs:media/scripts/synapse_length_agreement.py (contact_lines)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all, chunks, anonymous_annotators, percent)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql (SourceID, TargetID, Bidirectional)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Username: last username to modify the row; Radius: STLength / 2 of a line)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; every Gap Junction Structure with its cell; every cell's Label; every StructureLink with Bidirectional, and the type of each non-gap-junction end; every Location with TypeCode 3 or 5 with its Radius and Username; the first Location of each listed half; 2026-12-07)"
---

# Check that both halves of a gap junction agree

List every RC1 {term}`gap junction` whose two halves do not fit together (no partner, a partner of the wrong type, a
link that is one-way or stored twice, both halves on one cell, different sections) and measure how well the two
halves' lengths agree on each section. The script reads RC1's public OData service; no account and no Viking. It
shows annotators only as anonymous ids.

In Viking a gap junction is two {term}`structure`s of type `Gap Junction`, one on each cell, joined by one
{term}`structure link`. A gap junction has no direction, so the link is two-way: its `Bidirectional` field is true,
and either half may be its `SourceID`. The annotator draws each half as a line along its own cell's membrane, on
every section the junction crosses ([Recognise structures](../explanation/recognise-structures.md)). Coupling maps
([Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md)) count the links, and junction sizes
sum the lines, so a half without a partner, or a half drawn on fewer sections than its partner, changes both.

[Compare presynaptic and postsynaptic line lengths on the same synapse](compare-presynaptic-and-postsynaptic-line-lengths-on-the-same-synapse.md)
does the length comparison for chemical synapses, whose links run one way. This page takes both ends of every link.
To check one cell's links while you trace, use
[Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md).

## What the script checks

`gap_junction_halves.py` reads every `Gap Junction` structure, every link that touches one, and every contact line.
It counts a pair of halves once, whichever half is `SourceID`, and lists one row per finding in `rc1_gj_checks.csv`:

| `Check` | Means |
|---|---|
| `no partner` | The half has no link to another gap junction half: an unfinished junction, or one whose partner cell was never traced |
| `two partners` | The half is linked to two gap junction halves; one row per partner |
| `partner not a gap junction` | The half is linked to a structure of another type (`Other`) |
| `one-way link` | The link between two halves has `Bidirectional` false |
| `stored twice` | One link from A to B and another from B to A |
| `same cell` | Both halves are on one cell |
| `sections differ` | One half has a line on a section where the other has none |

Each row has the half (`Structure`), its cell and label, the other structure (`Other`), and `Location`, the half's
first location, to go to in Viking.

For the lengths, it pairs the two halves' lines section by section (`rc1_gj_pairs.csv`) as the pre-post page does,
with the lower structure ID's line over the higher's (`LogRatio`), `Same` when one anonymous annotator drew both,
and `Copy` when the two lengths agree within 0.5 %: one line was made from the other, not drawn twice.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/gap_junction_halves.py
:language: python
:start-after: "# [checks]"
:end-before: "# [/checks]"
```

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`gap_junction_halves.py <../../media/scripts/gap_junction_halves.py>`,
   {download}`pre_post_lengths.py <../../media/scripts/pre_post_lengths.py>`,
   {download}`synapse_length_agreement.py <../../media/scripts/synapse_length_agreement.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python gap_junction_halves.py --out . --figure
   ```

   It takes under a minute. It prints how many halves have each finding and one row per annotator case, and writes
   `rc1_gj_checks.csv`, `rc1_gj_pairs.csv`, `rc1_gj_summary.csv` and `rc1_gj_halves.png`.

| `rc1_gj_summary.csv` column | Means |
|---|---|
| `Pairs`, `Junctions` | Sections where both halves have a line, and the pairs of halves they come from |
| `Copy_share` | The share of those sections where one line is a copy of the other |
| `Drawn` | Sections where the two lines were drawn separately |
| `Median_pct`, `Q1_pct`, `Q3_pct` | Without the copies: the median ratio and its quartiles, in per cent |
| `Spread`, `Spread_low`, `Spread_high` | Without the copies: the interquartile range of `LogRatio`, with a 95 % interval from resampling junctions |

## Read the result

```{figure} ../_static/figures/gap-junction-halves/rc1_gj_halves.png
:alt: Two panels, one above the other. Top, horizontal bars of gap junction halves per finding on a log scale, each bar labelled with its count; most findings are small, no partner is the largest. Bottom, two histograms of the ratio of the two halves' line lengths on a section: a solid green line for one annotator and a dashed orange line for two, both peaked at 1. Numbers in the text version below.
:width: 90%

Gap junction halves per finding (top) and the ratio of the two halves' line lengths on a section, copies left out
(bottom), from `gap_junction_halves.py --figure` (RC1 OData, 2026-12-07).
```

Text version: Two panels, one above the other. Top, horizontal bars of gap junction halves per finding, on a log scale, under the title 8751 gap junction halves, 3962 linked pairs: no partner 826, two partners 3, partner not a gap junction 8, one-way link 0, stored twice 0, same cell 172, sections differ 133. Bottom, two histograms on a log count axis of one half's line length over the other's on a section, on a log axis that reaches the largest ratio, about 2.2 either way, copies left out: a solid green line for 1196 section pairs one annotator drew twice (86 percent of 8417 are copies), narrow and peaked at 1, almost all between 0.8 and 1.3; a dashed orange line for 32 pairs two annotators drew (94 percent of 510 are copies), scattered from about 0.7 to 2.2.

What RC1 showed (2026-12-07): 8,751 gap junction halves and 3,962 linked pairs.

- **Every link between two halves is two-way and stored once.** No `one-way link`, no `stored twice`.
- **About one half in ten has no partner** (826). Six in ten are on AII amacrine cells (`GAC Aii`) and ON cone
  bipolar cells (labels starting `CBb`). Each is a junction whose partner nobody has traced yet; a coupling map leaves
  it out.
- **172 pairs have both halves on one cell**, on 90 cells, most of them ON cone bipolar cells (`CBb4w`, `CBb4`,
  `CBb5`). In a sample of 40, the centres of the two halves lie 13 to 78 nm apart, so they face each other across one contact. Either
  two processes of one cell meet there, or one process belongs to another cell and was joined to this one. Decide in
  the tissue. A coupling map between cells drops these; a per-cell count of gap junctions counts each twice.
- **133 pairs cover different sections.** Mostly one section more on one side (93 of them); in some, one half is
  drawn on one section and the other on four or five.
- **Few mismatches of type or partner.** 8 halves are linked to another type (`Glial Adjacency`, `Adherens`, a `BC
  Conventional Synapse`), and 3 halves have two partners; in two of them the partners have consecutive structure
  IDs, which suggests one partner half drawn twice.
- **Most second lines are copies.** On 86 % of the sections one annotator drew both halves of, and on 94 % where two
  did, the two lengths agree within 0.5 %. Viking keeps the name of the last person to change a line, so a copy that a
  second person later moved counts as drawn by two annotators. A copy is not a second measurement: the junction's size on that
  section was measured once.
- **Lines drawn twice by one annotator agree within about 3 %.** Without the copies, the middle half of the ratio runs
  from -3 to +3 % (spread 0.059, interval 0.058 to 0.060), tighter than conventional synapses on the pre-post page.
  Two annotators: only 32 sections drawn twice, middle half +1 to +33 % (spread 0.28, interval 0.12 to 0.46); too few
  to say more than that they agree less.

## Look at one cell

AII amacrine cell 476 (`GAC Aii`) has two junctions with both halves on itself. Start `python` in the folder and
paste:

% check: run
```python
from gap_junction_halves import checks, read_halves
from synapse_length_agreement import contact_lines

halves, links = read_halves()
sections = contact_lines(["Gap Junction"])
found = checks(halves, links, sections)
print(found[found["Cell"] == 476])
print(sections[sections["ParentID"].isin([10473, 10445])][["ParentID", "Z", "Length_um", "Annotator"]])
```

Halves 10445 and 10473 are both on cell 476, on sections 265 to 267, with the same lengths: one annotator drew one
and copied it. Filter `found` by `Cell` or `Label` for the cells you analyse. In Viking, press **F12** (**Go to
Location ID**) and enter the `Location` number.

## Fix what you find

You need an account that may edit the volume ([Connect to a volume](connect-to-a-volume.md)). If the cell is not
yours, read [Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)
first.

| `Check` | What to look for in the tissue | Page |
|---|---|---|
| `no partner` | The cell on the other side of the junction | [Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md), [Trace a gap junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md) |
| `two partners` | Two halves on one partner membrane: one is extra | [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md) |
| `partner not a gap junction` | Whether the contact is a gap junction or the other type | [Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md), [Fix a synapse half on the wrong cell or type](fix-a-synapse-half-on-the-wrong-cell-or-type.md) |
| `one-way link` | Nothing: the link needs **Bidirectional** | [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) |
| `same cell` | Whether both processes really belong to the cell | [Split or merge a cell](split-or-merge-a-cell.md), [Fix a synapse half on the wrong cell or type](fix-a-synapse-half-on-the-wrong-cell-or-type.md) |
| `sections differ` | Whether the junction is visible on the sections only one half covers | [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md) |

## Use it in an analysis

1. **Run the checks on your classes** before you count gap junctions or map coupling. Report how many halves have no
   partner; a coupling map rests only on the linked ones.
2. **Decide what to do with same-cell pairs** and say so: leave them out of a map between cells, and count them once
   in a per-cell count.
3. **Measure junction size on one half.** Most second lines are copies, so the two halves are not two measurements.
   Where `sections differ`, the halves' sums differ; use the half with more sections, or the union, and say which.
4. **Report** the date of the query ([Make an analysis reproducible](make-an-analysis-reproducible.md)) and
   annotators only as anonymous ids.

## Limits

- **Last person to change the line.** `Username` names the last person who changed a line, not who drew it.
- **Copies are found by length.** Two lines drawn separately that agree within 0.5 % count as copies.
- **Lines only.** Halves drawn as circles have no length and are left out of the length pairs.
- **The script finds; you decide.** A `same cell` pair or a `partner not a gap junction` can be right. Look at it in
  the tissue before you change anything.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'pre_post_lengths'` | A helper script is not in the folder | Download all four scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
| An empty table after filtering `found` by a cell | That cell's gap junctions have no findings | Nothing to fix |
