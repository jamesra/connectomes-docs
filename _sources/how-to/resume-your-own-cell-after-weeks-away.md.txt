---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Annotation > Open Last Modified Location)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GotoLastModifiedLocation; ReturnToLastEditedLocation on Backspace; GoToLocation clears LastEditedAnnotationID; OnContinueLastTrace does nothing without it)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, kept in memory for the session only)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/LocationStore.cs (GetLastModifiedLocation)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (GetLastModifiedLocation: the calling user's row from SelectLastModifiedLocationByUsers; null on any error)
  - Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/SelectLastModifiedLocationByUsers.sql (per Username, the location with the newest LastModified)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username kept when only the volume position changes)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/VolumePositionUpdateJob.cs (position refresh; TryRepairLocationType)
  - "connectomes-docs:source/how-to/hand-a-half-traced-cell-to-another-annotator.md (note layout and the read-only cell check, linked)"
  - "connectomes-docs:source/how-to/read-a-cells-history-who-changed-what-and-when.md (what LastModified and Username record, linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations $count by LastModified window: a position refresh 2026-11-17 07:07-09:28 UTC and 2026-11-18 01:06-01:08 UTC wrote most of RC1's locations; Username unchanged on them, e.g. Locations(6735); 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Resume your own cell after weeks away

How to find where you stopped on a cell you traced weeks or months ago, read what you left for yourself, find its
open ends, and see what changed while you were away, before you place anything new.

Why it matters: after a long break your memory of the cell is the weakest record. A branch you meant to come back
to looks the same as one you stopped on purpose, and others may have traced, reviewed or split the cell since. If
you continue from the wrong end, or re-trace a branch someone else finished, the cell gains a duplicate branch or a
wrong link, and its skeleton, synapse counts and connectivity carry the error into every analysis.

## 1. Find the cells you were working on

If you know the cell's number, go to it with **Annotation → Go to Structure ID** (**F11**) ([Find a cell](find-a-cell.md))
and skip to step 2.

If you don't:

- **Annotation → Open Last Modified Location** goes to the location with the newest change time among the locations
  whose **Last Editor** is you. **Backspace** does the same when you have placed or changed nothing yet in this
  Viking session (after that, it goes to the location you placed last in the session).
- **Check the date before you trust it.** Right double-click the location, **Properties**, **Locations** tab: read
  **Modified (UTC)** on its row. If the date is not a day you traced, the jump was made by a position refresh (below),
  not by you.
- If it shows `No last edited location found under your name, or the server could not answer.`, no location has you
  as its **Last Editor**, or the server did not answer.

### When a position refresh hides your last edit

When an operator refreshes a volume's positions after a registration change
([Update volume positions](update-volume-positions.md)), every refreshed location gets a new change time and keeps
its **Last Editor**. So after a refresh:

- **Open Last Modified Location** (and **Backspace** at the start of a session) goes to whichever of your locations
  the refresh wrote last, which can be any cell you ever traced.
- Sorting a cell's **Locations** tab by **Modified (UTC)** puts refreshed rows at the top, with your old name on
  them.

A refresh shows as a burst: thousands of locations changed within a few hours, under many different last editors.
Example: on RC1 a refresh on 2026-11-17 (about 07:07 to 09:28 UTC) and a short second pass on 2026-11-18 (about
01:06 to 01:08 UTC) rewrote the change time of most of the volume's locations. Your real edits are the changes
outside those windows, and the locations you made (their creation time never changes).

A location the refresh also repaired (a shape that didn't match its type) shows the operator who ran it as its last
editor; it is no longer under your name.

### A read-only list of your recent work

This script lists the cells you changed since a date, leaving out the refresh windows, newest first, with one
location to go to on each. It reads the volume's public {term}`OData` service, needs no account and no Viking, and
changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `me` to your user name exactly as Viking shows it under **Last
   Editor**, `since` to a day before your last session, and `refreshes` to the volume's refresh windows (the two
   below are RC1's; {ref}`find them for another volume <find-refresh-windows>`). For another volume, change `RC1` in
   `odata`.

   % check: run
   ```python
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   since = "2026-10-01"
   refreshes = [("2026-11-17T07:00:00Z", "2026-11-17T09:30:00Z"),
                ("2026-11-18T01:00:00Z", "2026-11-18T01:10:00Z")]

   def fetch(url):
       """One GET. On an error, say so without the URL: the query holds your user name."""
       try:
           r = requests.get(url, timeout=300)
           r.raise_for_status()
           return r.json()
       except requests.RequestException as e:
           why = f"HTTP {e.response.status_code}" if e.response is not None else type(e).__name__
           raise RuntimeError(f"OData query failed ({why}); check odata and me, or try again later") from None

   def get_all(path):
       url, rows = f"{odata}/{path}", []
       while url:
           page = fetch(url)
           rows += page["value"]
           url = page.get("@odata.nextLink")
       return rows

   mine = f"trim(Username) eq '{me}' and LastModified ge {since}T00:00:00Z"
   outside = " and ".join(f"not (LastModified ge {a} and LastModified lt {b})" for a, b in refreshes)

   hidden = fetch(f"{odata}/Locations?$filter={mine} and not ({outside})&$count=true&$top=0")["@odata.count"]
   edits = get_all(f"Locations?$filter={mine} and {outside}"
                   "&$select=ID,Z,Created,LastModified"
                   "&$expand=Parent($select=ID,ParentID)")

   # A synapse or other child structure counts toward the cell it belongs to
   cells = {}
   for l in edits:
       cell = l["Parent"]["ParentID"] or l["Parent"]["ID"]
       c = cells.setdefault(cell, {"changed": 0, "made": 0, "newest": "", "where": None})
       c["changed"] += 1
       c["made"] += l["Created"] >= since
       if l["LastModified"] > c["newest"]:
           c["newest"], c["where"] = l["LastModified"], l

   print(f"your location changes since {since}, refreshes left out: {len(edits)}")
   print(f"your locations whose newest change is a refresh (not listed): {hidden}\n")
   print("cell      newest change     changed  made  go to")
   for cell, c in sorted(cells.items(), key=lambda kv: kv[1]["newest"], reverse=True)[:25]:
       w = c["where"]
       print(f"{cell:<9} {c['newest'][:16]}  {c['changed']:>7}  {c['made']:>4}  "
             f"location {w['ID']} on section {w['Z']:g}")
   ```

**made** counts the locations you created since `since`; **changed** also counts ones you moved, resized, tagged or
marked. Type a location number from the last column into **Annotation → Go to Location ID** (**F12**).

What it can't show: a location you changed before a refresh, and that nobody changed after it, carries the refresh
time; the script leaves it out. Your notes and the cell's open ends (below) fill that gap.

(find-refresh-windows)=
### Find a volume's refresh windows

Count the volume's location changes per day; a refresh day has thousands to hundreds of thousands, an ordinary day
far fewer. Paste this after the script above (it reuses `odata`):

% check: run
```python
from datetime import date, timedelta

day, end = date.fromisoformat("2026-11-10"), date.fromisoformat("2026-11-24")
while day < end:
    nxt = day + timedelta(days=1)
    n = requests.get(f"{odata}/Locations?$filter=LastModified ge {day}T00:00:00Z"
                     f" and LastModified lt {nxt}T00:00:00Z&$count=true&$top=0",
                     timeout=300).json()["@odata.count"]
    print(day, n)
    day = nxt
```

For a busy day, narrow the window by changing the times in the filter to hours. Leaving a whole day out also leaves
out your real edits that day.

## 2. Read what you left

1. Close and reopen the volume, so Viking's copy of the notes is the server's latest
   ([Answer a reviewer's notes after Needs Work](answer-a-reviewers-notes-after-needs-work.md), step 2).
2. Open the cell's **Properties** (right double-click any of its locations, **Properties**) and read the **Notes**
   tab from the bottom up: your last dated note, any reviewer's note after it.
3. Read the tags under the cell's number. If your `In Progress` is gone, or someone else's is there, see step 4.
4. Go to each position in your note (**Ctrl+G**, paste) ([Share a location](share-a-location.md)).

If you left no note, the cell's open ends and its history (steps 3 and 4) are all there is.

## 3. Find the open ends

An end with no end mark is one nobody finished: its number is orange.

1. Right double-click any location of the cell, **Unmarked process terminals**, and click each entry
   ({ref}`find-unfinished-branches`).
2. For each end, decide from the tissue and your note whether to continue it or mark it
   ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).

To list the open ends, unlinked synapse halves and recent changes in one go, run the read-only check in
[Hand a half-traced cell to another annotator](hand-a-half-traced-cell-to-another-annotator.md), "A read-only check
of the cell", with `since` set to the date of your last session.

## 4. See what changed while you were away

1. On the **Locations** tab, sort by **Modified (UTC)**, newest first. Skip the rows whose time falls in a refresh
   window. A newer row under another **Last Editor** means someone traced, moved or marked that location.
2. On the **Child Structures** tab, look at **Last Editor** for synapse and gap junction halves you did not place.
3. If the cell's label, tags or notes changed, the cell's own record shows the last person who saved it
   ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)).
4. If someone else worked on the cell, ask them what they did before you add anything
   ([Work alongside other annotators](work-alongside-other-annotators.md)).

A cell that was split while you were away has fewer locations, and the split-off part has a new number with a copy
of your notes ([Split or merge a cell](split-or-merge-a-cell.md)).

## 5. Pick up the tracing

1. Claim the cell again if your `In Progress` tag is gone
   ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md), "Claim it").
2. Add a dated line to the notes: "resumed; continuing the branch at location ...".
3. Go to the open end. On the next section, start with a **drag from the end's arrow circle** to the process.
   **Enter** does nothing yet: going to a location (by **F12**, **Ctrl+G**, **Open Last Modified Location**,
   **Unmarked process terminals**, or **Backspace** before you have edited anything this session) clears "the
   location you placed last", so **Enter** has nothing to link from until you place one ([Trace across a branch point](trace-across-a-branch-point-and-a-tangential-process.md)).
4. After the first new location, continue with **Enter** as usual.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Open Last Modified Location** goes to a cell you haven't touched for years | A position refresh wrote that location last, under your old name. | Use the script above, or your notes. |
| `Could not ask the server for your last edited location.` | The request failed; **Details** gives the network error. | Check your connection; try again later. |
| `No last edited location found under your name, or the server could not answer.` | No location has you as its last editor, or the server didn't answer. | Check your user name under **Last Editor** on a location you know you made; try again later. |
| **Backspace** goes somewhere you didn't expect | In a new session it uses the server's newest location under your name (refresh included); later, the last location you edited in this session. | Go by cell number (**F11**) or location number (**F12**). |
| **Enter** places nothing at an open end | You went there by a jump, which clears the location Viking links from. | Drag from the end's arrow circle for the first location. |
| The script prints `0` changes, but you traced since `since` | `me` doesn't match your user name, or all your changes fall in a refresh window. | Copy the name from **Last Editor**; check the windows. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)`, `KeyError: 'value'` or `'@odata.count'` | The OData service answered with an error (a wrong volume name, or a quote in `me`). | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
