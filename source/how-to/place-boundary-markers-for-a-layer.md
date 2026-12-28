---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "James Anderson, review answer 2026-12-07 (boundary markers: points triangulated into a 3D mesh, depth from the distance between the two meshes; known only by StructureTypeID; one project's types are examples only)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Annotate IPL-INL Boundary TypeID 224 and Annotate IPL-GCL Boundary TypeID 235, AnnotationType Circle; keys Ctrl+I and Ctrl+Shift+I)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceStructureCommand.cs (a circle starts at the pointer, ResizeCircleCommand sizes it, LinkStructureToParentCommand is queued only when the type has a parent type)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (F1 help list, F3 and Enter continue the last placed annotation on another section only)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.110: Annotate IPL-GCL Boundary moved from Ctrl+Z to Ctrl+Shift+I in the shared settings file)"
  - "connectomes-docs:media/scripts/ipl_depth.py (reads every location of the two boundary types; SMOOTH_UM 10 µm; markers more than OUTLIER_SD from the surface fitted without them are left out and listed)"
  - "connectomes-docs:media/scripts/stratification.py (FAR_FROM_MARKERS_UM 20: FarFromMarkers % is IPL cable more than 20 µm from every marker)"
  - "connectomes-docs:media/scripts/boundary_marker_coverage.py (the coverage figure)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 224 and 235; every Location of their structures; Scale(); 2026-12-06)"
---

# Place boundary markers for a layer

How to mark where one tissue layer meets the next, on enough sections and densely enough that analyses can give every
annotation a depth between the two borders.

A {term}`boundary marker` is a special kind of annotation: a point on a layer border, with no parent and no links.
The analyses join all markers of one border into a surface and read depth between two such surfaces
([Boundary markers](../explanation/boundary-markers.md) explains how). So a layer needs **both** of its borders
marked, over the same ground, and every marker counts: a gap makes the surface a guess, and one marker on the wrong
spot bends it.

You need an account with annotation rights on the volume ([Accounts and tokens](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/accounts-and-tokens.md)). The
examples below are {term}`RC1`'s inner plexiform layer (IPL) and its two border types; your volume may have other layers and
other types.

## Before you start

1. **Find your volume's boundary types.** Their names, IDs and notes are in the volume's own type list, not on this
   site ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).
   A boundary type has no parent type. Example: RC1 has **INL-IPL Boundary** (ID 224) and **IPL-GCL Boundary**
   (ID 235) for the two borders of the IPL.
2. **Find the key for each type.** Press **F1** in the viewer: the help list shows the keys your volume's settings
   file binds. Viking's default settings place INL-IPL Boundary with **Ctrl+I** and IPL-GCL Boundary with
   **Ctrl+Shift+I**. On RC1 the second key does nothing ({ref`RC1's keys <rc1-keys>`); use the **Structure
   Types** tab for it (step 3 below shows how).
3. **Agree on the area.** Mark the borders over all the ground where cells will be measured, not only around your own
   cell: a depth is only as good as the markers near it. Ask whoever leads the annotation of the volume which part is
   already done.

## Place the markers

1. **Find where the border crosses the section.** Zoom out until you can tell the two layers apart: in the retina, a
   layer of cell bodies on one side, fine-textured neuropil (a tangle of thin processes) on the other. Where the
   sections run nearly parallel to the layers, as in RC1, a border crosses each section as a line or a ring, and that
   line moves across the section as you step through the stack. Where the sections cut across the layers, the border
   is a line on every section.
2. **Put the mouse on the border** (on the line where the last cell bodies end and the neuropil begins) and press the
   type's key. A circle follows the mouse.
3. **Make the circle small and click.** Viking saves the marker at once; there is no "Select Parent Structure" step,
   because a boundary type has no parent type. The analyses read only the circle's centre, so its size does not
   matter.

   No key for the type? Click it once in the **Structure Types** tab, click two points on the border and
   double-click; then put the mouse on the new line and press **1** to make it a circle
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md#change-the-shape)).
4. **Go on along the border on this section**, one marker about every 10 µm (the scale bar at the bottom right
   helps). Place more where the border bends.
5. **Step through the stack** with **=** and **-** and repeat on sections every few sections, so that the markers,
   seen from above, cover the whole area without holes. In RC1 the border's line moves across the section from one
   section to the next, so markers on a new section fill in new ground.
6. **Mark the other border the same way**, over the same area. A depth needs a surface on both sides.

Each key press makes a new marker structure. That is fine: the analyses read every location of the type together, so
it doesn't matter whether markers are separate structures or several circles of one structure.

## How dense is dense enough

The depth surfaces follow the markers closely only near them. This site's depth script bends each surface toward the
markers within about 10 µm (`SMOOTH_UM` in
[`ipl_depth.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/ipl_depth.py)); further away
it falls back to a smooth trend, and the stratification profile counts cable more than 20 µm from every marker as
extrapolated ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)). So:

| Aim for | Why |
| --- | --- |
| No point of the area more than about 20 µm, seen from above, from a marker of **each** border | Beyond that the surface is a guess, and depths there are reported separately or left out. |
| Markers about 10 µm apart where the border bends or the layer changes thickness | The surface follows a bend only where markers show it. |
| Every marker exactly on the border, on the section where the border is | The fit compares each marker with the others; a marker on the wrong section or off the border pulls the surface or is dropped. |
| Both borders over the same ground | A depth needs both surfaces at the same X and Y. |

RC1's markers meet these aims over the whole volume:

```{image} ../_static/figures/boundary-markers/marker-coverage.png
:alt: Two maps of RC1 seen from above, volume X and Y in micrometres, one per border, each over a round area. Left, INL-IPL Boundary; right, IPL-GCL Boundary. Dots coloured by section (colour bar) are spread over the round area, evenly on the left and denser, partly in rows, on the right. Grey shading marks ground far from every marker; black crosses mark markers the depth fit leaves out. Numbers in the text version below.
:target: ../_static/figures/boundary-markers/marker-coverage.png
```

Text version: Two maps of RC1 seen from above, volume X and Y in micrometres, one per border, each showing a round area about 250 micrometres across. Left, INL-IPL Boundary: dots, coloured by section, purple to blue-green (sections about 20 to 185), are spread evenly over the whole round area, a few to about 15 micrometres apart. Right, IPL-GCL Boundary: dots, green to yellow (sections about 240 to 370), cover the same round area, denser and partly in rows. In both, grey shading marks ground more than 20 micrometres from every marker: only the corners outside the round area. Black crosses mark markers the depth fit leaves out: two on the left lie outside the area, one on the right lies among the others but on a far-off section.

RC1's two IPL borders seen from above. Each dot is a marker, coloured by its section; grey is ground more than 20 µm
from every marker of that border. The INL-IPL markers sit on low sections and the IPL-GCL markers on high ones,
because RC1's sections run nearly parallel to the layers: the stack passes through the INL, then the IPL, then the
GCL. Black crosses are markers the depth fit leaves out: two placed outside the tissue, and one IPL-GCL marker on
section 18, far from the sections where that border lies.

## Check your markers

1. Hide the other types so only the markers show ([Hide and show structure types](hide-and-show-structure-types.md)),
   zoom out, and step through the sections: the markers should follow the border on every section you marked.
2. For RC1, run the depth script ([Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)). It
   prints, for each border, the markers it used and the markers it **left out**, with their structure and location
   IDs, and the **leave-one-out error**: how far, along Z, each marker lies from the surface the others make. On RC1
   that error is under 1 µm, a few per cent of the IPL's thickness.
3. Open each left-out marker in Viking: **F12** (**Annotation → Go to Location ID**), its location ID
   ([Find a cell](find-a-cell.md)). Move it onto the border, or delete it (right double-click, **Delete**) if it is on
   the wrong section or outside the tissue.

The script names RC1's two types; for another volume or layer, whoever runs the analysis changes the type names in
it ([Boundary markers](../explanation/boundary-markers.md), "Known only by the structure type ID").

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Ctrl+Shift+I** does nothing on RC1 | RC1 still serves an older settings file, where that key was Ctrl+Z, which is Undo ([RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)). | Use the **Structure Types** tab, then **1** to make the line a circle. |
| A line labelled "Select Parent Structure" follows the mouse | The type you picked has a parent type, so it is not a boundary type. | **Esc**, then check the type in **F7**. |
| The new marker is a line, not a circle | The **Structure Types** tab always starts a line. | Put the mouse on it and press **1**. |
| The markers don't show | The type is hidden. | Click its eye in the **Structure Types** tab ([Hide and show structure types](hide-and-show-structure-types.md)). |
| A marker is in the script's left-out list | It lies far from the surface the others make: off the border, on the wrong section, or outside the tissue. | Open it with **F12** and move or delete it. |
| Depths near your cell are flagged as far from the markers | No marker of one border within about 20 µm. | Add markers of that border around the cell, on the sections where it lies. |
