---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, key table F3 and Enter)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, CanContinueLastTrace)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (CreateCommandForlineOrOpenCurve, LinkedLineStart, QueueLinkedLine)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateLocationCommand.cs (TranslateOpenCurveCommand, TranslateCurveLocationCommand: Shift+wheel line width, Ctrl copies another curve)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/RotateTranslateScaleCommand.cs (right drag rotates, middle click resets size)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateScaleCommandBase.cs (TranslateScaleHelp: left drag moves, release places, wheel resizes)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/AnnotationViewFactory.cs (CreateAdjacent: an open curve on the next section is drawn as an arrow circle)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (AdjacentLocationCircleView: click inside starts a linked location)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLineView.cs (LocationLineViewBase: control point drag, Ctrl+click add or remove, Shift+drag moves, drag off a point links)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationOpenCurveView.cs (GetPenActionsForShapeAnnotation, Change1DContourAction)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs (LabelFor: Replace line)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs (same-section message)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (R, S, B, G, Ctrl+R, Ctrl+S, Ctrl+B; open-curve shapes)
  - "Papers:32332119.pdf (Sigulinsky et al. 2020: synapse size from the summed open-curve length on each section)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (section numbers; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures 6060, 31066, 133045 with Locations, LocationLinks and StructureLinks; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Trace a synapse that spans several sections

How to carry a synapse half from section to section as a line, turn and reshape the line to fit the density on each
section, and check that both halves cover every section.

A synapse is cut by several sections, so it shows on each of them as a density along the membrane. Each half (the
ribbon or release site on one cell, the postsynaptic density on the other) is one {term}`structure` with one line
{term}`location` per section, joined by {term}`location link`s. Placing the first line, choosing the parent and
linking the two halves are in [Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a
synapse"; starting the partner cell is in
[Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md). This page
covers the sections after the first.

Why it matters: a child structure is annotated on every section where it appears
([Annotation conventions](../explanation/annotation-conventions.md)). The server measures a synapse's area as the
length of its line on each section times the section thickness, summed over the sections
([Measure synapse size and position](measure-synapse-size-and-position.md)), and 3D views draw it the same way
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)). A section without a line is missing from the
area, and a line longer than the density adds contact that is not there.

## The example: ribbon 6060 of cell 180

RC1 cell 180 (`CBb6`) makes ribbon synapse 6060 onto two cells at once (a dyad), checked 2026-12-06:

| Half | Cell | Sections |
| --- | --- | --- |
| Ribbon Synapse 6060 | 180 | 248 to 252 |
| Postsynapse 31066 | 31024 (`GC ON`) | 248 to 250 |
| Postsynapse 133045 | 90753 | 249 to 251 |

The ribbon has one line on each section, each linked to the one on the next section. Each postsynaptic density covers
only the sections where it lies opposite the ribbon. To see it, **Go to Location ID** (**F12**) and enter `466091`, the
ribbon's line on section 250, where all three halves are present. Its record in the volume's OData service:

% check: odata Locations(466091)
```json
{"ID": 466091, "ParentID": 6060, "Z": 250}
```

## Continue a half onto the next section

Start with the half on the first section where the density shows; the line you placed last is that half's line.

1. Press **=** (or **-**) to the next section. The line on the section you left now shows as a circle with an
   arrow, in the half's colour.
2. Put the mouse on the middle of the density on this section and press **Enter** (or **F3**). A copy of the line
   you placed last appears, centred on the pointer, with the same shape, length and width.
3. Fit the copy to the density before you place it:

   | To | Do this |
   | --- | --- |
   | Move it | Drag with the left button. |
   | Turn it | Drag with the right button. It turns about its middle. |
   | Make it longer or shorter | Roll the mouse wheel. The whole shape grows or shrinks about its middle. |
   | Make the line thicker or thinner | **Shift** + mouse wheel. |
   | Go back to the starting length | Middle click. |
   | Take the shape of another line on this section | Hold **Ctrl** with the pointer on that line, for example the partner's half you already placed here. |

4. Release the left button (or click, if you did not drag) to place it. Viking saves the line and links it to the
   line on the section you left.
5. Repeat on each section until the density is gone. Look one section past the last one: if there is no density
   there, the half is complete.

The keys **F1** shows while the copy is active list the same actions.

To continue from a line that is not the one you placed last, drag from its arrow circle instead: put the mouse inside
the arrow circle, press the left button, drag to the density, and release. Viking starts the same copy from that line
and links the new line to it.

**Enter** continues the location you placed last, which may be a cell's circle or another half. Its number pulses;
check it before you press. To go back to it, press **Backspace**.

## Reshape a line after you place it

Turn Pen Mode off (`*` on the keypad, or **Shift+8**). The control points are the dots along the line.

| To | Do this |
| --- | --- |
| Move one point | Drag the point. |
| Add a point | **Ctrl** + click on the line between two points. |
| Remove a point | **Ctrl** + click on the point. A line keeps at least two. |
| Move the whole line | **Shift** + drag one of its points. |
| Draw it again | In Pen Mode, draw the new line along the membrane so that the stroke crosses or touches the old line, without closing a loop. Release, then click **Replace line**. The stroke replaces the whole line. |
| Undo | **Ctrl+Z** undoes a pen **Replace line** and each mouse edit of the line's points, width or position ([Reshape a synapse line](reshape-a-synapse-line-points-and-width.md)). |

A drag that starts on the line but off a point does not move it: it starts a link
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse").

(put-the-partner-half-on-the-same-sections)=
## Put the partner half on the same sections

1. Do the presynaptic half on all its sections first, then the postsynaptic half, so that **Enter** always continues
   the half you are working on.
2. On the first section where the partner's density shows, place its first line and click the partner cell as
   parent ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse").
3. Continue it section by section as above. To match the shape of the half you already placed, hold **Ctrl** with
   the pointer on that half's line while the copy is active, then move the copy across the membrane.
4. Link the two halves once, on any section. The structure link joins the halves on every section; the lines need
   no links of their own across the cleft.

A half may cover fewer sections than its partner, as postsynaptic densities 31066 and 133045 do. Give each half a
line only where its own density is.

## Check the sections of a synapse

The script prints the sections of one synapse or gap junction half and of every half linked to it, and the sections
in between that exist in the volume but have no line. It reads the volume's public OData service, needs no account,
and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `synapse` to the half's structure number; for another volume, change
   `RC1` in both addresses (use the address under **Selected URL:** when you open the volume).

   % check: run
   ```python
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   synapse = 6060

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()

   present = {int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)}

   def report(structure):
       s = get(f"Structures({structure})?$select=ParentID,TypeID")
       zs = sorted({int(l["Z"]) for l in get(f"Structures({structure})/Locations?$select=Z")["value"]})
       gaps = [z for z in range(zs[0], zs[-1]) if z in present and z not in zs]
       print(f"{structure} on cell {s['ParentID']}: sections {zs}" + (f", none on {gaps}" if gaps else ""))
       return zs

   mine = report(synapse)
   links = get(f"StructureLinks?$filter=SourceID eq {synapse} or TargetID eq {synapse}")["value"]
   for link in links:
       other = link["TargetID"] if link["SourceID"] == synapse else link["SourceID"]
       theirs = report(other)
       shared = [z for z in mine if z in theirs]
       print(f"  {'two-way' if link['Bidirectional'] else 'one-way'} link {link['SourceID']} -> {link['TargetID']}; both halves on {shared}")
   if not links:
       print("no structure link: the partner half is missing")
   ```

For ribbon 6060 it prints:

```text
6060 on cell 180: sections [248, 249, 250, 251, 252]
31066 on cell 31024: sections [248, 249, 250]
  one-way link 6060 -> 31066; both halves on [248, 249, 250]
133045 on cell 90753: sections [249, 250, 251]
  one-way link 6060 -> 133045; both halves on [249, 250, 251]
```

A `none on [...]` list names sections to look at: the density may be there with no line, or a damaged section may
hide it ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).
Missing section numbers are never listed. A chemical synapse's link should be `one-way` from the presynaptic half;
see [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) if it is not.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Enter** places a circle, not a line | The location you placed last is a cell's circle. | Press **Esc**, then drag from the half's arrow circle instead. |
| **Enter** does nothing | The location you placed last is on this section, or you have placed none in this session. | Press **=** or **-** first, or drag from the half's arrow circle. |
| `The new linked location must be on a different section.  Location links cannot be linked on the same section.` | The copy was started on the section of the line it continues. | Go to the next section first. |
| A drag on the placed line draws a link line instead of moving it | The drag started off a control point. | Press **Esc**. Drag a point, or **Shift** + drag a point to move the whole line. |
| **Ctrl** + click on a point removes nothing | The line has only two points. | Add a point first, or draw the line again with the pen. |
| The new line is linked to the wrong half | **Enter** continued a different location from the one you meant. | Right double-click the wrong line, **Delete**, then drag from the right half's arrow circle. |

<!-- media wanted: RC1 ribbon 6060 of cell 180 from section 248 to 252 (location 466091 on 250), the arrow circle on
the next section, Enter, a right drag turning the copy and a wheel roll shortening it before placing; needs runner ops
key, right-drag and wheel inside a placement command, recorded without saving (not in viking_clips yet). -->
