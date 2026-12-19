---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/synapse_length_agreement.py
  - connectomes-docs:media/scripts/compare_cell_class.py (CONTACTS, get_all)
  - connectomes-docs:media/scripts/soma_circle_agreement.py (the same method, for soma circles)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Username: last username to modify the row; Radius: STLength / 2 of a line; Created, LastModified)"
  - "Viking:Servers/AnnotationDatabase/dbo/Functions/ufnStructureArea.sql (Area: sum of STLength x scale)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 3 polyline, 5 open curve)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; every Structure of the five contact types with its cell; every cell's Label; every Location with TypeCode 3 or 5 with its Radius, Username, Created and LastModified; 2026-12-06)"
---

# Measure how consistently annotators size synapses

Find out how much a synapse's drawn size depends on who drew it: each annotator's contact lines against the lines
other annotators drew on the same contact a section or two away, the jump in length where one annotator hands over
to another, and what the mix of annotators does to each cell class. The script reads RC1's public OData service; no
account and no Viking. It shows annotators only as anonymous ids.

An annotator draws a synapse or gap junction as a line along the contact on every section it crosses (for a ribbon
synapse along the ribbon, for a postsynapse along the thickened membrane opposite;
[Recognise structures](../explanation/recognise-structures.md)). The server's contact area is the sum of those lines'
lengths times the section thickness ([Measure synapse size and position across a class](measure-synapse-size-and-position.md)).
So if one annotator draws lines longer, the areas of every contact they drew are larger by the same share, and a size
difference between classes could come from the drawing. This page measures that; it does not measure how far the
lines lie from the true extent of the contact.

The method is the one of [Measure how consistently annotators draw soma circles](measure-how-consistently-annotators-draw-soma-circles.md),
applied to lines.

## What the script measures

`synapse_length_agreement.py` reads every line (polyline or open curve) of every contact of five types: Ribbon
Synapse, Conventional, BC Conventional Synapse, Postsynapse and Gap Junction. It sums the lines of one contact on one
section (Viking keeps a line's length as twice its `Radius`), so each row is one contact on one section.

| Output | Means |
|---|---|
| `Annotator` | An anonymous id: `A01` drew the most contact lines in RC1, `A02` the next. `unknown`: the line has no user name, a network address in place of one (early clients), or two people drew lines of the contact on that section. The ids are not the ones on the soma-circle page |
| `Offset_pct`, `Low_pct`, `High_pct` | Per annotator: the median of their line's length against the median length of the lines other annotators drew on the same contact within 2 sections, in per cent, with a 95 % interval from resampling contacts. Reported for annotators with 200 or more such sections on 50 or more contacts |
| `Step`, `Handover` | For two consecutive sections of a contact: the change of length (natural log of the ratio), and whether two different annotators drew them |
| `SameStep_pct`, `HandoverStep_pct` | Per contact type: the median step where one annotator drew both sections, and at a handover, in per cent |
| `MixOffset_pct`, `Main`, `Main_share`, `Unrated_share` | Per cell class with contact lines on 5 or more cells: the offset the class's mix of annotators alone would give its contact lengths; the annotator who drew the largest share, and that share; the share by annotators without a reported offset |

Viking keeps on each shape the user name of the last person to change it (`Username`), not the person who first
drew it. A line lengthened by a reviewer counts as the reviewer's. The shape's `LastModified` time cannot sort this
out in RC1: about two thirds of the contact lines carry a modification time from one day in November 2026, with
dozens of different user names on them, so that update did not replace the names.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`synapse_length_agreement.py <../../media/scripts/synapse_length_agreement.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python synapse_length_agreement.py --out . --figure
   ```

   It takes about a minute. It prints how many contacts and annotators it found, one row per annotator, the steps
   between sections, one row per contact type and one row per class, and writes
   `rc1_synapse_annotator_offsets.csv`, `rc1_synapse_steps.csv`, `rc1_synapse_types.csv`,
   `rc1_synapse_class_offsets.csv` and `rc1_synapse_length_agreement.png`.

## Read the result

```{figure} ../_static/figures/synapse-agreement/rc1_synapse_length_agreement.png
:alt: Two panels. Top, a dot plot of 17 anonymous annotators, each dot the median length of their contact lines against other annotators' lines on the same contact, with a 95 percent interval and a dashed line for all annotators. Bottom, two histograms of the length change between consecutive sections of a contact, for the same annotator (green) and after a handover (orange), which almost coincide.
:width: 90%

How long each annotator draws a contact line against the others (top), and the length change between sections where
one annotator kept drawing and where another took over (bottom), from `synapse_length_agreement.py --figure` (RC1
OData, 2026-12-06).
```

Text version: top, 14 dots lie between about minus 6 and plus 1 percent; three lie higher, at about plus 7 (A09), plus 12 (A13) and plus 15 percent (A23); the dashed line for all annotators is at 0. Bottom, the same-annotator histogram has a median of 24 percent and the handover histogram a median of 25 percent; both fall from a peak at 0 with a long tail piled at 150 percent.

What RC1 showed (2026-12-06):

- **Most contacts have one annotator.** 232,977 contact sections on 94,872 contacts; a contact spans a median of 2
  sections. 14,065 of 93,897 contacts with a named annotator were drawn by two or more. 1.7 % of the sections have
  no usable user name.
- **Most annotators agree within a few per cent; three draw longer.** 43,670 sections on 14,013 contacts had
  another annotator's line within 2 sections. 17 annotators drew enough to be rated. 14 of them lie between -5.7 %
  (A14) and +1.2 % of length. A09, A13 and A23 draw lines 7.4, 11.9 and 14.6 % longer (95 % intervals above +5 %).
  For the four who drew most (A01 to A03 and A06, 2,319 to 4,805 contacts each) the offset is within -2.5 to
  -0.5 %.
- **A contact's length changes a lot from section to section anyway.** Between consecutive sections the length
  changes by a median of 24 % when one annotator drew both (109,491 pairs) and 25 % at a handover (18,312 pairs).
  The contact's shape, not the hand, makes most of the change. Single sections sit between -22 and +26 % of their
  neighbours (quartiles), whoever drew them.
- **The same holds for each contact type.** Ribbon synapses, conventional and BC conventional synapses,
  postsynapses and gap junctions all step by 23 to 27 %, with or without a handover; 7 to 17 % of their steps are
  handovers (`rc1_synapse_types.csv`).
- **Class mixes cancel out.** Every class with contact lines on 5 or more cells was drawn by 2 or more annotators;
  the offset the mix alone gives a class runs from -1.8 % (`CBb4w`) to +0.7 % (`CBa`) of length.

So in RC1 a difference in contact length or area between two classes of more than a few per cent does not come from
who drew the lines. Whether all lines run the full length of the contact is a separate question these numbers
cannot answer.

## Check a class or a contact before you report a size

1. **Your class.** Open `rc1_synapse_class_offsets.csv` and find your classes. Compare the difference in
   `MixOffset_pct` between two classes with the difference in length or area you found. Check `Unrated_share`: the
   share drawn by annotators with too few sections to rate, or without a user name. Classes with few contacts (a
   few dozen) can lean on one annotator (`Main_share`).
2. **One contact.** In Python, see who drew a contact's sections (ribbon synapse 12576 changes hands six times):

   % check: run
   ```python
   from synapse_length_agreement import annotator_offsets, contact_lines, neighbour_offsets

   sections = contact_lines()
   print(sections[sections["ParentID"] == 12576][["Z", "Length_um", "Annotator", "Cell", "Label"]])
   offsets = neighbour_offsets(sections)
   print(annotator_offsets(offsets))
   ```

   `contact_lines()` returns one row per contact and section, with `ParentID` (the contact), `Type`, `Cell`,
   `Label` (the cell's class), `Length_um`, `Lines` and `Annotator`. `neighbour_offsets(sections)` gives one row per
   compared section (`Offset` is the natural log of the length ratio); `section_steps(sections)`,
   `type_summary(sections, steps)` and `class_offsets(sections, annotators, offsets)` give the other tables.
3. **Look at it.** Open the contact in Viking ([Find a cell](find-a-cell.md)) and step through a handover: see
   whether both annotators' lines end where the synaptic density ends.

## Report

- That the contacts were drawn by several annotators, the spread of annotator offsets (here -6 to +15 % of length)
  and your classes' `MixOffset_pct`.
- The date of the query ([Make an analysis reproducible](make-an-analysis-reproducible.md)). The anonymous ids are
  ranks on that date and change when annotators draw more; don't compare ids across dates or with other pages.
- Don't publish user names: report annotators as anonymous ids.

## Limits

- **Relative, not absolute.** Every offset is against other annotators. If all annotators stop the line short of the
  contact's end, this page cannot see it.
- **Last person to change the line.** A reviewer's correction is credited to the reviewer, and `LastModified` cannot
  tell which lines a person edited (see above).
- **Few comparisons per contact.** A contact spans a median of 2 sections, so most offsets rest on one neighbouring
  section. An annotator who mostly drew the middle sections of contacts, where they are longest, would show a
  positive offset without drawing differently. Look at a few of their contacts in Viking before you discount their
  lines.
- **Only lines.** Contacts drawn as circles or points have no length and are not read
  ([Measure synapse size and position across a class](measure-synapse-size-and-position.md)).
- **Curves are measured on their control points**, as the server measures area
  ([Annotation records](../reference/annotation-records.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'compare_cell_class'` | The helper script is not in the folder | Download both scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
| An annotator's id is different from last time | Ids are ranks by number of contact lines on the day of the query | Compare offsets within one run |
