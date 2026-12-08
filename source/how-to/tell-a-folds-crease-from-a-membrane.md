---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21"
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "connectomes-docs:media/scripts/crease_or_membrane_figures.py (the figure: RC1 sections 253 and 254, views fitted from OData circles, Viking's Auto contrast)"
  - "connectomes-docs:media/scripts/damaged_section_figures.py (the fold on RC1 section 253: its centre and the thin crease beside it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/Util.cs (CoordinatesToCopyPaste: the Ctrl+C position text)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag, Shift+Q)"
  - "connectomes-docs:source/how-to/trace-a-cell-across-a-fold.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, recognise-damaged-and-missing-sections-while-tracing.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, draw-outlines-pen-and-segmentation.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (circles near the crease on sections 253 and 254; Locations(1375592) on section 253, 2026-12-07)"
---

# Tell a fold's crease from a membrane

How to tell, at the zoom you trace at, whether a dark line is a membrane that bounds a process or a crease left by a
{term}`fold` in the section, and what to draw when a crease crosses the process you are tracing.

Why it matters: an outline follows membranes. If it follows a crease instead, it cuts a process in two, joins half of
it to a neighbour, or ends the cell at a line that is not in the tissue. The cell's shape, its volume and every
contact counted on it then come from the defect, not from the cell.

The wide dark band of a fold, and how to trace past it, are in [Trace a cell across a fold](trace-a-cell-across-a-fold.md).
How to tell a fold from a synapse is in
[Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md).
This page is about the thin lines: a crease that runs on from a fold's band, or a narrow fold on its own.

## What a crease is

Where a section folds, it turns over on itself along a line. That line is a crease. A crease can be:

- **a single dark line:** the section bent sharply but did not lie doubled;
- **a narrow band with two dark edges:** a fold too narrow to look like a band at a glance. Each edge is a crease, and
  between them two or more layers of the section lie on top of each other.

A crease belongs to the section, not to the cells. It runs across the tissue the way a crease runs across a sheet of
paper, whatever is printed on it. Membranes belong to the cells: each one is the edge of a process.

## Compare the line with a membrane

Look at the line at your tracing zoom first, then zoom in until membranes are several screen pixels thick
([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)). Hold **Space** so the
annotations don't cover it.

| Sign | Membrane | Crease |
| --- | --- | --- |
| Where it runs | Curves round one process and closes into its outline; meets other membranes where three processes touch | Straight, or in one smooth curve, across many processes; never closes round anything |
| What it crosses | Nothing: it stops at the next membrane | Membranes, mitochondria, vesicle clouds: it cuts through them |
| Its edge | Thin and sharp; between two cells, two sharp lines with a narrow pale gap | Broader and blurred, darker than any membrane; a narrow fold shows two such lines with a dark smear between |
| The two sides | Different contents: two processes | The same contents on both sides: one process, crossed |
| Length | One process's outline | Many micrometres; zoomed out, it often runs into a fold's band or to the edge of the section |
| Adjacent sections | There too, a little shifted | Gone: the processes it crossed are whole |

A line that cuts through an organelle, or that is gone on both neighbouring sections, is a crease. One sign alone
can mislead: a membrane cut at a slant is blurred too, and long straight membranes run side by side in a bundle of
processes. The adjacent sections settle it.

## The steps

1. Zoom out once or twice and follow the line. If it runs into a fold's band, or straight across several processes,
   suspect a crease.
2. Zoom in on the place where it meets your process. Look for a membrane or an organelle that the line cuts through.
3. Step one section each way with **Plus** and **Minus**, and back. Look at your process where the line was.
4. Decide, and draw:

   | You see | What to draw on this section |
   | --- | --- |
   | A membrane | Outline the process along it, as usual. |
   | A single-line crease across your process | Outline the whole process, across the crease, along its own membranes. The tissue on both sides is the same process. |
   | A narrow fold (two edges) across your process | As for a fold: if the process is clear of it, outline it; if the fold covers or cuts it, place nothing on this section and link across from the next good section ([Trace a cell across a fold](trace-a-cell-across-a-fold.md), "Follow a process past the fold"). |
   | You can't tell | Draw your best guess and tag that location **Questionable** (**Shift+Q**) with a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

5. If you use segmentation proposals, check that the proposal's edge follows the membranes, not the crease, before
   you accept it; if it stops at the crease, draw the outline with the pen instead
   ([Draw outlines](draw-outlines-pen-and-segmentation.md)).
6. Never mark a synapse or gap junction on a crease. A crease is darker than a membrane and can look like a
   thickening; the signs are in
   [Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md).

## Example: RC1 section 253

```{image} ../_static/figures/crease-or-membrane/crease.jpg
:alt: Three electron micrographs from RC1. Left, a black fold in the lower left corner with a narrow dark band with straight edges running from it across several neurites; a yellow box marks the band. Middle, zoomed on the box: two straight, blurred dark lines cross processes and mitochondria while the sharp membranes curve round each process. Right, the next section at the same place: whole processes, no straight band.
:target: ../_static/figures/crease-or-membrane/crease.jpg
```

Text version: the left panel is section 253 zoomed out, about 7 micrometres across; the middle panel is section 253 zoomed in on the yellow box; the right panel is section 254 at the same place and zoom.

Left: RC1 section 253 zoomed out. A narrow fold leaves the edge of the large fold (lower left) and runs to the right
across the neurites. Middle: the yellow box, zoomed in. Its two edges are creases: blurred, darker than the
membranes, and straight through several processes and the mitochondria in them. The membranes curve round each
process. Right: section 254 at the same place. The same processes and mitochondria are whole, and only their
membranes are there.

To see it in Viking, press **F12** and enter `1375592`: a location on a process just above the crease. Or press
**Ctrl+G**, paste this position and click **Go**:

```text
X: 49605.8	Y: 38549.8	Z: 253	DS: 2.00
```

% check: odata Locations(1375592)?$select=ID,ParentID
```json
{"ID": 1375592, "ParentID": 24294}
```

The figure is made by
[`media/scripts/crease_or_membrane_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/crease_or_membrane_figures.py).
It only reads annotations.

```{note}
Older cells drawn with circles may show Hopscotch: circles that step back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). A circle chain that stops at a crease is not a
reason to stop the cell; redraw the process with outlines across it.
```

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A straight dark line that cuts a mitochondrion in two | A crease | Outline the process across it, as in step 4. |
| A proposal or an outline that ends at a straight line across the process | The outline followed a crease | Redraw it along the process's membranes. |
| A long straight line that is still there on the adjacent sections | Membranes of processes running side by side in a bundle, not a crease | Trace them as membranes. |
| A straight line that crosses processes in the same place on many sections in a row | Not a crease, which is on one section only: a knife mark, or sections that don't line up | If the tissue on both sides lines up, it is a knife mark: [Tell a knife mark or chatter from a membrane](tell-a-knife-mark-or-chatter-from-a-membrane.md). If it doesn't, [report a bad section or registration](report-a-bad-section.md) with a position (**Ctrl+C**). |
| A pale line with ragged edges and nothing in it | A tear, not a crease | [Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md). |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
