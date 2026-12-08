---
page-kind: how-to
sources:
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (MergeStructures: locations and their links move to the kept structure; no location link is made between the two parts)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget: same structure, different section, not linked yet)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (FindBestLinkCandidate: the section on screen, then the adjacent sections drawn)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (adjacent annotations from ReferenceSectionAbove and ReferenceSectionBelow; GoToLocation clears LastEditedAnnotationID)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/PropertyPages/SectionGeneralPageView.xaml.cs (Reference Above, Reference Below)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete)"
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (the pieces count; linked)"
  - "connectomes-docs:source/how-to/check-a-cell-after-someone-else-merged-or-split-it.md (what a merge changes; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(168) and (13858): Notes, Locations, LocationLinks; script run 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale: volume positions stale, mosaic X, Y correct)"
---

# Link the pieces a merge left apart

A read-only script that finds the pieces of each of your cells that no {term}`location link` joins, proposes the
shortest links that would join them, and how to make each link in Viking.

A {term}`merge` moves every location of one structure number onto another, but it links nothing: the two parts stay
two pieces of one cell until someone links them
([Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md)). A
missed link while tracing, or a branch started on its own, leaves a piece the same way. The cell's count of
synapses is right, but its {term}`skeleton` is not: an SWC export, a distance along the cable and a synapse density
leave out every piece but the largest ([Get a cell's skeleton](get-a-cell-skeleton.md)).

The review script in [Review a finished cell](review-a-finished-cell.md) counts the pieces of one cell. This page
checks all your cells, and for each piece says where to link it.

## What the script does

1. **Pieces.** It groups each cell's locations by their location links. The largest group is piece 1.
2. **Nearest pairs.** For every two pieces, it finds the two locations, one in each, that lie nearest each other
   on different sections, up to `max_sections` apart. The distance is from circle edge to circle edge, in µm, with
   the section thickness counted across sections. A link needs two different sections, so two locations on one
   section are never proposed.
3. **Shortest links.** It picks the fewest, shortest of these pairs that join every piece into one (a minimum
   spanning tree). For each it says whether the two sections are neighbours in the volume, or which existing
   sections lie between them. Locations with one link or none are marked `(an end)`: Viking draws their number in
   orange.
4. **Traced twice.** Where two pieces both have a location over the same spot of one section, it reports an overlap:
   that stretch of the cell was traced under both numbers before the merge.

## Run the script

It reads the volume's public {term}`OData` service and the volume's section list. It needs no account and no
Viking, and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cells` to your cells, or set it to `[]` and `me` to your user name
   exactly as Viking shows it under **Last Editor**. For another volume, change `RC1` in `odata`, and `volume_xml` to
   the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import re
   import requests
   from collections import Counter

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [168, 13858]  # your cells; or [] to find them by `me`
   min_mine = 5          # a cell counts as yours when you last saved at least this many of its locations
   max_sections = 10     # look for the nearest pair of locations up to this many sections apart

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

   scale = requests.get(f"{odata}/Scale()", timeout=60).json()
   um = scale["X"]["Value"] / 1000                         # µm per volume pixel
   section_px = scale["Z"]["Value"] / scale["X"]["Value"]  # one section's thickness in volume pixels
   present = {int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)}

   def gap(a, b):
       """Edge-to-edge distance between two locations' circles, in volume pixels, in 3D. On one section it uses the
       mosaic positions (X, Y), which are always current; across sections only the volume positions share a frame."""
       x, y = ("X", "Y") if a["Z"] == b["Z"] else ("VolumeX", "VolumeY")
       xy = ((a[x] - b[x]) ** 2 + (a[y] - b[y]) ** 2) ** 0.5 - a["Radius"] - b["Radius"]
       dz = (a["Z"] - b["Z"]) * section_px
       return (max(xy, 0) ** 2 + dz ** 2) ** 0.5

   if not cells:
       mine = get_all("Locations", **{"$filter": f"Username eq '{me}'",
                                     "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}")

   for cell in cells:
       record = requests.get(f"{odata}/Structures({cell})", params={"$select": "Notes"}, timeout=60).json()
       locs = {l["ID"]: l for l in get_all(f"Structures({cell})/Locations",
                                           **{"$select": "ID,Z,X,Y,VolumeX,VolumeY,Radius"})}

       # 1. Pieces: groups of locations joined by location links
       group = {i: i for i in locs}
       def root(i):
           while group[i] != i:
               group[i] = group[group[i]]
               i = group[i]
           return i
       links = Counter()
       for e in get_all(f"Structures({cell})/LocationLinks", **{"$select": "A,B"}):
           if e["A"] in locs and e["B"] in locs:
               group[root(e["A"])] = root(e["B"])
               links[e["A"]] += 1
               links[e["B"]] += 1
       pieces = {}
       for i in locs:
           pieces.setdefault(root(i), []).append(i)
       pieces = sorted(pieces.values(), key=len, reverse=True)
       piece_of = {i: n for n, p in enumerate(pieces) for i in p}
       merged = sorted(set(re.findall(r"BEGIN MERGE FROM (\d+)", record["Notes"] or "")), key=int)
       print(f"\ncell {cell}: {len(locs)} locations in {len(pieces)} piece(s)"
             + (f"; merged into it: {', '.join(merged)}" if merged else ""))
       if len(pieces) == 1:
           continue
       for n, p in enumerate(pieces):
           zs = [locs[i]["Z"] for i in p]
           print(f"  piece {n + 1}: {len(p)} locations, sections {min(zs):g} to {max(zs):g}")

       # 2. The nearest pair of locations on different sections between each two pieces; 4. overlaps
       by_z = {}
       for l in locs.values():
           by_z.setdefault(l["Z"], []).append(l)
       best, overlap = {}, Counter()
       for a in locs.values():
           for dz in range(0, max_sections + 1):
               for b in by_z.get(a["Z"] + dz, []):
                   pa, pb = piece_of[a["ID"]], piece_of[b["ID"]]
                   if pa == pb:
                       continue
                   pair = (min(pa, pb), max(pa, pb))
                   if dz == 0:
                       if a["ID"] < b["ID"] and gap(a, b) == 0:
                           overlap[pair] += 1  # both pieces have a location over the same spot of one section
                       continue
                   d = gap(a, b)
                   if pair not in best or d < best[pair][0]:
                       best[pair] = (d, a, b) if pa < pb else (d, b, a)

       # 3. The shortest set of new links that joins every piece (a minimum spanning tree over the pieces)
       joined = list(range(len(pieces)))
       def top(n):
           while joined[n] != n:
               n = joined[n]
           return n
       print("  links to add, shortest first:")
       for pair, (d, a, b) in sorted(best.items(), key=lambda kv: kv[1][0]):
           if top(pair[0]) == top(pair[1]):
               continue
           joined[top(pair[0])] = top(pair[1])
           low, high = sorted((int(a["Z"]), int(b["Z"])))
           between = [z for z in range(low + 1, high) if z in present]
           end = {i: " (an end)" if links[i] <= 1 else "" for i in (a["ID"], b["ID"])}
           print(f"    piece {pair[0] + 1} to piece {pair[1] + 1}: location {a['ID']}{end[a['ID']]} on section {a['Z']:g}"
                 f" to location {b['ID']}{end[b['ID']]} on section {b['Z']:g}, {d * um:.1f} µm apart; "
                 + (f"sections between: {', '.join(map(str, between))}" if between else "neighbouring sections"))
       for n in range(1, len(pieces)):
           if top(n) != top(0):
               print(f"    piece {n + 1}: no location of another piece within {max_sections} sections")
       for (pa, pb), k in sorted(overlap.items()):
           print(f"  piece {pa + 1} and piece {pb + 1} overlap on {k} location pair(s): traced twice there")
   ```

It takes a few seconds for a few cells.

Example on RC1 with `cells = [168, 13858]`, checked 2026-12-07. Cell 168 had three numbers merged into it; the
start of the output:

```text
cells: 2

cell 168: 1412 locations in 5 piece(s); merged into it: 89165, 92738, 125596
  piece 1: 1286 locations, sections 1 to 293
  piece 2: 65 locations, sections 247 to 293
  piece 3: 39 locations, sections 240 to 266
  piece 4: 15 locations, sections 242 to 256
  piece 5: 7 locations, sections 246 to 252
  links to add, shortest first:
    piece 1 to piece 3: location 1041632 (an end) on section 239 to location 523820 (an end) on section 240, 0.1 µm apart; neighbouring sections
    piece 3 to piece 5: location 523839 (an end) on section 254 to location 523836 (an end) on section 252, 0.1 µm apart; sections between: 253
    piece 1 to piece 2: location 2668 on section 277 to location 1268864 (an end) on section 275, 0.4 µm apart; neighbouring sections
    piece 1 to piece 4: location 1042084 (an end) on section 256 to location 1029841 on section 249, 1.0 µm apart; sections between: 250, 251, 252, 253, 254, 255
```

### Read the output

- **piece(s)**: a finished cell is one piece. `merged into it` lists the numbers named in the cell's notes by a
  merge; a merge of a structure with no notes leaves no such line.
- **links to add**: one line per link, enough to join every piece. Each names the two locations to link, their
  sections, how far apart they are, and what lies between.
  - `neighbouring sections`: no section of the volume lies between them (276 is missing in RC1, so 275 and 277 are
    neighbours). Link them directly.
  - `sections between: ...`: sections the volume has lie between the two. Look at those first.
  - `(an end)` on both: the usual sign of a missed link, two loose ends facing each other.
- **no location of another piece within ... sections**: the piece is far from the rest of the cell in Z. It may be
  a fragment of another cell (below).
- **overlap ... traced twice there**: both pieces cover the same profile on some sections.

Distances between two sections come from the stored volume positions, the only positions that put two sections in
one frame. Where a volume's positions are out of date, a distance can be off by a few µm and a different pair can
come out nearest; on RC1 they are stale at the moment
({ref}`RC1 volume positions <rc1-volume-positions-stale>`), so read each distance as a guide and judge the link in
the tissue. The overlap check compares locations on one section with their mosaic positions, which are always
current.

The links are proposals by distance. Two pieces can run side by side as two branches of the cell and still be
nearest somewhere in the middle; link where the process really continues, usually at an end.

## Make each link in Viking

1. Press **F12**, type the first location number and press **Enter**. Viking centres on it.
2. Look at the proposal in the tissue. Step with **+** and **-** across the sections between, if any.
3. Link, depending on what you see:

   | What you see | What to do |
   | --- | --- |
   | `neighbouring sections`, and both locations are on one process | Link them: drag from the location's link ring to the other location's arrow, with Pen Mode off ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"). |
   | `sections between`, and the process is visible on them | Trace the cell across those sections from one end, then link the last new location to the other end. |
   | `sections between`, and they are damaged or blank there | Set **Reference Above** or **Reference Below** of the section on screen to the other location's section, link, and set it back ([Make one section look different](make-one-section-look-different.md), "Choose which sections count as above and below"). |
   | The pieces overlap: the same stretch traced twice | Keep one trace. Delete the other piece's locations on that stretch (right double-click, **Delete**), then link what is left. Check first that no synapse was drawn only against the locations you delete. |
   | The piece is on another cell, not this one | The merge or the tracing joined two cells. Write it in the cell's notes and ask a reviewer to split it off ([Fix a cell traced into its neighbour, or join two pieces of one cell](split-or-merge-a-cell.md)). |
   | You can't tell | Write the location numbers and your doubt in the cell's notes. |

4. Run the script again. Each link you made joins two pieces, so the count drops and the next proposal changes.

Viking links only two locations of the same structure on different sections that are not linked yet, and only to a
location it draws as adjacent (the faint circles with arrows from the section above and below). After the jump with
**F12**, **Enter** places nothing until you click a location: the jump clears the location Viking continues from.

Linking needs Annotate rights. Locations another annotator traced are theirs to delete unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The drag does not snap to the other location, or the line is red | The other location is not on an adjacent section, is of another structure, or is already linked to this one. | Check both numbers belong to the cell, and that the other section is the one above or below (row 3 of the table). |
| `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else (a reviewer, or an operator's remap, which makes the operator the **Last Editor**). | Copy the name from **Last Editor**, or set `cells` by hand. |
| The pieces count did not drop after you linked | The link was not saved, or the script read the volume first. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)`, `KeyError: 'value'` or `KeyError: 'Notes'` | The OData service answered with an error, for example a wrong volume name or cell number, or a user name with a `'` in it. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error; write a `'` in `me` as `''`. |
| Every section is listed as `sections between` | `volume_xml` is another volume's, or did not load. | Set it to the address under **Selected URL:** for this volume. |
| You want to know when the merge happened | No record says; `LastModified` on the moved locations is rewritten by every volume position refresh. | [Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md), "Who did it, and when". |
