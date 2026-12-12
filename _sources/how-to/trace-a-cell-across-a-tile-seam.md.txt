---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (DrawSection: each visible camera tile is drawn through the section's mosaic transform; ColorizeTiles; ShowTileMesh draws each tile's mesh and file name at the finest level on screen)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Section menu: Colorize Tiles, Show Tile Mesh, Section Specific Transforms, Channel)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace: Enter links to the location placed last, on any section)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag, Shift+Q; Toggle Untraceable Tag, Shift+U)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (annotations are stored in mosaic space; after a rebuild every vertex follows the tile it was drawn on, the tile whose image centre is nearest where two overlap; overlap disagreements are listed for the annotators)"
  - "connectomes-docs:source/how-to/check-a-registration-with-the-mesh-views.md, report-a-bad-section.md, make-one-section-look-different.md, check-your-cells-after-a-section-was-rebuilt-or-remapped.md, trace-a-cell-across-a-torn-section.md, recognise-damaged-and-missing-sections-while-tracing.md, draw-outlines-pen-and-segmentation.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
---

# Trace a cell across a tile seam

How to tell a {term}`tile` seam from a membrane in Viking, what to draw when a seam crosses the process you trace, and
when to report it.

Why it matters: each section is a mosaic of camera tiles, and where two tiles are placed a little wrong, the tissue
jumps along a straight line. An outline that stops at that line ends a process the tissue continues; one that bends
along it gives the process a notch or a bulge it doesn't have; a link that follows a doubled strip joins the wrong
profile. The cell's shape, and the contacts counted on it, would then come from the mosaic, not from the tissue.

Folds, tears and knife marks are faults in the section itself:
[Trace a cell across a fold](trace-a-cell-across-a-fold.md),
[Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md) and
[Tell a knife mark or chatter from a membrane](tell-a-knife-mark-or-chatter-from-a-membrane.md).
A seam is a fault in how the tiles were put together; the tissue under it is whole.

## What a seam is

The microscope images each section as many overlapping tiles. Nornir places each tile in the section's
{term}`mosaic`, and Viking draws every tile where the mosaic puts it. Where two tiles overlap, you see one of them
over the other, so the edge of the tile on top is a line across the tissue. When the two tiles are placed right, that
line is invisible: the same membranes continue across it.

When they are placed a little wrong, the line shows as a **seam**:

| What you see along the line | What happened |
| --- | --- |
| Membranes jump sideways: each process is offset where it crosses the line | The two tiles are shifted against each other along the line. |
| A strip of tissue shows twice, once on each side | The tiles sit too far apart, so the overlap is shown twice. |
| Processes are cut short and continue a little further on, with a strip missing | The tiles sit too close, so the overlap hides a strip. |
| Brightness or contrast changes in a straight step | The two tiles were imaged a little differently. The tissue is placed right; trace across it as if it were not there. |

## Tell a seam from a membrane

1. Choose **Section → Colorize Tiles**. Each tile is tinted its own colour. A line that runs exactly along the border
   between two tints is a tile edge. Choose it again to turn it off.
2. Check the line against the signs below.

| Sign | Seam | Membrane |
| --- | --- | --- |
| Shape | Straight, along a tile border; may turn at a tile corner | Curves round one profile |
| Length | Runs on through every process it meets, for a tile's width | Ends where the profile ends |
| What it does to the processes | Offsets, repeats or cuts all of them by the same amount | Separates two processes; each continues on its own side |
| The line itself | No dark double line: just a change of image | A dark line of membrane, double where two cells meet |
| Sections above and below | Nothing there: the processes are whole | The same boundary, moved a little |

How to see the tile meshes and compare the section's other mosaics is in
[Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md).

## Follow a process across the seam

Work with outlines ([Draw outlines](draw-outlines-pen-and-segmentation.md)).

1. On the last section before the seam section, place the cell's outline as usual.
2. Step onto the seam section. Find your process on the side where most of it lies, by its neighbours: the same
   group of processes is there.
3. Decide what to draw:

   | Where your process is on the seam section | What to do |
   | --- | --- |
   | Clear of the seam | Outline it as usual. |
   | Crossed by the seam, offset a little on the two sides | Draw one outline that follows the membrane where the image shows it on each side, and crosses the seam where the membrane meets it. Don't straighten the jump or average the two sides. |
   | Crossed by the seam, with a strip shown twice or a strip missing | As above: follow the membrane on each side as you see it. Don't add the missing strip, and don't leave out the repeated one. |
   | So close to a tile corner, or so badly offset, that you can't tell which part on the far side is yours | Place nothing on this section. Step on to the next good section and press **Enter** to link across ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section"). |

4. Say in the cell's notes which section has the seam and what you drew there
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
5. Report the seam with its position ([Report a bad section or registration](report-a-bad-section.md)), once per
   seam, whoever's cells it crosses.

Why "as you see it": annotations are stored on the mosaic, and when the operators rebuild the section, each point of
an outline moves with the tile it was drawn on. A point you placed on the tile on the left moves with that tile, a
point on the right with the other. If you followed the membranes on each side, the outline fits the tissue again once
the seam is closed. If you straightened the jump, both halves of the outline come out wrong. What the rebuild changes
is in [Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md).

Don't trace on another mosaic to avoid the seam (**Section → Channel**): the annotations and the registration belong
to the volume's default mosaic, so on another one the tissue sits beside them
([Make one section look different](make-one-section-look-different.md)). Look, then switch back before you draw.

## Synapses and gap junctions at a seam

A contact cut by a seam is drawn the same way: the line or outline follows the membrane on each side. Check the
contact on the sections above and below before you link the halves: a seam that offsets the two sides of a cleft can
make two processes seem to touch where they don't, or hide a contact that is there. If only the seam section shows
the contact, don't place it there; place it on the sections where it is clear.

## When to tag Questionable

Tag the location you doubt **Questionable** (**Shift+Q**) and write a note
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)) when:

- several processes of the same size come out on the far side of the seam and you can't tell which is yours;
- the seam runs along your process, so the process lies under the tile edge for most of its width;
- the same seam, at the same place, crosses your process on several sections in a row.

The note says which sections have the seam and what you compared. Don't tag a link Questionable only because it jumps
sideways on the seam section: that jump is the seam. If you can't pick up the process on any section past it, tag its
last location **Untraceable** (**Shift+U**) instead ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

<!-- media wanted: one RC1 section with a visible tile seam crossing neurites: the plain view, the same view with Colorize Tiles, and the same place on the section above, side by side; an outline drawn across the seam following the membrane on each side. Find a seam from a Grid mosaic report or from the review site's image_overlap questions; crop out tile-name labels. -->

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A straight line offsets every process it crosses, along a tile border | A tile seam | Trace as above and report it. |
| A straight line offsets processes, but crosses the middle of a tile | Not a seam: a fold, a knife mark or a tear | [Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md), first table. |
| The whole section, or a large region, is shifted against the sections above and below, with no line inside the section | A registration error, not a seam | [Report a bad section or registration](report-a-bad-section.md); don't link across it until the operator answers. |
| After a rebuild, an outline across a former seam is bent or split | It was drawn straightened across the jump, or a point sat where the two tiles overlapped | Redraw it on the new tissue; the operators list the overlap cases ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md), "Fix what the move left for a person"). |
| A seam shows on your computer but not on another one | Old tile images in your cache from before a rebuild | [Clear Viking's image cache](clear-vikings-image-cache.md). |
