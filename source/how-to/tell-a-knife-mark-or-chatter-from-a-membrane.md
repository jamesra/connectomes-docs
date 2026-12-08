---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21"
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "connectomes-docs:media/scripts/knife_mark_figures.py (the figure: RC1 sections 103 to 105 at volume X 96300 Y 52800, views fitted from OData circles, Viking's Auto contrast)"
  - "RC1 public tiles, read 2026-12-07 (whole-section overviews of sections 96 to 125 at downsample 64, mapped to volume space: straight pale marks on sections 103, 104, 107, 110 and 111; no chatter found)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/Util.cs (CoordinatesToCopyPaste: the Ctrl+C position text)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag, Shift+Q)"
  - "connectomes-docs:source/how-to/tell-a-folds-crease-from-a-membrane.md, trace-a-cell-across-a-fold.md, trace-a-cell-across-a-torn-section.md, recognise-damaged-and-missing-sections-while-tracing.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, draw-outlines-pen-and-segmentation.md, use-unknown-structure-the-questionable-tag-or-a-note.md, report-a-bad-section.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (circles near volume X 96300 Y 52800 on sections 103 to 105; Locations(1472593) on section 104, 2026-12-07)"
---

# Tell a knife mark or chatter from a membrane

How to tell whether a straight line, or a set of evenly spaced stripes, is left by the knife that cut the sections
rather than by a membrane, and what to draw when one crosses the process you are tracing.

Why it matters: an outline follows membranes. A knife mark runs straight through processes; an outline that follows
it cuts a process in two or ends a cell where the tissue goes on. Chatter stripes change the grey level in bands, and
a band edge can pass for a membrane or hide a faint one. Either way the cell's shape and its contacts would come from
the knife, not from the tissue.

The dark lines of a fold are in [Tell a fold's crease from a membrane](tell-a-folds-crease-from-a-membrane.md); white
gaps with ragged edges are in [Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md).

## What the knife leaves

The sections are cut one after another by the same knife edge, which moves across the block in one direction.

- **Knife mark** (score): a nick in the edge, or a speck of debris caught on it, ploughs a groove along the cutting
  direction. The section is thinner there, so the mark is usually a pale straight line or band, and it may split
  along its length. A nick stays on the knife: it marks every section cut with that part of the edge, at the same
  place, until the knife is moved. A speck of debris marks one section or a few.
- **Chatter**: the knife or the block vibrates during the cut, so the section comes off thicker and thinner in turn.
  It shows as light and dark stripes at a regular spacing, parallel to the knife edge, which is across the cutting
  direction. It covers a large part of the section, sometimes all of it.

Both belong to the section, not to the cells. They cross processes, organelles and cell bodies alike.

<!-- media wanted: chatter on an example volume (source/reference/example-volumes.md): a zoomed-out view with evenly
spaced light and dark stripes across the section, and the same place on the next section without them. None was
found on RC1 sections 96 to 125 on 2026-12-07. -->

## Compare the line with a membrane and a crease

Look at your tracing zoom first, then zoom out until you see the whole line, and in until membranes are several
screen pixels thick ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)). Hold
**Space** so annotations don't cover it.

| Sign | Membrane | Knife mark | Crease of a {term}`fold` | Chatter |
| --- | --- | --- | --- | --- |
| Shape | Curves round one process and closes | Dead straight, often from one edge of the section to the other | Straight or one smooth curve, often from a fold's band | Many parallel stripes, evenly spaced |
| Grey level | A thin sharp dark line | Paler than the tissue round it; may hold a white split | Darker than any membrane, blurred | Whole bands lighter and darker in turn |
| What it crosses | Nothing: it stops at the next membrane | Everything: membranes, organelles, nuclei | Everything | Everything |
| The two sides | Different contents: two processes | The same process continues | The same process continues | The same process continues |
| Direction | Any | Parallel to the other knife marks on the section | Any | Across the knife marks' direction |
| Adjacent sections | There, a little shifted | Gone; or, for a nick, at the same place on a run of sections | Gone | Gone, or in other places |

The adjacent sections settle most cases. A line that is gone on both neighbours is a defect of that section. A
straight line at exactly the same place on many sections in a row, crossing different processes on each, is a nick
in the knife. A membrane is there on the neighbours too, but moves a little and follows its process.

## The steps

1. Zoom out once or twice and follow the line. Look for its ends and for other straight lines beside it. Several
   parallel straight pale lines on one section are knife marks. Evenly spaced bands across the section are chatter.
2. Zoom in where the line meets your process. Look for an organelle, a nucleus or a vesicle cloud that it runs
   straight through.
3. Step one section each way with **Plus** and **Minus**, and back. Look at your process where the line was.
4. Decide, and draw:

   | You see | What to draw on this section |
   | --- | --- |
   | A membrane | Outline the process along it, as usual. |
   | A knife mark across your process | Outline the whole process, across the mark, along its own membranes. The tissue on both sides is the same process. |
   | A knife mark that split the section, with a white gap across your process | Draw the process on both sides of the gap as one outline, as across a tear ([Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md), "Follow a process across the tear"). |
   | A knife mark that runs along your process, so the process lies in the pale band | Outline it where its membranes show; where they fade in the band, follow its width from the sections on each side. If you can't place an edge, tag that location **Questionable** (**Shift+Q**) with a note. |
   | Chatter across your process | Outline along the membranes, not along the edges of the bands. In a pale band, raise the contrast to see a faint membrane ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)). |
   | You can't tell | Draw your best guess and tag that location **Questionable** with a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

5. If you use segmentation proposals, check that the proposal's edge follows the membranes, not the mark or a band
   edge, before you accept it; if it stops at the mark, draw the outline with the pen instead
   ([Draw outlines](draw-outlines-pen-and-segmentation.md)).
6. Never mark a synapse or gap junction on a knife mark or at a band edge. Check the contact on the adjacent sections
   first.

## Example: RC1 section 104

```{image} ../_static/figures/knife-mark/knife-mark.jpg
:alt: Four electron micrographs of the same place in RC1, two by two. First section: cell bodies and neurites, no straight line. Second: a pale straight band runs top to bottom across cell bodies and neurites, with a ragged white split. Third: no pale band, but a thin dark straight line from the top edge to the right edge. Zoom of the second: pale flat tissue, faded membranes and white gaps along the band.
:target: ../_static/figures/knife-mark/knife-mark.jpg
```

Text version: top left is section 103, about 28 micrometres across; top right is section 104 at the same place, with a yellow box marking the close view; bottom left is section 105 at the same place; bottom right is section 104 zoomed in on the box, about 5 micrometres across.

Top right: on RC1 section 104 a pale band runs dead straight from top to bottom, through a cell body and the neurites
beside it, with a white split along part of it. Top left and bottom left: sections 103 and 105 at the same place have
no band; the cell bodies and neurites are whole. Bottom right: the box on 104, zoomed in. Inside the band the tissue
is pale and flat and the membranes fade; the split opens as white gaps. The dark straight line on 105 is a different
defect, a crease ([Tell a fold's crease from a membrane](tell-a-folds-crease-from-a-membrane.md)): darker than
the membranes, not paler.

This mark is on section 104 only, so it is not a nick that stayed on the knife. Other straight pale marks on RC1 sections 103 to
111 run the same way, nearly top to bottom in Viking's view, so on these sections that is the direction to expect.

To see it in Viking, press **F12** and enter `1472593`: a location just right of the mark. Or press **Ctrl+G**,
paste this position and click **Go**:

```text
X: 96300.0	Y: 52800.0	Z: 104	DS: 8.00
```

% check: odata Locations(1472593)?$select=ID,ParentID
```json
{"ID": 1472593, "ParentID": 173865}
```

The figure is made by
[`media/scripts/knife_mark_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/knife_mark_figures.py).
It only reads annotations.

```{note}
Older cells drawn with circles may show Hopscotch: circles that step back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). A circle chain that stops at a knife mark is
not a reason to stop the cell; redraw the process with outlines across it.
```

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A dead straight pale line through a nucleus or a mitochondrion | A knife mark | Outline the process across it, as in step 4. |
| A straight line at the same place on many sections in a row, and the tissue on its two sides lines up | A nick in the knife | Trace across it on each section, as in step 4. |
| A straight line at the same place on many sections, and the tissue on one side is shifted against the other | Not a knife mark: a fault in the mosaic or the registration | [Report a bad section or registration](report-a-bad-section.md) with a position (**Ctrl+C**). |
| A straight line darker than any membrane | A crease, not a knife mark | [Tell a fold's crease from a membrane](tell-a-folds-crease-from-a-membrane.md). |
| A white band with ragged edges that runs in any direction | A tear | [Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md). |
| A square grid of faint straight steps in brightness, zoomed out | The edges of the image tiles in the mosaic, not the knife: lines in two directions at the tile spacing | Ignore them: the tissue lines up across each step. |
| An outline or proposal that ends at a straight line across the process | It followed a knife mark | Redraw it along the process's membranes. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
