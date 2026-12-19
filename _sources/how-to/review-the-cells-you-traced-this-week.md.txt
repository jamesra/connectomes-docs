---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/review_my_week.py (the read-only script on this page)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username set when shape, type, radius, width, tags or end marks change)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureExtensions.cs (Sync: every structure save sets Username)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (IsUnverifiedTerminal: fewer than two links and no Terminal, Off Edge, Varicosity Cap or Untraceable)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Created, LastModified, Username)"
  - "connectomes-docs:source/reference/annotation-records.md (TypeCode, Radius 0 for a point, Tags)"
  - "connectomes-docs:source/how-to/resume-your-own-cell-after-weeks-away.md (position refresh windows; Username kept on a refresh), find-your-cells-unlinked-synapse-halves-across-the-volume.md (child types linked in at least 10 % of their structures), check-your-own-cell-before-you-tag-it-done.md, find-unlinked-location-islands-inside-a-cell.md, settle-a-volumes-questionable-locations.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ ($metadata: Location, Structure, StructureLink fields; ID in (...) lists of 100; script run for recent editors, 2026-12-07)"
---

# Review the cells you traced this week

A read-only list of every cell you changed in the last days, with its open ends, unlinked locations, child structures
with no partner and the tags you left, so you can check your own work before others review or analyse it.

Why it matters: an end you meant to come back to, a location you forgot to link, or a synapse half whose partner you
never marked looks finished to everyone else. Analyses read the cell as it is: a missing link splits it, an open end
shortens it, an unlinked half drops a contact from the circuit. Finding these while you still remember the tissue
takes minutes; finding them months later takes a review.

For one cell you are about to hand in, use [Check your own cell before you tag it Done](check-your-own-cell-before-you-tag-it-done.md).
This page covers every cell you touched, at the end of a week or a session.

## What the script lists

It takes the locations whose **Last Editor** is you and whose change time is on or after a day you choose, and
groups them by cell (a synapse half's location counts toward its cell). For each cell it prints:

| Column | Means |
| --- | --- |
| `changed` | Locations you changed since that day: placed, moved, reshaped, tagged or marked. |
| `made` | Of those, the ones you placed since that day. |
| `sections` | The lowest and highest section among them. |
| `open` | Your changed locations of the cell with one link and no end mark (no **Terminal** or **Off Edge**, no **Untraceable** or **Varicosity Cap** tag): ends nobody finished. |
| `unlinked` | Your changed locations of the cell with no link at all: a piece not joined to the rest, or a cell of one location. |
| `no partner` | Child structures you changed (synapse and gap junction halves, for example) with no link to a partner, of the types that are linked in at least 10 % of their structures across the volume ([Find your cells' unlinked synapse halves](find-your-cells-unlinked-synapse-halves-across-the-volume.md)). |
| `tags` | Tags now on your changed locations, and, marked `(structure)`, on the cells and child structures whose own record you saved since that day. |

Points (radius 0), circles, outlines and lines are all checked the same way, by their links and marks. One row per
open end, unlinked location and half with no partner goes to `my-week.csv`, to work down.

Your user name is used only in the question to the server. The script does not print it or write it to the file, so
you can share the output with a reviewer.

## 1. Run it

The script reads the volume's public {term}`OData` service. It needs no Viking, and it changes nothing.

1. Make a folder and open a terminal in it. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Download {download}`review_my_week.py <../../media/scripts/review_my_week.py>` into the folder.
3. See its options:

   % check: run
   ```console
   python review_my_week.py --help
   ```

4. Run it with your user name exactly as Viking shows it under **Last Editor** on a location you placed:

   % check: skip needs the reader's own user name
   ```console
   python review_my_week.py --user "your user name"
   ```

   It looks back seven days. For another start, add `--since 2026-12-01`. For another volume, add
   `--odata` with the volume's OData address: the default, `https://websvc.codepharm.net/RC1/OData`, with `RC1`
   changed to the volume's name.

A week of tracing takes a few seconds.

Example on RC1 for one annotator's last two weeks, checked 2026-12-07 (the start of the output):

```text
locations you changed since 2026-11-20: 203
  2026-11-20     203

cells: 24
cell      label         changed  made  sections   open  unlinked  no partner  tags
516       RodBC              66    24  254-300       5         0           0  Conventional (structure) x5
207974                        7     7  295-298       3         0           0  Bipolar (structure), Glutamate (structure), Ribbon (structure)
197693    MC                 15    10  277-287       2         0           0
...
3257      GAC Aii            14     6  286-298       0         0           1
207959    MC                  2     2  263           0         1           0  Fragment (structure)
...
work list (34 rows): my-week.csv
```

Cells with the most to look at come first.

## 2. Check the days

The lines under the first count are your changes per day. A day with thousands of changes you didn't make is a
position refresh: it rewrites the change time of locations across the volume and keeps each one's **Last Editor**, so
cells you traced long ago appear
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), "When a position refresh hides
your last edit"). Run the script again with `--since` set to the day after the refresh.

## 3. Work down the list

Open `my-week.csv` in a spreadsheet. For each row, press **F12** in Viking, type the `location` number, and decide by the row's `check`.
Write what you did in the `outcome` column.

| Check | Look for | What to do |
| --- | --- | --- |
| open end | Does the process go on, end in a tip, leave the volume, or get lost? | Trace on, or mark it **Terminal**, **Off Edge** or **Untraceable** ([Mark the ends of a cell](mark-the-ends-of-a-cell.md), [Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). |
| unlinked | Is it part of this cell, and which location next to it continues it? | Link it, or delete it if it was placed by mistake ([Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md)). On a cell of one location, trace on or delete the cell. |
| no partner | Is the partner cell traced across the contact? `detail` gives the type and the half's number. | Add the partner's half and the link, or write in a note on the half why it has none ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)). |

Then look at the `tags` column of each cell:

- **Questionable** on your locations: a doubt you left. Settle it now if you can, or make sure the note says what you
  saw ([Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md)).
- A status tag on the cell that no longer fits (you finished, or stopped): change it
  ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

An `open end` you placed this week is often the end you stopped at today. Leave it if you will trace on, and say so
in the cell's notes so the next person knows it is not finished.

Run the script again when you are done: settled rows drop out, and new ends of branches you traced on appear.

## Limits

- **Only what still carries your name.** If someone else changed one of your locations after you, it shows their
  name and is not listed. A location you deleted is not listed at all.
- **Only your changed locations are checked.** An open end on the same cell that you didn't touch this week is not
  listed; for the whole cell use [Check your own cell before you tag it Done](check-your-own-cell-before-you-tag-it-done.md).
- **Tags as they are now.** The service keeps only the last state of each record, so the script shows the tags that
  are there, not what you changed them from. The full history is with the database owner
  ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)).
- **Links you made from your location to someone else's** count as links; the other location's record is not
  checked.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `locations you changed since ...: 0` | The user name doesn't match, or you changed nothing since that day. | Copy the name from **Last Editor** on a location you placed; try an earlier `--since`. |
| Many cells you haven't touched in months | A position refresh fell inside the days you asked for. | Step 2: start after the refresh. |
| `error: the following arguments are required: --user` | The command has no `--user`. | Add `--user "your user name"`. |
| `ValueError: Invalid isoformat string` | `--since` is not written as a date. | Write it as `2026-12-01`. |
| `the OData service answered HTTP 404 to a Locations query` | The volume name in `--odata` is wrong. | Open the `--odata` address with `/Locations?$top=1` in a browser and read the error. |
| `the OData service answered HTTP 400 to a ... query` | The service refused the question; the script doesn't print it, because it holds your user name. | Try again with a later `--since`; if it stays, tell the volume's administrator. |
| `no answer from the OData service to a ... query` | The service didn't answer in time, or your connection is down. | Try again later. |
