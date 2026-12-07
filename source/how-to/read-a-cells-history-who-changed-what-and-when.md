---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (Last Editor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (Last Editor, Modified (UTC))
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Last Editor)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username set only when shape, type, radius, width, tags or end marks change; the volume shape is not compared)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureExtensions.cs (Sync: every structure save sets Username)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureLinkExtensions.cs (Sync sets Username)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (location links: Username at creation)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Created, LastModified, Username "Last username to modify the row"; Location_update trigger sets LastModified on every update)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (Created, LastModified, Username; Structure_LastModified trigger)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql (Username, Created; no LastModified)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql (Username, Created, LastModified)
  - "connectomes-docs:source/how-to/recover-annotation-history-from-change-data-capture.md (full history, database owner only; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180) Created, LastModified, Username; Structures(180)/Locations grouped by Username; 729 of 1518 locations with LastModified on or after 2026-11-17 under many last editors; LocationLinks with blank Username; 2026-12-07)"
---

# Read a cell's history: who changed what and when

How to see who worked on a cell and when, from Viking's **Last Editor** columns and from the volume's read-only
{term}`OData` service, and what those records cannot tell you.

Why it matters: before you change, review or analyse a cell you need to know whose tracing it is, whether someone is
still working on it, and which parts changed recently. The records answer most of that, but they keep only the last
change to each annotation, so they are easy to over-read.

## What is recorded

Every annotation record carries three fields
([Annotation records](../reference/annotation-records.md)):

| Field | Holds | Shown in Viking as |
| --- | --- | --- |
| `Created` | When the record was made (UTC). | Not shown. |
| `LastModified` | When the record was last written (UTC). | **Modified (UTC)** on the **Locations** tab (before Viking 1.2.157: **Modified**). |
| `Username` | The **last** user to change it. | **Last Editor**. |

`Username` is the last modifier only. It is not who made the record, and the record keeps no list of earlier
editors. When a second person changes a location, the first person's name is gone from it.

What counts as a change differs by record:

| Record | `Username` changes when | `LastModified` changes when |
| --- | --- | --- |
| A cell or other structure | Any save of it: label, tags, notes, type, confidence, parent. Pressing a status-tag key is a save. | Any save. |
| A location (one shape on one section) | Its shape, type, size, tags or end marks (Terminal, Off Edge) change. | Any write, including a refresh of its volume position. |
| A location link | Never: a link is made or deleted, not changed, so `Username` is who made it. | (No such field; `Created` only.) |
| A structure link (synapse or gap junction pairing) | Any save, for example **Flip Direction**. | Any save. |

So:

- **A location's `LastModified` can be newer than its last editor's work.** When an operator refreshes volume
  positions after a registration change, every refreshed location gets a new `LastModified` and keeps its old
  `Username` ([Update volume positions](update-volume-positions.md)). Many locations with the same minute under many
  different names is that, not tracing.
- **A cell's own `LastModified` says nothing about its locations.** Tracing a new branch changes the locations, not
  the cell's record. Tagging or relabelling the cell changes the cell's record and makes you its last editor, even if
  you traced nothing.
- **Deletes leave nothing to read here.** A deleted location or structure is gone from these records.
- **Old records can have an empty `Username`**, or a computer's network address instead of a user name; early
  records were saved that way.

## In Viking

1. Right double-click any location of the cell, **Properties**.
2. **Locations** tab: click **Modified (UTC)** to sort, newest first after a second click. **Last Editor** on each
   row is the last person to change that location.
3. **Child Structures** tab: **Last Editor** for each synapse half, gap junction half and other child.
4. For the cell's own record, list its type (**Structure Types** tab, right-click **Cell**, **Properties**,
   **Structures**) and read the cell's row ([List the structures of a type](list-structures-by-type.md)).

What each column holds: [Locations and Child Structures tab columns](../reference/locations-and-child-structures-columns.md).
To watch others' changes as they happen (Review rights):
[Watch others' edits with the review feed](watch-others-edits-with-the-review-feed.md).

## From the OData service

These pages need no account and change nothing. Change `180` to your cell and `RC1` to your volume.

- **The cell's own record.**
  [`Structures(180)?$select=ID,Label,Created,LastModified,Username`](https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label,Created,LastModified,Username)
- **Its newest location changes.**
  [`Structures(180)/Locations?$select=ID,Z,Created,LastModified,Username&$orderby=LastModified desc&$top=20`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Locations?$select=ID,Z,Created,LastModified,Username&$orderby=LastModified%20desc&$top=20)
- **How many of its locations each user changed last.**
  [`Structures(180)/Locations?$apply=groupby((Username),aggregate($count as N))`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Locations?$apply=groupby((Username),aggregate($count%20as%20N)))

### A summary of one cell

This script prints, for one cell: its record, the locations made per year (from `Created`, which no later edit
changes), the last editors of its locations with the date of each one's newest change, and who made its location
links. It needs no account and no Viking, and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cell` to the cell number; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 180

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()

   def name(username):
       return username.strip() or "(none)"

   record = get(f"Structures({cell})?$select=ID,Label,Created,LastModified,Username")
   print(f"cell {cell}, label {record['Label']!r}: created {record['Created'][:10]}, "
         f"record last saved {record['LastModified'][:10]} by {name(record['Username'])}")

   locations = get(f"Structures({cell})/Locations?$select=ID,Created,LastModified,Username")["value"]
   print(f"\nlocations made per year ({len(locations)} in all):")
   for year, n in sorted(Counter(l["Created"][:4] for l in locations).items()):
       print(f"  {year}: {n}")

   print("\nlast editor of each location (count, newest change):")
   newest = {}
   for l in locations:
       who = name(l["Username"])
       newest[who] = max(newest.get(who, ""), l["LastModified"])
   for who, n in Counter(name(l["Username"]) for l in locations).most_common():
       print(f"  {who}: {n}, newest {newest[who][:10]}")

   links = get(f"Structures({cell})/LocationLinks")["value"]
   print(f"\nlocation links ({len(links)}) by who made them:")
   for who, n in Counter(name(k["Username"]) for k in links).most_common(10):
       print(f"  {who}: {n}")
   ```

Read it with the table above in mind. A user with many locations and an old "newest" date traced most of those
parts and nobody changed them since. A recent "newest" date on almost every user at once is a position refresh. The
links made by each user are the best guide to who traced which part, because a link's `Username` never changes.

### Who was working on it before a given date

The service cannot answer this for parts someone changed later: the earlier names are overwritten. If you need the
earlier values (a location's shape before an edit, who deleted a structure), ask the volume's database owner. They
can read the database's change history, where it is switched on
([Recover annotation history from change data capture](recover-annotation-history-from-change-data-capture.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| Most of a cell's locations changed on one day, under many names | A volume position refresh after a registration change. | Not tracing. Look at changes before that day, or at the location links. |
| You tagged a cell and now show as its **Last Editor** | Any save of the cell's record sets the last editor. | Nothing to fix; the locations keep their own last editors. |
| A name in the lists ends in spaces, or two names differ only by spaces | User names are stored padded with spaces. | The script strips them; in a browser, ignore them. |
| `Last Editor` is empty, or a network address | An early record, saved without a user name. | Use `Created` and the location links instead. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error (a wrong volume name or cell number). | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
