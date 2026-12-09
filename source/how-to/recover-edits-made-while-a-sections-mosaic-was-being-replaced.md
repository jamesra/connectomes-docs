---
page-kind: how-to
sources:
  - "Viking:Clients/VikingAU/MosaicRemap.cs (remap-to-tiles exports the section's locations with their LastModified; remap-from-tiles moves only exported locations, skips one whose LastModified changed, does not move a location created after the export but lists it under 'Locations added since export', 03b3dee1b)"
  - "Viking:Servers/GrpcAnnotationService/Services/LocationService.cs (Username set to the user who saves a location; LastModified set on every save)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (freeze edits; edited locations are skipped and need a person; moving twice moves twice)"
  - "Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs and Clients/Common/ConditionalGet.cs (mosaic transforms revalidated when a volume is opened)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID; Enter continues only from it)"
  - "connectomes-docs:source/how-to/replace-a-section-mosaic.md (the operators' steps, linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/$metadata (Location: Z, Created, LastModified, Username, Parent)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Recover edits made while a section's mosaic was being replaced

How to find the {term}`location`s on a rebuilt {term}`section` that were saved against the old {term}`mosaic`, tell
whether each sits on the right tissue, and who fixes which.

When the operators replace a section's mosaic, they export the section's annotations, install the new mosaic and
then move every exported location with its {term}`tile`
([Replace a section's mosaic](replace-a-section-mosaic.md)). The move only knows what it exported. An edit made on
the section in the meantime, or made afterwards in a Viking that still showed the old tiles, is not moved, and it ends
up on the wrong tissue. What you see after a normal move, and how to check your cells then, is in
[Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md);
this page is about the edits the move missed.

Why it matters: an outline saved against the old mosaic sits beside its process by the distance the tiles moved,
often on a neighbouring cell. Its cell gains a jump on that section, and any synapse placed there is on the wrong
membrane, so skeletons, contact counts and partner links all carry the error.

## Which edits are at risk

What decides is which tiles your Viking showed when you saved, not the clock alone. Viking reads a section's mosaic
when it opens the volume, so a Viking left open across the install keeps drawing the old tiles.

| When the edit was saved | What the move did with it | Where it sits now |
|---|---|---|
| Before the operators' export | Moved it with its tile | Right |
| After the export, before the move, on a location that already existed | Skipped it: listed under **Skipped** in the operators' report | Where you left it. Right only if your Viking already showed the new tiles; otherwise offset |
| After the export, before the move, a new location | Did not move it: listed under **Locations added since export** in the operators' report | Same as the row above |
| After the move, in a Viking opened after the install | Nothing to do | Right |
| After the move, in a Viking open since before the install | Nothing: it came after the move | Offset: saved against the old tiles |

The operators announce a window for the section ([Tell users about a change](tell-users-about-a-change.md)). Edits in
the window or from a Viking that stayed open through it are the ones to check.

## 1. See the section as the server holds it

1. Close Viking and open the volume again. If the tissue on the section still looks like the old one, clear the image
   cache ([Clear Viking's image cache](clear-vikings-image-cache.md)).
2. Go to the section. An edit saved against the old mosaic shows as one of these:
   - an outline beside its process, while the same process on the sections above and below (**=**, **-**) is
     outlined correctly;
   - several outlines from one sitting all offset in the same direction by the same amount;
   - a synapse or gap junction half lying across cytoplasm or on another cell's membrane.

## 2. List the locations the move did not save

This read-only script lists every location on the section that someone other than the operator saved since the
window opened, by cell. It reads the volume's public {term}`OData` service, needs no account, and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `section`, `since` to the start of the operators' window (UTC), and
   `mover` to the name shown as {term}`Last Editor` on the moved locations: the operator who ran the move. For
   another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   section = 250
   since = "2026-11-01T00:00:00Z"
   mover = "the operator's user name"

   url = (f"{odata}/Locations?$filter=Z eq {section} and LastModified ge {since}"
          "&$select=ID,Created,LastModified,Username&$expand=Parent($select=ID,ParentID)")
   rows = []
   while url:
       page = requests.get(url, timeout=300).json()
       rows += page["value"]
       url = page.get("@odata.nextLink")

   moved = sorted(l["LastModified"] for l in rows if l["Username"].strip().lower() == mover.lower())
   if not moved:
       print(f"no location on section {section} saved by '{mover}' since {since}: check the name and time")
   else:
       start, end = moved[0], moved[-1]
       print(f"section {section}: {len(moved)} locations saved by the move, {start[:16]} to {end[:16]} UTC")

       def when(l):
           if l["LastModified"] > end:
               return "after the move"
           if l["Created"] >= since:
               return "made in the window"
           return "edited in the window"

       others = [l for l in rows if l["Username"].strip().lower() != mover.lower()]
       print(f"saved by others since {since}: {len(others)}\n")
       print("cell      location   saved             when                  last editor")
       for l in sorted(others, key=lambda l: (l["Parent"]["ParentID"] or l["Parent"]["ID"], l["LastModified"])):
           cell = l["Parent"]["ParentID"] or l["Parent"]["ID"]
           print(f"{cell:<9} {l['ID']:<10} {l['LastModified'][:16]}  {when(l):<21} {l['Username'].strip()}")
   ```

Type a number from the **location** column into **Annotation → Go to Location ID** (**F12**) and look at it as in
step 1.

- **made in the window** and **edited in the window**: saved before the move ended, so the move did not touch them.
  Right only if the Viking that saved them already showed the new tiles.
- **after the move**: right if that Viking was opened after the install, offset if it was open since before. The
  last editor knows which; you can see it on the screen.
- **last editor** is the person who saved the location last. If it is you, it's yours to check.

A volume-wide position refresh rewrites **Modified (UTC)** on every location it touches and keeps the last editor
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), "When a position refresh hides
your last edit"). After one, everything not saved by the move lands in **after the move**; rely on step 1 and on
**made in the window** (the creation time never changes). Run the script soon after the move.

## 3. Fix them, or hand them on

| What you find | Who | What to do |
|---|---|---|
| One or a few of your outlines beside the process | You | Move or redraw each onto the process ([Draw outlines](draw-outlines-pen-and-segmentation.md)); check its links to the sections above and below. |
| A synapse or gap junction half on the wrong membrane | You | Redraw it on the right membrane; if it is on the wrong cell now, [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md). |
| Many locations from one sitting, all offset the same way | The operators | Send them the list from the script and the time of the sitting. Don't move them by hand first: they decide how to move them, and if they move them together, any you moved by hand would move twice. |
| Someone else's location, offset | Its last editor | Tell them, or leave the request in the cell's notes ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)). |
| A location on the operators' **Skipped** list that sits right | Nobody | Nothing: it was saved against the new tiles. |
| Locations the move deleted or clipped | You | See [Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md), step 4. |

After a jump to a location (**F12**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do. If
you redraw a missing location, start with a drag from the arrow circle of its neighbour on the next section, then go
on with **Enter** ([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), step 5).

Report to the operators who announced the change, in the same channel, with the location numbers
([Report a bad section or registration](report-a-bad-section.md), "Record the spot").

## Next time

- Stop editing the section when the window opens, as announced.
- When the operators say the move is done, close Viking and open the volume again before you touch the section.
- Keep tracing on other sections in the meantime; they don't change.

## Troubleshooting

| Message or symptom | Cause | What to do |
|---|---|---|
| `no location on section ... saved by '...' since ...: check the name and time` | `mover` differs from the name on the moved locations, `since` is after the move, or the move has not run | Copy the name from **Last Editor** on a moved location (its **Locations** tab); set `since` to the window's start. |
| Every location on the section is listed as **after the move** | A position refresh ran after the move | Use step 1 and the **made in the window** rows. |
| Your outlines on the section are all offset after you reopened Viking | The move has not run yet, or ran against the wrong mosaic | Tell the operators; don't move them by hand. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error (wrong volume name or date format) | Open the `odata` URL with `/Locations?$top=1` in a browser; write `since` as `2026-11-01T00:00:00Z`. |
