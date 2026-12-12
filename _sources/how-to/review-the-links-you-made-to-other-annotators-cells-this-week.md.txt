---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/review_my_links.py (the read-only script on this page)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureLinkExtensions.cs (Sync: every link save sets Username to the caller)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (CreateStructureLink, UpdateStructureLinks)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql (Username: last user to modify the row; Created: row creation date, set by the database)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags with Value=@Username)"
  - "connectomes-docs:source/how-to/find-synapse-halves-whose-link-points-the-wrong-way.md (Flip Direction and Bidirectional delete the link and draw it again), check-that-linked-halves-sit-on-sections-near-each-other.md, find-synapse-halves-linked-to-their-own-cell.md, move-or-delete-an-annotation-another-annotator-made.md, work-alongside-other-annotators.md, trace-a-cell-and-its-connections.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ ($metadata: StructureLink SourceID, TargetID, Bidirectional, Username, Created, Source, Target; Structure Tags, Label, ParentID; trim(Username) filters; script run for a recent editor, 2026-12-07)"
---

# Review the links you made to other annotators' cells this week

A read-only list of the {term}`structure link`s you made in the last days that join a synapse or other child
structure to a cell someone else traced, so you can check each one and tell that annotator.

Why it matters: a structure link is a connection in the circuit. A link from your cell to a neighbour's cell adds a
partner to their cell too, and they may not notice it. If the link lands on the wrong cell, points the wrong way or
joins halves far apart, their cell's connectivity carries your error into every analysis, and the person who knows
that cell best never looked at it.

## What the script lists

It takes the structure links whose last editor is you and that were made on or after a day you choose. For each
link it finds the cell each half belongs to, and lists the link when at least one of the two cells is mostly someone
else's:

| Column | Means |
| --- | --- |
| `source`, `target` | The two halves, with their type, linked in the link's direction. |
| `cell` | The cell the half belongs to, and its label. |
| `sections` | The lowest and highest section the half is on. |
| `your share` | Of the cell's own locations, the share whose **Last Editor** is you. Under 50 % lists the link. |
| `claimed` | Another annotator's `In Progress`, `Check`, `Needs Work` or `Done` tag is on the cell. Such a cell is listed whatever your share. |
| `apart` | Section numbers between the two halves; 0 when they share a section. |
| `SAME CELL` | Both halves belong to one cell. |
| `go to` | A location of the source half, on its lowest section. |

One row per listed link goes to `my-links.csv`, with an empty `outcome` column to fill in.

**Last editor** is the last person who saved the link. **Flip Direction** and **Bidirectional** in Viking delete a
link and draw it again, so a link you only flipped counts as one you made that day. A link you made and someone
else flipped since is theirs, and is not listed.

Your user name is used only in the questions to the server. The script does not print it, write it to the file, or
show whose tag is on a cell, so you can share the output.

## 1. Run it

The script reads the volume's public {term}`OData` service. It needs no Viking, and it changes nothing.

1. Make a folder and open a terminal in it. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Download {download}`review_my_links.py <../../media/scripts/review_my_links.py>` into the folder.
3. See its options:

   % check: run
   ```console
   python review_my_links.py --help
   ```

4. Run it with your user name exactly as Viking shows it under **Last Editor** on a location you placed:

   % check: skip needs the reader's own user name
   ```console
   python review_my_links.py --user "your user name"
   ```

   It looks back seven days. For another start, add `--since 2026-12-01`. For another volume, add `--odata` with
   the volume's OData address: the default, `https://websvc.codepharm.net/RC1/OData`, with `RC1` changed to the
   volume's name.

A week of links takes a few seconds.

Example on RC1 for one annotator's last week, checked 2026-12-07 (32 links made, 3 listed):

```text
structure links you made since 2026-11-30: 32
links that touch a cell mostly traced by someone else, or claimed by someone else: 3

2026-12-04  Conventional 172879 -> Postsynapse 208032
    source: cell 171168 AC               sections 174-178   your share   1%
    target: cell 13858 GC OFF           sections 175-178   your share  72%
    apart: 0 sections; go to location 1581288
2026-12-04  Ribbon Synapse 91286 -> Glial Adjacency 208042
    source: cell 91280 CB               sections 126       your share   0%
    target: cell 208041 MC               sections 125-126   your share 100%
    apart: 0 sections; go to location 1030651
...
```

The first link runs from a cell labelled `AC` that someone else traced (1 % of its locations are the annotator's)
onto a cell the annotator traced. The type names are RC1's; your volume's are in
[Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md).

% check: odata Structures(172879)?$select=ID,ParentID
```json
{"ID": 172879, "ParentID": 171168}
```

## 2. Check each link in Viking

Work down `my-links.csv`. For each row, press **F12**, enter the `go to` location, and look at the two halves:

| Check | What is right | If it is wrong |
| --- | --- | --- |
| The half on the other cell belongs to that cell, on every section | It lies on the other cell's profile, against the membrane your half faces | Delete the link and link the right half ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Fix mistakes") |
| The direction | From the presynaptic half to the postsynaptic one; two-way for a gap junction | [Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md) |
| `apart` | 0 or 1: the halves face each other on the same or neighbouring sections | [Check that linked halves sit on sections near each other](check-that-linked-halves-sit-on-sections-near-each-other.md) |
| `SAME CELL` | Rare: a self-contact, or two branches of one cell | [Find synapse halves linked to their own cell](find-synapse-halves-linked-to-their-own-cell.md) |

Write what you did in the `outcome` column.

## 3. Tell the other annotator

A link you added to someone else's cell changes their cell's partners. Tell them, whether or not you fixed anything:

- If the cell is `claimed`, they are working on it now. Ask before you change their half
  ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md),
  "Ask, or leave a note").
- Give them the link's two half numbers and the `go to` location, so they can check the half on their cell.
- If you are not sure of the partner, tag the half on your side **Questionable** with a note
  ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)) rather than leaving
  the link as if it were certain.

How a team keeps out of each other's way is in [Work alongside other annotators](work-alongside-other-annotators.md).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `structure links you made since ...: 0` | No link has you as its last editor since that day, or the user name doesn't match | Check the name against **Last Editor** on a location you placed; spaces and capitals count. Try an earlier `--since`. |
| A link you remember making is missing | Someone flipped it or made it two-way since, so they are its last editor; or both cells are mostly yours | Look at the link in Viking. |
| `your share 0%` on a cell you traced | The cell's locations were last changed by someone else, for example a reviewer who moved or tagged them | The share counts the last change, not who placed it. |
| `the OData service answered HTTP 404 to a StructureLinks query (404: check the volume name in --odata)` | A wrong volume name in `--odata` | Use the volume's name exactly as in its OData address. |
| `ValueError: Invalid isoformat string: '2026/12/01'` | A date in `--since` written another way | Write it as `YYYY-MM-DD`. |
| `no answer from the OData service to a ... query (...); try again later` | The service is down or your network is off | Try again later. |
