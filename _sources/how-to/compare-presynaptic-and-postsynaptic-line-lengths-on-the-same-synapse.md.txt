---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/pre_post_lengths.py
  - connectomes-docs:media/scripts/synapse_length_agreement.py (contact_lines)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all, anonymous_annotators, percent)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql (SourceID, TargetID, Bidirectional)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Username: last username to modify the row; Radius: STLength / 2 of a line; Created)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; every Structure of the five contact types with its cell; every cell's Label; every Location with TypeCode 3 or 5 with its Radius and Username; every StructureLink; Locations of a sample of equal-length pairs with VolumeX, VolumeY, Created; 2026-12-07)"
---

# Compare presynaptic and postsynaptic line lengths on the same synapse

Measure how well the two halves of each RC1 chemical synapse agree in length, section by section, and how much
more they differ when two annotators drew them than when one did. The script reads RC1's public OData service and
needs no account and no Viking. It shows annotators only as anonymous ids.

A chemical synapse in Viking is two linked structures: the presynaptic half on one cell (a ribbon synapse, a
conventional synapse or a BC conventional synapse) and the postsynaptic half (`Postsynapse`) on the partner. The
annotator draws each half as a line along its side of the contact, on every section it crosses
([Recognise structures](../explanation/recognise-structures.md)). Where both halves have a line on the same section,
the two lengths describe one contact from its two sides. Their ratio shows how much a contact's measured size
depends on which side you measure, and how much on who drew it.

[Measure how consistently annotators size synapses](measure-how-consistently-annotators-size-synapses.md) compares
annotators on neighbouring sections of one half. This page compares the two halves on the same section.

## What the script measures

`pre_post_lengths.py` reads every contact line (as `synapse_length_agreement.contact_lines()` does: lines summed per
structure and section, anonymous annotator per section) and every structure link. It keeps the links from a
presynaptic half to a postsynaptic half, and pairs their lines section by section.

| Output | Means |
|---|---|
| `LogRatio` | Natural log of presynaptic over postsynaptic length on one section; 0 when they are equal |
| `Same` | One anonymous annotator drew both lines on that section; `False` when two did |
| `Copy` | The two lengths agree within 0.5 %: one line was made from the other (below), not drawn twice |
| `Copy_share` | Per presynaptic type, same or different annotators: the share of section pairs that are copies |
| `Median_pct`, `Q1_pct`, `Q3_pct` | Without the copies: the median ratio and its quartiles, in per cent (pre against post) |
| `Spread`, `Spread_low`, `Spread_high` | Without the copies: the interquartile range of `LogRatio` (0.14 is a middle half about ±7 % wide), with a 95 % interval from resampling presynaptic halves |

A ribbon often feeds two postsynaptic cells (a dyad). Each of its links is paired separately, so one ribbon line can
appear twice on a section; the resampling keeps those rows together.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`pre_post_lengths.py <../../media/scripts/pre_post_lengths.py>`,
   {download}`synapse_length_agreement.py <../../media/scripts/synapse_length_agreement.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python pre_post_lengths.py --out . --figure
   ```

   It takes one to two minutes. It prints how many links and section pairs it found and one row per presynaptic type
   and annotator case, and writes `rc1_pre_post_pairs.csv`, `rc1_pre_post_summary.csv` and
   `rc1_pre_post_lengths.png`.

## Read the result

```{figure} ../_static/figures/pre-post-lengths/rc1_pre_post_lengths.png
:alt: Three histograms, one above the other, of presynaptic over postsynaptic line length on one section, on a log axis from one quarter to four. A solid green line is for pairs one annotator drew and a dashed orange line for pairs two annotators drew; copies are left out. Top, Ribbon Synapse: broad and flat. Middle, Conventional, and bottom, BC Conventional Synapse: both peak sharply at 1, one annotator's peak taller and narrower.
:width: 90%

Presynaptic over postsynaptic line length on the same section, by presynaptic type, where one annotator or two drew
the lines, from `pre_post_lengths.py --figure` (RC1 OData, 2026-12-07).
```

Text version: top, Ribbon Synapse, 1 percent copies: both histograms are spread over the whole axis, with piles at both ends; the middle half runs from minus 47 to plus 33 percent for one annotator and minus 38 to plus 44 percent for two. Middle, Conventional, 75 percent copies: one annotator's peak is about twice as tall and narrow, with the middle half from minus 7 to plus 7 percent, against minus 16 to plus 11 percent for two. Bottom, BC Conventional Synapse, 30 percent copies: minus 7 to plus 10 percent for one annotator and minus 10 to plus 19 percent for two.

What RC1 showed (2026-12-07): 22,197 links from a presynaptic to a postsynaptic half; 20,134 of them have lines on a
shared section, in 48,737 section pairs. One annotator drew both lines in 85 % of the pairs.

- **Many conventional postsynapses are copies.** On 74 % (one annotator) to 81 % (two) of conventional synapse
  sections, and on 26 to 30 % of BC conventional synapse sections, the two lines have the same length within 0.5 %.
  In sampled pairs the two lines sit 6 to 15 pixels (about 13 to 33 nm) apart, and some were created years apart,
  so one line was most likely copied from the other and moved across the cleft. A copy carries no second measurement: the postsynaptic size of those contacts is the
  presynaptic size.
- **Lines drawn twice agree within about 7 % when one annotator drew both.** Leaving out the copies, conventional
  synapses have a median ratio of -1 % and a middle half from -7 to +7 % (spread 0.14); BC conventional synapses
  +2 %, -7 to +10 % (0.16).
- **Two annotators double the spread.** Where two annotators drew the halves, the middle half runs from -16 to
  +11 % for conventional synapses (spread 0.27, interval 0.23 to 0.31) and -10 to +19 % for BC conventional
  synapses (0.28). The median stays within 3 % of equal, so neither side is drawn systematically longer.
- **Ribbon synapses: the two lines measure different things.** The presynaptic line follows the ribbon, the
  postsynaptic line the postsynaptic membrane, and a ribbon usually faces two postsynaptic cells. The ratio spreads
  over a factor of four either way (middle half -47 to +33 % with one annotator), and a second annotator does not
  widen it (spread 0.84 against 0.92). Almost none are copies (under 1 %).

So for conventional synapses, the size of a contact measured on either side agrees within a few per cent when one
person drew both, about twice that when two did, and often isn't a second measurement at all. For ribbon synapses,
the presynaptic and postsynaptic lengths are different measures; don't use one for the other.

## Look at one synapse

Conventional synapse 7947, from an AII amacrine cell (`GAC Aii`) onto an OFF cone bipolar cell (`CBa`), crosses
eight sections; two annotators drew two of them. Start `python` in the folder and paste:

% check: run
```python
from pre_post_lengths import pair_summary, section_pairs, synapse_links
from synapse_length_agreement import contact_lines

sections = contact_lines()
pairs = section_pairs(sections, synapse_links(sections))
print(pairs[pairs["Pre"] == 7947][["Post", "Z", "PreLength_um", "PostLength_um", "Same", "Copy"]])
print(pair_summary(pairs[pairs["PreLabel"] == "GAC Aii"]))
```

`section_pairs()` returns one row per link and section, with `Pre`, `Post`, `Z`, both lengths in µm, both anonymous
annotators, both cells and their labels (`PreCell`, `PreLabel`, `PostCell`, `PostLabel`), `LogRatio`, `Same` and
`Copy`. Filter it by class, as the last line does for the AII amacrine cells' synapses, before you call
`pair_summary()`. To see a pair in the tissue, open the cell in Viking ([Find a cell](find-a-cell.md)) and go to the
section.

## Use it in an analysis

1. **Measure size on one side.** For conventional synapses, use one side throughout, and leave out or flag the
   copies when you count both sides as independent measurements. For ribbon synapses, say which side you measured;
   the ribbon and the postsynaptic density differ in length.
2. **Expect more scatter across annotators.** When a class's synapses and its partners' were drawn by different
   annotators, a pre-post comparison carries about twice the scatter of one annotator's. Put the annotator into the
   model ([Put annotator variance into class comparisons](put-annotator-variance-into-class-comparisons.md)).
3. **Report** the share of copies, the spread with one and with two annotators, and the date of the query
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)). Report annotators only as anonymous ids.

## Limits

- **Last person to change the line.** Viking keeps on each shape the user name of the last person to change it
  (`Username`), not the person who drew it. A reviewer who touched one half makes a pair count as two annotators.
- **One annotator may match on purpose.** Someone drawing both halves of a contact may draw the second to fit the
  first. The narrower spread with one annotator is agreement, not proof of accuracy.
- **Copies are found by length.** Two lines drawn independently that happen to agree within 0.5 % also count as
  copies. For conventional synapses drawn by one annotator, 23,061 pairs agree within 0.5 % and only 810 lie
  between 0.5 and 1.5 %, so nearly all are real copies.
- **Relative, not absolute.** The page compares two lines with each other. If both stop short of the contact's end,
  it cannot see it.
- **Gap junctions are left out.** Their two halves are the same kind of structure, and the links run both ways:
  [Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md) pairs them.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'synapse_length_agreement'` | A helper script is not in the folder | Download all three scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
| An empty table after filtering `pairs` by a label | The label is spelled differently, or its synapses have no lines | Check the label in `pairs["PreLabel"].unique()` |
