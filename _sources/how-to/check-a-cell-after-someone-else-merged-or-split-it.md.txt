---
page-kind: how-to
sources:
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (MergeStructures, DBVersion 66 and 87: locations, children and structure links move, a link between the two is deleted, notes appended between BEGIN/END MERGE FROM, merged structure deleted; SplitStructure, DBVersion 67: new structure copies TypeID, Notes, Verified, Tags, Confidence, ParentID, Created, Label, Username, LastModified; children placed by AVG(Z) of their locations, a bigint so truncated, and STDistance on that one section; DBVersion 107: split drops Done and In Progress from the new structure; DBVersion 108: nearest location in 3D, tie to the kept structure)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_update trigger sets LastModified on every update; Z is bigint)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (Structure_LastModified trigger)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (Merge, SplitAtLocationLink: the client that made the change refreshes its own copy)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID; Enter continues only from it)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Username set only when shape, type, radius, width, tags or end marks change)"
  - "connectomes-docs:source/how-to/split-or-merge-a-cell.md (how a reviewer splits and merges; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(13858) and 197556 share Created 2010-11-05T20:49:46.58Z; Structures(168) notes name 89165, 92738, 125596, each answers 404; 464 cells share one Created time from the 2009 import; script run 2026-12-07)"
---

# Check a cell after someone else merged or split it

What a {term}`merge` or {term}`split` done by someone else changes on a cell you trace, and how to check the cell
before you go on.

A reviewer splits a cell that was traced into a neighbour, and merges two numbers that are one cell
([Fix a cell traced into its neighbour, or join two pieces of one cell](split-or-merge-a-cell.md)). Both rewrite
which structure owns your {term}`location`s and {term}`child structure`s, and neither leaves a record of who did it or
when. Most of the result is right, but some parts need a person: the label and tags, the synapses near the cut, and
the links. A synapse left on the wrong part is counted as a contact of the wrong cell in every network export.

## What a merge changes

The kept number takes everything from the merged one:

| Part | After the merge |
| --- | --- |
| The merged number | Deleted and never reused. **F11** answers **Structure not found**; old exports and papers that name it no longer resolve. |
| Locations and {term}`location link`s | Moved to the kept number. Their **Last Editor** is unchanged; their `LastModified` becomes the time of the merge. |
| Child structures | Moved to the kept number, each with its links. |
| {term}`Structure link`s | Partner links move to the kept number. A link directly between the two numbers is deleted. |
| Label, tags, confidence | The merged number's are dropped, including an `In Progress` tag that claimed it. |
| Notes | The merged number's notes are added to the kept cell's notes between `*****BEGIN MERGE FROM {ID}*****` and `*****END MERGE FROM {ID}*****`. |
| Pieces | Not joined: the two parts are two pieces of one cell until someone links them. |

A synapse or gap junction that joined the two numbers now has both halves on one cell. Viking still draws it, but
it says the cell contacts itself.

## What a split changes

The part on the **Keep ID** side keeps the number; the other side becomes a new structure:

| Part | After the split |
| --- | --- |
| The new structure | A copy of the cell's record: label, tags, notes, confidence, and even its `Created` and `LastModified` times. Status tags such as `Done` and `In Progress` are copied too, until the volume's database has DBVersion 107, which drops those two from the new part. No note records the split. |
| Locations | Those beyond the cut move to the new number. **Last Editor** is unchanged; `LastModified` becomes the time of the split. |
| The cut | The location link at the cut is deleted, so each part ends there with an unmarked end (an orange number). |
| Child structures | Placed by distance, see below. Each keeps its own structure links. |
| Structure links of the cell itself | Stay with the kept number. |

How a split places each child structure today: Viking's database takes the child's average section (the mean of
the sections its locations are on, rounded down to a whole section) and measures, on that one section only, the
distance from the child to the nearest location of each part. The child goes to the nearer part. If neither part
has a location on that section, the child stays with the kept number, however far away it is. So a synapse half
annotated on two sections is judged on the lower one, and one beside a skipped section can stay on the wrong part.

Check the children on both parts after every split.

## Who did it, and when

No record says. **Last Editor** on the moved locations stays the person who drew them, and their `LastModified`
time is overwritten by the next volume position refresh, which rewrites `LastModified` on every location it touches
([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)). A remap of a section, in contrast, makes
the operator the **Last Editor** of each location it moves, so a name you don't know on many locations of one section
is a remap, not a merge or split
([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).
Ask in the cell's notes, or ask whoever reviews the volume. With Review rights,
[the review feed](watch-others-edits-with-the-review-feed.md) shows changes as they happen.

## 1. Load the change

If Viking was open on the volume while the change was made, close Viking and open the volume again, so every
section shows the new numbers.

## 2. List what changed on your cells

This script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing. For each cell it prints the label, tags and number of pieces, the numbers merged into it (from its notes),
and any structure split from it. For each split it lists the child structures that sit nearer the other part than
their own, and the links between the parts.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cells` to your cells, or set it to `[]` and `me` to your user name
   exactly as Viking shows it under **Last Editor**. Put numbers you used to trace under in `old_numbers` to see
   whether they still exist. For another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import re
   import requests
   from collections import Counter

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [13858]     # your cells; or [] to find them by `me`
   old_numbers = []    # numbers you traced under before, to see whether they still exist
   min_mine = 5        # a cell counts as yours when you last saved at least this many of its locations
   margin = 50         # report a child that is this many pixels nearer the other part than its own

   def get(path, **params):
       r = requests.get(f"{odata}/{path}", params=params, timeout=300)
       return r.json() if r.status_code == 200 else None

   def fetch(url, params=None):
       """One GET. On an error, say so without the URL: the query can hold your user name."""
       try:
           r = requests.get(url, params=params, timeout=300)
           r.raise_for_status()
           return r.json()
       except requests.RequestException as e:
           why = f"HTTP {e.response.status_code}" if e.response is not None else type(e).__name__
           raise RuntimeError(f"OData query failed ({why}); check odata and me, or try again later") from None

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = fetch(url, params)
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   scale = get("Scale()")
   section_px = scale["Z"]["Value"] / scale["X"]["Value"]  # one section's thickness in volume pixels
   types = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   for n in old_numbers:
       found = get(f"Structures({n})", **{"$select": "ID"})
       print(f"{n}: {'exists' if found else 'gone (deleted, or merged into another number)'}")

   if not cells:
       mine = get_all("Locations", **{"$filter": f"Username eq '{me}'",
                                     "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}\n")

   def tag_names(tags):
       return re.findall(r'Attrib Name="([^"]+)"', tags or "")

   def pieces(c):
       """The cell's locations, and its pieces: groups of locations joined by location links."""
       locs = get_all(f"Structures({c})/Locations", **{"$select": "ID,VolumeX,VolumeY,Z,Radius"})
       group = {l["ID"]: l["ID"] for l in locs}
       def root(i):
           while group[i] != i:
               group[i] = group[group[i]]
               i = group[i]
           return i
       for e in get_all(f"Structures({c})/LocationLinks", **{"$select": "A,B"}):
           if e["A"] in group and e["B"] in group:
               group[root(e["A"])] = root(e["B"])
       found = {}
       for i in group:
           found.setdefault(root(i), []).append(i)
       return locs, sorted(found.values(), key=len, reverse=True)

   def check_split(parts, locs_by_part):
       """Children of the parts that sit nearer another part than their own, and links between the parts."""
       by_z, owner = {}, {}
       for p, locs in locs_by_part.items():
           for l in locs:
               by_z.setdefault(l["Z"], []).append(l)
               owner[l["ID"]] = p
       ids = ",".join(map(str, parts))
       children = get_all("Structures", **{"$filter": f"ParentID in ({ids})", "$select": "ID,TypeID,ParentID",
                                            "$expand": "Locations($select=ID,VolumeX,VolumeY,Z)"})
       for ch in children:
           best = {}
           for cl in ch["Locations"]:
               for dz in range(-3, 4):
                   for l in by_z.get(cl["Z"] + dz, []):
                       xy = max(0, ((l["VolumeX"] - cl["VolumeX"]) ** 2
                                    + (l["VolumeY"] - cl["VolumeY"]) ** 2) ** 0.5 - l["Radius"])
                       d = (xy ** 2 + (dz * section_px) ** 2) ** 0.5
                       p = owner[l["ID"]]
                       best[p] = min(best.get(p, d), d)
           own = best.get(ch["ParentID"], float("inf"))
           near = min(best, key=best.get) if best else None
           if near is not None and near != ch["ParentID"] and best[near] + margin < own:
               own_text = f"{own:.0f} px" if own < float("inf") else "none within 3 sections"
               print(f"    {types.get(ch['TypeID'], ch['TypeID'])} {ch['ID']} is on {ch['ParentID']} ({own_text}) "
                     f"but nearer {near} ({best[near]:.0f} px); go to location {ch['Locations'][0]['ID']}")
       for k in get_all("StructureLinks", **{
               "$filter": f"Source/ParentID in ({ids}) and Target/ParentID in ({ids})",
               "$expand": "Source($select=TypeID,ParentID),Target($select=TypeID,ParentID)"}):
           s, t = k["Source"], k["Target"]
           print(f"    link between the parts: {types.get(s['TypeID'])} {k['SourceID']} ({s['ParentID']}) -> "
                 f"{types.get(t['TypeID'])} {k['TargetID']} ({t['ParentID']})")
       print(f"    children checked: {len(children)}")

   for c in cells:
       rec = get(f"Structures({c})", **{"$select": "ID,TypeID,Label,Tags,Notes,Created"})
       if rec is None:
           print(f"{c}: gone (deleted, or merged into another number)")
           continue
       locs, found = pieces(c)
       print(f"{c}: label {rec['Label']!r}, tags {tag_names(rec['Tags'])}, "
             f"{len(locs)} locations in {len(found)} piece(s)")

       merged = sorted(set(re.findall(r"BEGIN MERGE FROM (\d+)", rec["Notes"] or "")), key=int)
       if merged:
           print(f"  merged into it (from its notes): {', '.join(merged)}")

       # A split gives the new part a copy of the cell's record, Created time included
       twins = get_all("Structures", **{
           "$filter": f"Created eq {rec['Created']} and TypeID eq {rec['TypeID']} and ID ne {c}",
           "$select": "ID,Label,Tags"})
       if len(twins) > 5:
           continue  # many structures share this time: an early bulk import, not a split
       for t in twins:
           print(f"  split: {t['ID']} has the same Created time; label {t['Label']!r}, "
                 f"tags {tag_names(t['Tags'])}")
       if twins:
           parts = [c] + [t["ID"] for t in twins]
           check_split(parts, {c: locs, **{t["ID"]: pieces(t["ID"])[0] for t in twins}})
   ```

Example on RC1, checked 2026-12-07: cell 13858 ("GC OFF", an OFF ganglion cell) was split in 2026, and 197556 is the
part split off:

```text
cells: 1

13858: label 'GC OFF', tags ['AGB', 'Y', 'Soma'], 1829 locations in 8 piece(s)
  split: 197556 has the same Created time; label 'GC OFF', tags ['AGB', 'Y', 'Soma']
    children checked: 121
```

With `cells = [168]` and `old_numbers = [92738]`:

```text
92738: gone (deleted, or merged into another number)
cells: 1

168: label 'CBb3n', tags ['<initials>', 'Soma'], 1412 locations in 5 piece(s)
  merged into it (from its notes): 89165, 92738, 125596
```

### Read the output

- **piece(s)**: groups of locations joined by location links. A traced cell is one piece. More pieces after a merge
  are the parts nobody has linked yet; after a split, a piece can be a stretch whose only link was the one cut.
- **merged into it**: read from the `BEGIN MERGE FROM` lines in the notes. A merge always writes one when the merged
  number had notes; with no notes it writes nothing, so a merge can be missing from this list.
- **split**: a structure of the same type with exactly the same `Created` time, which a split copies. Its label and
  tags are the copies the split made; check them in step 3. The script skips this check when many structures share
  the time, as the cells loaded into RC1 in 2009 do.
- **is on ... but nearer ...**: a child structure that sits clearly nearer the other part (by more than `margin`
  volume pixels, edge to edge, up to 3 sections away). It may be on the wrong cell. Halves near the cut sit close to
  both parts; look before you move anything.
- **link between the parts**: a structure link that joins the two parts. Between the halves of a real synapse or gap
  junction it is right; otherwise one half is on the wrong part.

## 3. Check the cell in Viking

1. Go to the cell (**F11**, its number; [Find a cell](find-a-cell.md)). A jump clears the location Viking links new
   locations from, so **Enter** places nothing until you click a location of the cell
   ([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), step 5).
2. Right double-click a location, **Properties**. Read the label, tags and notes.
   - After a split, both parts carry the same label, tags and notes. Correct the part that is not your cell, or ask
     whoever made the split to: its label, its status tags (`Done`, `In Progress`), and notes that describe the other
     cell ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
   - After a merge, read the `MERGE FROM` block. The merged number's label and tags are gone; if you were tracing it,
     put your `In Progress` tag back on the kept cell
     ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)).
3. **Child Structures** tab, on each part: every synapse, gap junction and other child must lie on that cell's
   membrane. Step through the rows the script listed first. Move one on the wrong part with right double-click,
   **Change Parent...**, then click the right cell.
4. Go to the cut. Each part has an orange number there: an end with no mark. Your cell's process goes on past the
   cut into the right profile; trace it from there, or mark the end
   ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
5. After a merge, link the pieces: go to where they meet and link a location of one to the nearest location of the
   other on the next section ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link
   locations").
6. Check the links: run the link script in
   [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) on the cell. A merge that joined
   two partners shows as `both on one cell`.
7. Write in the cell's notes what you found and fixed, so the next person knows the cell was checked.

Fixing the parent of a child structure and the links needs Annotate rights. Undoing the split or merge itself needs
Review rights ([Fix a cell traced into its neighbour, or join two pieces of one cell](split-or-merge-a-cell.md),
"Undo a split or a merge").

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Structure not found**, "There is no structure #{number} in this volume" after **F11** | The number was merged into another, or deleted. | Look for it in the notes of the cell it joined (`BEGIN MERGE FROM {number}`), or go to one of your locations by number (**F12**) and read its structure. |
| Part of your cell carries a new number | It was split off. | Step 3. If it is your cell's own process, ask a reviewer to merge it back. |
| Two cells show the same label and the same `Done` tag | A split copies the record, status tags included. | Correct the part that is not that cell (step 3, item 2). |
| A synapse half sits on one part but lies on the other part's membrane | Today's split rule judged it on one section only. | **Change Parent...** (step 3, item 3). |
| The script prints `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else. | Copy the name from **Last Editor**, or set `cells` by hand. |
| The script lists no split for a cell you know was split | The other part was merged or deleted since, or many structures share the `Created` time. | Set `cells` to both numbers and compare them in Viking. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)`, `KeyError: 'value'` or `TypeError: 'NoneType'` | The OData service answered with an error, for example a wrong volume name. | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error. |
