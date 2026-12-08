---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, ContextMenu_OnOffEdge)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Untraceable Tag, Shift+U)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (AdjacentLocationCircleView.IsVisible: no arrow circle for a marked end)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, Backspace)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Terminal, OffEdge columns)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (section numbers; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations with OffEdge true; Locations with Tags, filtered for Untraceable; LocationLinks and Structures Label, Notes of cells 17527, 13858, 5294, 142, 3756; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Choose Off Edge or Untraceable at the end of a process

How to decide, where a process stops before its tip, whether it left the volume (**Off Edge**) or was lost inside it
(**Untraceable**), and how to record it.

The keys and menus for every end mark are in [Mark the ends of a cell](mark-the-ends-of-a-cell.md); this page is the
decision between these two. Use **Terminal** only where you see the tip.

Why it matters: the two marks say different things about the cell. **Off Edge** says the cell goes on outside the
imaged tissue: nobody can trace further, and the cell's field and counts are cut by the volume
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)). Analyses
count `OffEdge` locations to flag cells whose field is truncated
([Measure morphometrics across a class](measure-morphometrics-across-a-class.md)). **Untraceable** says the process
goes on inside the volume and the data were not good enough here. Someone may pick it up later, from another
direction or after the section is repaired, so it is unfinished work, not a cut cell.

## Decide

Go to the last location you could place, and step two or three sections each way (**+**, **-**) around it.

| What you see where the process should go on | Mark |
| --- | --- |
| The tissue ends: the process runs to the edge of the imaged area, and past it the view is empty on this section and on the sections around it | **Off Edge**: right double-click the location, **Off Edge** |
| The process reaches the first or last section of the volume, still going | **Off Edge**, if your volume's convention marks end sections (RC1 mostly doesn't: [find cut cells by their end sections](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)) |
| The tissue goes on, but a fold, tear, stain or a black patch of missing tiles covers the process | **Untraceable**: mouse on the location, **Shift+U** |
| The tissue is fine, but you cannot tell which of several profiles is the process | **Untraceable** |
| The process becomes too thin or faint to follow | **Untraceable** |
| The process ends in a tip you can see | **Terminal** ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)) |

Check before you mark Off Edge:

1. **Is it really the edge?** A black area with straight sides inside the tissue is missing tiles on one section,
   not the edge. Step one section further: if the tissue and the process are back, trace across the gap
   ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md),
   "Carry a cell across a damaged section").
2. **Does it go back in?** Near the edge a process can run out of the image on one section and back in on the next.
   Follow it on the neighbouring sections first; mark Off Edge only where it does not come back.
3. **Is it the last section?** Viking steps over missing section numbers, so the last section you can reach with
   **+** is the end of the volume only if no higher number exists. The **Sections** tab lists them.

Check before you mark Untraceable:

1. **Skip the bad section.** One damaged section is not a reason to stop: carry the cell to the next good section with
   **Enter** ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).
   Mark Untraceable only when no section beyond lets you pick the process up with confidence.
2. **Try the other end.** If the process can be reached from elsewhere in the cell, or from a partner cell, it may be
   traceable from that side.

## Record why

Neither mark says why. Add a note to the cell, naming the location and the reason, for example "location 1457679: runs
off the west edge on section 112" or "fold over the process on the next two
sections; lost below this location"
([Label, tag and add notes](label-tag-and-note-a-structure.md)). A reviewer can then check the end without stepping
through the sections again ([Review a finished cell](review-a-finished-cell.md)).

If the damage looks like a bad section or a registration error, report it with the position
([Report a bad section or registration](report-a-bad-section.md)). After an operator repairs it, search the cell for
**Untraceable** ends to pick up.

## Examples in RC1

Checked 2026-12-06. Open each with **Go to Location ID** (**F12**) and the location number.

| Location | Cell | Section | Mark | What the record says |
| --- | --- | --- | --- | --- |
| 1457679 | 17527 (`GAC Aii`) | 112 | Off Edge | The cell's notes: "no soma - off west edge". The process leaves the side of the volume. |
| 1567059 | 13858 (`GC OFF`) | 181 | Off Edge | One of three Off Edge ends of this ganglion cell. |
| 142257 | 142 (`CBb3n`) | 185 | Untraceable | Traced down from section 186; the volume has no section 183. No note gives the reason. |
| 1284505 | 3756 (`CBb3`) | 223 | Untraceable | Traced down from section 224. No note gives the reason. |

The last two show why the note matters: a reviewer has to look again at each one to learn what stopped the tracing.
One of the Off Edge ends in the volume's OData service:

% check: odata Locations(1457679)
```json
{"ID": 1457679, "ParentID": 17527, "Z": 112, "OffEdge": true}
```

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| After you mark an end, the next section shows no arrow circle for it | A marked end has nothing to continue, so Viking hides its arrow. | Nothing, if the mark is right. To go on tracing, remove the mark (do the same again) first. |
| An **Untraceable** end is still listed under **Unmarked process terminals** | That list counts only **Terminal** and **Off Edge**. | Nothing is wrong ([Mark the ends of a cell](mark-the-ends-of-a-cell.md), "See which ends are finished"). |
| A process you marked Off Edge turns up again on a later section | It went out of the image and came back. | Remove the mark, trace it on, and mark the end where it finally leaves. |

<!-- media wanted: two stills side by side at the same zoom, RC1 location 1457679 (cell 17527 at the west edge of the
volume, section 112) and location 142257 (cell 142 on section 185) with the section below; captions name the edge
and the place the process was lost. Opened by location_id with viking_clips. -->
