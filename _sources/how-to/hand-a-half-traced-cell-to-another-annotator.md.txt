---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationsODataQuery.cs (Locations tab query, link count, Varicosity Cap and Untraceable tags)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (IsUnverifiedTerminal rule, Last Editor, Modified (UTC))
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (bookmarks kept on the PC)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username changes only when the annotation changes)
  - "connectomes-docs:source/how-to/pick-a-cell-and-hand-it-on.md (claim, hand on, take over: the steps, linked, not repeated)"
  - "connectomes-docs:source/how-to/find-which-of-your-edits-did-not-save.md (the giver's save check, linked)"
  - "connectomes-docs:source/how-to/share-a-location.md (Export → XML of a bookmark folder, Ctrl+C positions)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180) Notes and Tags; Locations of 180 with LocationLinksA/B expanded; Structures(180)/Children with SourceOfLinks/TargetOfLinks; 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Hand a half-traced cell to another annotator

How to pass a cell you have only partly traced to someone else, so they can carry on from where you stopped, and
what they check before they add anything.

The order of the steps (claim, tags, notes) is in [Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md).
This page adds what a mid-trace handover needs beyond that: a handover note the next person can work from, positions
that survive the move to another computer, and a check of what the server really holds.

Why it matters: a half-traced cell has ends of two kinds that look the same on screen: ends you simply had not
reached yet, and ends you stopped at on purpose (a damaged section, a doubtful branch). If the next annotator cannot
tell them apart, they either re-trace work you judged wrong or leave a branch unfinished that the cell's skeleton,
synapse counts and connectivity then lack.

## Hand it over

1. **Make sure your edits are on the server.** Viking does not always say when a save fails, and the next person
   sees only what the server has. Run the check in
   [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md) for the hours you worked.
2. **Mark the ends you are sure of** and leave the rest unmarked, as in
   [Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md), "Hand it on", step 1. An unmarked end
   is how the next person finds open work.
3. **Write a handover note** at the end of the cell's **Notes** (layout below). Notes are stored on the server with
   the cell, so they reach the next person whatever computer they use.
4. **Move your bookmarks into the note.** Bookmarks are kept on your computer only
   ([Bookmarks and measuring](bookmarks-and-measuring.md)). For each bookmark the next person needs, go to it, point
   at the spot, press **Ctrl+C** and paste the position into the note. If there are many, also export the folder
   (**Export → XML...**) and send the file ([Share a location](share-a-location.md)); the note stays the record.
5. **Take off your claim.** Remove your `In Progress` tag (see the tag table in
   [Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md), "Hand it on", step 4). Leave the new
   claim to the person who takes it.
6. **Send the cell number** and the date of your note to the next person.

### The handover note

One block, dated, added below whatever is already in the notes. Leave earlier notes as they are.

```text
2026-12-07 handover from <your user name>:
Traced: soma and the main dendrite down to section 300.
Open, not reached yet:
  - descending branch, last location on section 300:
    X: 70120.4	Y: 58110.2	Z: 300	DS: 2.30
Stopped on purpose:
  - thin branch lost over sections 305/306 (damaged section), not followed further:
    X: 71282.0	Y: 59445.6	Z: 305	DS: 2.30
Doubts: the gap junction on section 288 may be an adherens junction (tagged Questionable).
Partner cells I started: none.
```

- **Open** ends are unmarked on purpose; the next person continues them.
- **Stopped on purpose** ends say why. If you could not decide between Off Edge and Untraceable, say so here rather
  than guess ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).
- **Doubts** point at the locations you tagged `Questionable`
  ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
- **Partner cells** are cells you started from this cell's synapse or gap junction halves and did not finish
  ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).

If your team keeps its own note format, use that; the point is that every open end has a position and a reason.

## Take it over

Before you add anything, check that the cell on the server matches the note. Things change between a handover and a
takeover: a failed save, a reviewer's fix, a third person continuing a branch.

1. **Read the server's copy of the notes**, not Viking's **Properties** window, which can show an older copy
   ([Work alongside other annotators](work-alongside-other-annotators.md)). The script below prints them.
2. **Compare the open ends with the note.** Every unmarked end on the cell should be either listed as open in the
   note or explained. An end that is in neither is a branch nobody accounted for: ask the giver before you trace it.
3. **Look at edits made after the note's date.** The script lists the newest location changes and their
   {term}`Last Editor`. A change by someone other than the giver after the handover means a third person worked
   on the cell: ask them what they did. The Last Editor is only the last person to change each annotation, not who
   made it ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)).
4. **Check unlinked synapse and gap junction halves.** A half with no link either waits for a partner cell or was
   forgotten; the note's "Partner cells" line should say which.
5. **Go to each position in the note** (**Ctrl+G**, paste) and look at the open ends yourself, then claim the cell
   as in [Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md), "Take over a cell from someone".

### A read-only check of the cell

This script reads the cell from the volume's public {term}`OData` service. It needs no account and no Viking, and it
changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cell` to the cell number and `since` to the date of the handover note;
   for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from xml.etree import ElementTree

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 180
   since = "2026-11-01"

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()

   def tag_names(xml):
       try:
           return {a.get("Name") for a in ElementTree.fromstring(xml).iter("Attrib")} if xml else set()
       except ElementTree.ParseError:  # a few old records hold a bare ";" instead of XML
           return set()

   record = get(f"Structures({cell})?$select=Label,Tags,Notes")
   print("tags:", sorted(tag_names(record["Tags"])) or "(none)")
   print("notes (server copy):")
   print(record["Notes"] or "(none)")

   # Open ends: the same rule as Viking's IsUnverifiedTerminal column
   locations = get(f"Locations?$filter=ParentID eq {cell}"
                   "&$select=ID,Z,Terminal,OffEdge,Tags,Username,LastModified"
                   "&$expand=LocationLinksA($select=A),LocationLinksB($select=B)")["value"]
   ends = [l for l in locations
           if len(l["LocationLinksA"]) + len(l["LocationLinksB"]) < 2
           and not (l["Terminal"] or l["OffEdge"])
           and not tag_names(l["Tags"]) & {"Varicosity Cap", "Untraceable"}]
   print(f"\nopen ends: {len(ends)}")
   for l in sorted(ends, key=lambda l: l["Z"])[:30]:
       print(f"  location {l['ID']} on section {l['Z']:g}")

   # Location changes on or after the handover date, newest first
   recent = sorted((l for l in locations if l["LastModified"] >= since),
                   key=lambda l: l["LastModified"], reverse=True)
   print(f"\nlocations changed since {since}: {len(recent)} of {len(locations)}")
   for l in recent[:10]:
       print(f"  {l['LastModified'][:16]}  location {l['ID']} on section {l['Z']:g}, "
             f"last editor {l['Username'].strip() or '(none)'}")

   # Synapse and gap junction halves (and other children) with no structure link
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes?$select=ID,Name")["value"]}
   children = get(f"Structures({cell})/Children?$select=ID,TypeID"
                  "&$expand=SourceOfLinks($select=SourceID),TargetOfLinks($select=TargetID)")["value"]
   unlinked = [c for c in children if not c["SourceOfLinks"] and not c["TargetOfLinks"]]
   print(f"\nchild structures with no link: {len(unlinked)} of {len(children)}")
   for c in unlinked[:20]:
       print(f"  {types.get(c['TypeID'], c['TypeID'])} {c['ID']}")
   ```

The open-end list shows the first 30 by section; the count is the same rule as Viking's **IsUnverifiedTerminal**
column, so a cell traced as single circles on some sections can show many. Go to a location from the list by typing its number into **Annotation → Go to Location ID** (**F12**). Organelles and
markers never have links, so they appear in the last list too; look only at the halves of contacts.

A position refresh by an operator (Update Volume Positions) changes the time on many locations at once and leaves the
Last Editor as it was. A long run of changes at the same minute, under many names, is that, not tracing.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The note lists an open end that the script does not | Someone marked it, or continued the branch, after the note. | Look at that location's **Last Editor** and **Modified (UTC)** in the **Locations** tab; ask them. |
| The script lists an open end the note does not mention | The giver missed it, or it was added after the note. | Ask the giver before tracing it. |
| The note's text is not in Viking's **Notes** tab | Viking's copy is older than the server's. | Close and reopen the volume before editing the notes ([Answer a reviewer's notes after Needs Work](answer-a-reviewers-notes-after-needs-work.md), step 2). |
| A position from the note opens on the wrong spot | The position was typed by hand, or copied before a section was re-registered. | Use the location number instead (**F12**). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error (a wrong volume name or cell number). | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
