---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (ShowFaultExceptionMsgBox, SaveLocationsWithMessageBoxOnError)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StoreBaseWithIndexKey.cs (Save returns false on a failed save; "The server rejected the update:", "An error occurred during the update:"; RestoreChangedObjects)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StoreBaseWithKey.cs (Save, RestoreChangedObjects, LastSaveFault)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/LocationStore.cs, StructureStore.cs (both use StoreBaseWithIndexKey; Create)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StoreBase.cs (ShowStandardExceptionMessage writes to the log only)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/LocationLinkStore.cs (CreateLink, DeleteLink log lines)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleTagCommand.cs, ToggleLocationIsTerminalCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete, Terminal, Off Edge)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Save, Delete)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewStructureCommand.cs, CreateNewLinkedLocationCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs and UI/ExceptionReport.cs (Recoverable Error)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Parent not changed)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Link deleted, not re-created; Link not changed)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (Could not save outline / annotation / circle)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/GpuExceptionHandling.cs (Viking error window, "Unhandled UI exception:")
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/UnsavedChanges.cs and UI/AnnotationOverlay.cs OnViewerFormClosing (6d3f00401, every annotation save shows Change not saved; close retries once, then asks "Unsaved changes")
  - "connectomes-docs:source/reference/vikings-local-files.md (session logs in %LOCALAPPDATA%\\Viking\\Logs)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations, Structures, LocationLinks, StructureLinks filtered by trim(Username) and LastModified or Created; Locations(<id>) answers 404 when the location does not exist; 2026-12-07)"
---

# Find which of your edits did not save

How to tell which of your Viking edits never reached the annotation server, from Viking's messages, its session log
and the volume's read-only {term}`OData` service, and what to do about them.

Viking shows an edit on screen before the {term}`annotation server` has stored it. If the save fails, what you see
and what is stored differ, and only the server's copy goes into exports, analyses and other annotators' screens. Why
it matters: a link, an end mark or a synapse half that never saved is missing from the cell's skeleton and network,
and nobody can see that from the viewer you traced in.

## 1. Messages that say a save failed

These come up when Viking knows the server did not take a change. Each names what was not saved.

| Message | What did not save | What to do |
| --- | --- | --- |
| Yellow **Change not saved** banner above the view: `Change not saved: the server did not confirm it. Viking sends unsaved changes again with each save.` | An edit that changed an existing annotation: a shape change, a move or resize, **Terminal** or **Off Edge**, a tag, or a link or its delete. Viking keeps the change and sends it again with each later save. | Check your network, then click **Retry**. **Details** shows the error to copy; **Dismiss** hides the banner. While saves keep failing it comes back at most every 2.5 minutes, and it goes away once everything is saved. |
| **Change not saved** box: `The server did not confirm this change, so it was probably not saved.` | A new structure or linked location, or an undo. Viking puts the annotation back as the server has it; a failed undo stays on the undo list. | Check your network, then make the change again (or **Ctrl+Z** again for an undo). |
| **Unsaved changes**: `{n} changes could not be saved. Close anyway and lose them?` when you close Viking | Changes still not saved; Viking has just tried once more. | **No** keeps Viking open: check the network, then close again. **Yes** loses them. |
| **Recoverable Error**: `Could not create link between locations.` or `Could not create link between structures.` | The link you just drew. The server's reasons follow. | Read the reasons; draw the link again if the cause is gone. |
| **Parent not changed**: `The server did not confirm the new parent of structure {ID}, so it was probably not changed (it was #{old ID}).` | **Change Parent**. | Check you may edit the structure, then try again. |
| **Link deleted, not re-created** or **Link not changed** | **Flip Direction** or **Bidirectional** on a structure link. | See [Viking error messages](../reference/viking-error-messages.md), "Annotation and linking". |
| **Could not save outline**, **Could not save annotation**, **Could not save circle** | A shape edit. Viking refused it before sending, and the annotation keeps its old shape. | Redraw it on the aligned part of the section. |
| Status bar: `Could not save the auto-segment outline for this annotation.` | An outline proposed by automatic segmentation. | Draw or accept the outline again. |
| **Viking error**: `Viking hit an unexpected error. ...` with `Details:` naming `CommunicationException`, `EndpointNotFoundException` or `TimeoutException` | Whatever you were doing at that moment, for example a new location linked to the previous one. The connection dropped and Viking did not catch it. | Check it (step 3); press **Copy** and report the text. |

The full list, with the messages for other areas: [Viking error messages](../reference/viking-error-messages.md).

## 2. Failures Viking does not show

Viking shows **Change not saved** for annotation edits the server does not confirm (step 1). A save can still go
wrong without a message when the server stores something other than what you meant: two people editing the same
location at once: the later save replaces the whole location
([Work alongside other annotators](work-alongside-other-annotators.md)).

- **A deleted location vanishes at once.** If the delete failed, it comes back when the section is loaded again.

So after a network problem, a warning about the server, or a long session where something looked odd, check the
server's copy (step 3).

## 3. Check what the server has

### One annotation, in a browser

Viking keeps no annotations on disk, so the server's record is the truth. Open it in a browser; for RC1 (change
`RC1` for another volume and the number for yours):

- A location: <https://websvc.codepharm.net/RC1/OData/Locations(5540)>. Read `Tags`, `Terminal`, `OffEdge`, and
  `LastModified` (UTC). `LastModified` also changes when the server refreshes a location's volume position, so a
  recent time does not prove an annotator edited it then. A deleted location answers with an empty page and the
  status 404.
- A structure's label, tags and notes:
  <https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label,Tags,Notes>.

A location's number is in the **ID** column of the cell's **Locations** tab; a structure's number is drawn on its
locations.

### Everything you saved since a time

This script lists what the server holds from you since a time you choose: locations, structures, location links and
structure links whose last editor is you. It needs no account and no Viking, and it changes nothing. Compare it with
what you did: an edit you remember that is not in the list did not save, or someone changed the same item after you.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `me` to your Viking user name (the one your status tags show) and `hours`
   to how far back to look; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter
   from datetime import datetime, timedelta, timezone

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   hours = 4

   since = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
   mine = f"trim(Username) eq '{me}'"

   def fetch(url):
       """One GET. On an error, say so without the URL: the query holds your user name."""
       try:
           r = requests.get(url, timeout=120)
           r.raise_for_status()
           return r.json()
       except requests.RequestException as e:
           why = f"HTTP {e.response.status_code}" if e.response is not None else type(e).__name__
           raise RuntimeError(f"OData query failed ({why}); check odata and me, or try again later") from None

   def get(path):
       return fetch(f"{odata}/{path}")["value"]

   def local(stamp):
       return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone().strftime("%a %H:%M")

   locations = get(f"Locations?$filter={mine} and LastModified ge {since}"
                   "&$select=ID,ParentID,Z,Terminal,OffEdge,LastModified&$orderby=LastModified")
   print(f"locations changed or made: {len(locations)}")
   print("  by section:", dict(sorted(Counter(int(l['Z']) for l in locations).items())))
   for l in locations[-20:]:
       marks = " Terminal" * l["Terminal"] + " Off Edge" * l["OffEdge"]
       print(f"  {local(l['LastModified'])} location {l['ID']} of {l['ParentID']} on section {l['Z']:g}{marks}")

   structures = get(f"Structures?$filter={mine} and LastModified ge {since}"
                    "&$select=ID,Label,LastModified&$orderby=LastModified")
   print(f"structures changed or made: {len(structures)}")
   for s in structures[-20:]:
       print(f"  {local(s['LastModified'])} structure {s['ID']} label {s['Label']!r}")

   links = get(f"LocationLinks?$filter={mine} and Created ge {since}&$orderby=Created")
   print(f"location links made: {len(links)}")
   for k in links[-20:]:
       print(f"  {local(k['Created'])} {k['A']} - {k['B']}")

   synapse_links = get(f"StructureLinks?$filter={mine} and LastModified ge {since}&$orderby=LastModified")
   print(f"structure links made or changed: {len(synapse_links)}")
   for k in synapse_links[-20:]:
       arrow = "<->" if k["Bidirectional"] else "->"
       print(f"  {local(k['LastModified'])} {k['SourceID']} {arrow} {k['TargetID']}")
   ```

Times are in your computer's time zone. Each list shows its newest 20; `by section` counts every location, so a
section you worked on that is missing there is the first place to look.

The lists cannot show a delete (the record is gone; check it in a browser as above), and a tag or note you removed
shows only as a later time on the structure.

## 4. Read the session log

Viking writes each failed save to the session log, `%LOCALAPPDATA%\Viking\Logs\<date and time>.log`, one file per
session ([Viking's local files](../reference/vikings-local-files.md)). Open the newest in a text editor and search
for:

| Text | Meaning |
| --- | --- |
| `The server rejected the update:` | The server refused a location or structure save; the reason follows. |
| `An error occurred during the update:` | A location or structure save did not reach the server (network, time-out). |
| `Exception saving:` | A save of links or another kind of record failed. |
| `Error creating link between locations, link not created:` | A location link failed. |
| `Error deleting link between locations` | A location link delete failed. |
| `Unhandled UI exception:` | The same error as a **Viking error** window. |

A line `Saving this number of objects: {n}` comes before each save, so the lines just above a failure show how many
edits it carried.

## 5. Redo what did not save

1. Note each missing edit's position first (**Ctrl+C** over the spot; [Share a location](share-a-location.md)).
2. Close Viking and open the volume again, so the view shows only what the server has.
3. Make the missing edits again, then run the script in step 3 once more.
4. If saves keep failing, report it as in [Connect to a volume](connect-to-a-volume.md), "Reporting a problem", with
   the log lines from step 4 and the time.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The script prints nothing for an hour you know you worked | `me` does not match your user name, or `hours` is too short. | Use the name your status tags show, exactly; raise `hours`. |
| An edit you made appears with another user's name in Viking's **Last Editor** column | Someone, or a bulk job such as **Update Volume Positions**, changed it after you. | Not a failed save. See [Work alongside other annotators](work-alongside-other-annotators.md). |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)` | The OData service answered with an error (a wrong volume name, or a quote in `me`). | Open the `odata` URL in a browser and read the error. |
| Saves fail only on some sections, after a **Transforms Missing** warning at start-up | Viking refuses saves on sections whose transform did not load. | [Connect to a volume](connect-to-a-volume.md), "If it doesn't work". |
| The edit is back after you reopened the volume, though it had looked lost | Viking sent it again with a later save. | Nothing to do. |
