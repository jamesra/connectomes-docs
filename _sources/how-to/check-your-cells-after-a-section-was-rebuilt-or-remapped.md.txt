---
page-kind: how-to
sources:
  - "Viking:Clients/VikingAU/MosaicRemap.cs (remap-from-tiles skips a location changed since the export; skipped, clipped and dropped lists)"
  - "Viking:Clients/VikingAU/DroppedLocations.cs (a dropped location's neighbours are linked to each other, then it is deleted)"
  - "Viking:Servers/GrpcAnnotationService/Services/LocationService.cs (ApplyUpdate: a changed mosaic shape sets Username to the user who saved it; LastModified set on every save)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (move once; freeze edits; overlaps reported, not clipped; hand the skipped and overlap lists to the annotators)"
  - "Viking-Net4.8:.cursor/rules/annotation-volume-geometry.mdc (Viking draws every location from its mosaic shape through the current transform; stored volume positions are a cache refreshed by Update Volume Positions)"
  - "Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs and Clients/Common/ConditionalGet.cs (mosaic transforms revalidated at every volume open)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID; Enter continues only from it)"
  - "connectomes-docs:source/how-to/replace-a-section-mosaic.md (the operator's steps, linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations by Z and LastModified with Parent expanded; script run 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Check your cells after a section was rebuilt or remapped

What you see in Viking when the operators replace one {term}`section`'s {term}`mosaic` and move its annotations to
it, how to check the cells you traced through that section, and whom to tell when something is off.

The operators' side (export, dry run, install, move, re-register) is in
[Replace a section's mosaic](replace-a-section-mosaic.md); why it is done that way is in
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md).

Why it matters: a remap moves every outline on the section exactly with the {term}`tile` it was drawn on, but a few
cases need a person: shapes that sat on tiles the new mosaic dropped, outlines of two cells that now overlap, and
locations someone edited while the move ran. Left alone, each is a cell drawn on the wrong tissue on one section, or
a branch that ends where it shouldn't, and every skeleton, contact and synapse count built from the cell inherits it.

## What changes on the section

| | Before | After |
|---|---|---|
| The tiles | Placed by the old mosaic | Placed by the new one: a seam closed, a fold cut out, a torn piece moved back |
| Your outlines on that section | On the tissue, as you drew them | Moved with their tiles, so still on the same tissue |
| **Last Editor** of each moved location | You (or whoever changed it last) | The operator who ran the move. **Modified (UTC)** is the time of the move |
| A location wholly on a dropped tile | Present | Deleted; its neighbours on the cell are linked to each other in its place |
| A location partly on a dropped tile | Whole | Cut to the part on the kept tiles |
| Other sections | Unchanged | Unchanged |

Your notes, tags, labels and links are not touched, except the links around a deleted location.

## 1. Before the move: stop editing that section

The operators announce the section and a time window ([Tell users about a change](tell-users-about-a-change.md)).
Until they say it is done, don't place, move or delete anything on that section. The move skips a location edited
during the window and leaves it where it was, on the old tissue position. A location you create in the window is not
moved and not in any list of the report.

You can keep tracing on other sections.

## 2. After the move: close Viking and open the volume again

Viking checks each mosaic against the server when you open a volume, not while it stays open. A Viking that was
open during the install keeps placing that section's tiles the old way, while the moved outlines arrive in the new
place: everything on the section looks offset by the same amount. Edits you save in that state are saved against
the wrong tissue.

1. Close Viking and open the volume again.
2. Go to the section. If the tissue looks the same as before, or part of it looks different with a straight edge
   between, your tile images are old: [Clear Viking's image cache](clear-vikings-image-cache.md).

## 3. Check your cells on that section

1. Go to each cell you traced through the section (**F11**, [Find a cell](find-a-cell.md)), then to its location on
   the section.
2. Step to the sections above and below (**=**, **-**) and back. The outline should sit on the same process in all
   three, as it did before.
3. Open the cell's **Properties** (right double-click a location, **Properties**), **Locations** tab, and sort by
   **Modified (UTC)**. The rows for that section show the time of the move and the operator's name: that is the
   move, not someone tracing your cell.
4. If a location you remember is gone, look for a link that now jumps straight from the section above to the
   section below: its location sat on tissue the new mosaic dropped. Redraw it if the tissue is there now.

To list every cell with a location on the section that changed since a time, run this read-only script against the
volume's public {term}`OData` service. It needs no account and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `section` to the section number and `since` to the start of the
   operators' window (UTC). For another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter

   odata = "https://websvc.codepharm.net/RC1/OData"
   section = 250
   since = "2026-11-01T00:00:00Z"

   url = (f"{odata}/Locations?$filter=Z eq {section} and LastModified ge {since}"
          "&$select=ID,LastModified,Username&$expand=Parent($select=ID,ParentID)")
   rows = []
   while url:
       page = requests.get(url, timeout=300).json()
       rows += page["value"]
       url = page.get("@odata.nextLink")

   # A move shows as many locations changed within minutes under one name
   bursts = Counter((l["LastModified"][:13], l["Username"]) for l in rows)
   print(f"section {section}: {len(rows)} locations changed since {since}")
   for (hour, who), n in sorted(bursts.items()):
       print(f"  {hour}:00 UTC  {n:>6}  {who}")

   # A synapse or other child structure counts toward the cell it belongs to
   cells = {}
   for l in rows:
       cell = l["Parent"]["ParentID"] or l["Parent"]["ID"]
       cells.setdefault(cell, []).append(l["ID"])
   print("\ncell      changed  go to")
   for cell, ids in sorted(cells.items(), key=lambda kv: -len(kv[1])):
       print(f"{cell:<9} {len(ids):>7}  location {ids[0]}")
   ```

Type a number from the last column into **Annotation → Go to Location ID** (**F12**). The `since` time matters: a
position refresh of the whole volume also rewrites **Modified (UTC)** on every location it touches
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), "When a position refresh hides
your last edit"), so a `since` before a refresh lists far more than the move.

## 4. Fix what the move left for a person

The operators pass on four lists from the move's report: skipped locations, locations clipped to the kept tiles,
deleted locations, and new overlaps between different cells. For each entry on a cell of yours:

| List | What to do |
|---|---|
| Skipped | The location stayed on the old position. Move or redraw it onto the process. |
| Clipped | The kept part was moved, the rest removed. Redraw the outline if the tissue continues past the cut. |
| Deleted | Its neighbours are linked across the gap. Redraw it on the new tissue if the process is there, and link it. |
| Overlap | Two cells' outlines now overlap. Redraw the outline that crosses the membrane ([Draw outlines](draw-outlines-pen-and-segmentation.md)); if a cell runs into its neighbour, see [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md). |

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do. Start with a drag from the location's arrow circle, then continue with **Enter**
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), step 5).

## 5. Expect two later steps

- **The section lines up with its neighbours again** once the operators re-register it. Until then the tissue and
  your outlines may sit together, shifted against the sections above and below. That is the old registration, not a
  bad move; trace across it as across any misaligned section
  ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)),
  or wait. After the re-registration, close Viking and open the volume again
  ([Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md)).
- **Exports and 3D views catch up** when the operators refresh the volume positions
  ([Update volume positions](update-volume-positions.md)). Viking draws your outlines from the mosaic, so the viewer
  is right before that; exports and other tools that read the stored volume positions are not until the refresh.

## Whom to tell

Tell the operators who announced the change, in the same channel, with a position (**Ctrl+C**) or a location number
for each problem ([Report a bad section or registration](report-a-bad-section.md), "Record the spot"):

- outlines on the section all offset by the same amount after you reopened the volume and cleared the image cache;
- one part of the section offset and the rest right (a torn piece moved by a different amount);
- many locations you never edited missing on the section.

Fix single skipped, clipped or overlapping outlines yourself, as above. Don't move the whole section's annotations by
hand: the operators undo and redo a move as one step, and a hand move on top would be moved twice.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| Every outline on the section is offset by the same amount | Your Viking was open during the install, or the move has not run yet | Close Viking and open the volume again; if it stays, ask the operators whether the move is done. |
| Outlines are right, but the tiles under them look like the old section | Old tile images in your cache | [Clear Viking's image cache](clear-vikings-image-cache.md). |
| Tissue and outlines together are shifted against the sections above and below | The section is not yet re-registered | Expected until the operators finish; reopen the volume after they do. |
| **Last Editor** on your locations on that section is someone you don't know | The move saved them under the operator's name | Nothing to do; sort **Modified (UTC)** to tell the move from tracing. |
| An edit you made on that section during the window is where you left it, but the tissue moved | The move skips locations edited during the window | Move it onto the process, or tell the operators. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error (wrong volume name or date format) | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error; write `since` as `2026-11-01T00:00:00Z`. |
