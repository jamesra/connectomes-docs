---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location, Backspace returns to it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget: same structure, different section, not linked yet)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (F2 Toggle Soma Tag, a structure tag; Shift+Q Toggle Questionable Tag, a location tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/MergeStructures.sql (a merge moves locations and makes no location link)"
  - "connectomes-docs:source/how-to/link-the-pieces-a-merge-left-apart.md (large pieces and the shortest links between them; linked, not repeated)"
  - "connectomes-docs:source/how-to/trace-a-cell-and-its-connections.md (Link locations; Fix mistakes)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations of cells with no LocationLinksA and no LocationLinksB, by Z; Locations grouped by ParentID with $apply; Structures(4570), (8720), (13858) Locations with links; Locations by Z, X and Y with MosaicShape, VolumeX, VolumeY and Radius; script run 2026-12-07 on three cells, on sections 240-255 and on the whole volume)"
---

(find-location-islands)=
# Find unlinked location islands inside a cell

A read-only script that finds the locations of a cell that no {term}`location link` joins to the rest of it, says
what lies next to each, and how to link or delete them in Viking.

An {term}`island` is one {term}`location`, or a few, that belongs to a cell but is linked to none of the cell's other
locations. It can come from a link deleted and not remade, a circle placed a second time over a profile that already
had one, or a fragment of one location merged into the cell (a {term}`merge` moves locations and links nothing). The
cell's synapse counts don't change, but its {term}`skeleton` does: an SWC export, a length along the cable and a
synapse density leave the island out, and an island drawn over a profile the cell already has counts that profile
twice in any measure of area or volume.

[Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md) joins the large pieces of a cell. This
page is for the small ones: it searches a whole volume for them, tells a stray or doubled location from a missed
link, and covers deleting as well as linking.

## What the script does

1. **Find the islands.** With `cells` set, it groups each cell's locations by their links and takes every group of
   up to `max_island` locations apart from the largest one. With `cells = []`, it asks the volume for every location
   of a cell that has no link at all, on `sections` or on the whole volume, and leaves out cells that have only that
   one location (those are {term}`fragment`s:
   [Find fragments to merge across a volume](find-fragments-to-merge-across-a-volume.md)).
2. **Same spot.** On the island's own section, it compares the island with the cell's other locations, as real
   outlines and circles in {term}`mosaic space`. If one covers at least `min_overlap` (half) of the smaller, the
   profile was traced twice.
3. **Another cell.** On the same section, it looks for another cell's location over the island the same way.
4. **Nearest.** On the `reach` sections above and below, it finds the cell's nearest location: the fewest sections
   away first, then the shortest distance edge to edge, as circles in {term}`volume space`.

## 1. Run the script

It reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes nothing.

1. Install the two packages it needs (`shapely` measures the shapes):

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` in the folder where you want the list, and paste the script. Set `cells` to your cells, or to `[]`
   to search the volume; then `sections` sets the part of the volume, or `None` for all of it. For another volume,
   change `RC1` in `odata` and set `cell_types` to the numbers of the types that are cells there
   ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

   % check: run
   ```python
   import csv
   import requests
   from shapely import wkt
   from shapely.geometry import Point

   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = [4570, 8720, 13858]  # your cells; or [] to search the volume for lone locations
   sections = range(240, 256)   # with cells = []: only lone locations on these sections; None for the whole volume
   cell_types = [1]             # the structure types that are cells on your volume (RC1: 1, Cell)
   max_island = 3               # a group of this many locations or fewer, apart from the rest of its cell, is an island
   reach = 3                    # sections above and below an island to look for the rest of its cell
   min_overlap = 0.5            # two locations on one section are on the same spot when they share this much of the smaller

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def area(loc):
       """A location's shape on its own section, in mosaic space: its outline, its circle, or its line."""
       text = loc["MosaicShape"]["Geometry"]["WellKnownText"]
       shape = None if text.startswith(("CURVEPOLYGON", "CIRCULARSTRING", "POINT")) else wkt.loads(text).buffer(0)
       if shape is None or shape.is_empty:  # a circle, or a line or outline with no area: the location's circle
           return Point(loc["X"], loc["Y"]).buffer(max(loc["Radius"], 1))  # a point of radius 0 counts as 1 pixel
       return shape

   def overlap(a, b):
       """How much of the smaller of two shapes on one section the other covers, 0 to 1."""
       return a.intersection(b).area / max(min(a.area, b.area), 1e-9)

   def gap_um(a, b):
       """Distance in µm between two locations' circles in volume space, edge to edge, ignoring Z."""
       xy = ((a["VolumeX"] - b["VolumeX"]) ** 2 + (a["VolumeY"] - b["VolumeY"]) ** 2) ** 0.5 - a["Radius"] - b["Radius"]
       return max(xy, 0) * um

   scale = requests.get(f"{odata}/Scale()", timeout=60).json()
   um = scale["X"]["Value"] / 1000  # µm per pixel
   LOC = "ID,ParentID,Z,X,Y,VolumeX,VolumeY,Radius,MosaicShape,Terminal,OffEdge"
   LINKS = "LocationLinksA($select=B),LocationLinksB($select=A)"
   is_cell = "(" + " or ".join(f"Parent/TypeID eq {t}" for t in cell_types) + ")"

   def link_ends(loc):
       return [k["B"] for k in loc["LocationLinksA"]] + [k["A"] for k in loc["LocationLinksB"]]

   # 1. The islands: groups of locations that no location link joins to the rest of their cell
   islands = []  # (cell, [locations])
   if cells:
       for cell in cells:
           locs = {l["ID"]: l for l in get_all(f"Structures({cell})/Locations", **{"$select": LOC, "$expand": LINKS})}
           group = {i: i for i in locs}
           def root(i):
               while group[i] != i:
                   group[i] = group[group[i]]
                   i = group[i]
               return i
           for l in locs.values():
               for j in link_ends(l):
                   if j in locs:
                       group[root(l["ID"])] = root(j)
           pieces = {}
           for i in locs:
               pieces.setdefault(root(i), []).append(locs[i])
           pieces = sorted(pieces.values(), key=len, reverse=True)
           islands += [(cell, p) for p in pieces[1:] if len(p) <= max_island]
   else:
       where = f"{is_cell} and not LocationLinksA/any() and not LocationLinksB/any()"
       if sections is not None:
           where += f" and Z ge {min(sections)} and Z le {max(sections)}"
       lone = get_all("Locations", **{"$filter": where, "$select": LOC, "$expand": LINKS})
       parents = sorted({l["ParentID"] for l in lone})
       size = {}
       for i in range(0, len(parents), 100):  # how many locations each of their cells has
           chunk = ",".join(map(str, parents[i:i + 100]))
           for g in get_all("Locations", **{"$apply": f"filter(ParentID in ({chunk}))/groupby((ParentID),aggregate($count as n))"}):
               size[g["ParentID"]] = g["n"]
       islands = [(l["ParentID"], [l]) for l in lone if size.get(l["ParentID"], 0) > 1]  # not a cell of one location
   island_ids = {l["ID"] for _, island in islands for l in island}
   print(f"islands: {len(islands)} in {len({c for c, _ in islands})} cell(s)")

   # 2. For each island: the rest of its cell nearby, and other cells under it
   rows = []
   for cell, island in sorted(islands, key=lambda ci: (ci[0], min(l["Z"] for l in ci[1]))):
       ids = {l["ID"] for l in island}
       zs = sorted({l["Z"] for l in island})
       rest = [l for l in get_all(f"Structures({cell})/Locations", **{
           "$filter": f"Z ge {zs[0] - reach} and Z le {zs[-1] + reach}", "$select": LOC, "$expand": LINKS})
           if l["ID"] not in ids]
       same, near, others = [], None, set()
       for a in island:
           shape = area(a)
           for b in rest:
               if b["Z"] == a["Z"]:
                   if overlap(area(b), shape) >= min_overlap:
                       same.append(f"{b['ID']}" + (" (another island)" if b["ID"] in island_ids else ""))
               else:
                   d = (abs(b["Z"] - a["Z"]), gap_um(a, b))  # fewest sections away first, then the nearest
                   if near is None or d < near[0]:
                       near = (d, a, b)
           x0, y0, x1, y1 = shape.bounds
           for n in get_all("Locations", **{"$filter": f"Z eq {a['Z']} and {is_cell} and ParentID ne {cell}"
                                                       f" and X gt {x0 - 5000:.0f} and X lt {x1 + 5000:.0f}"
                                                       f" and Y gt {y0 - 5000:.0f} and Y lt {y1 + 5000:.0f}",
                                            "$select": LOC}):
               if overlap(area(n), shape) >= min_overlap:
                   others.add(n["ParentID"])
       if near:
           (dz, d), a, b = near
           note = " (another island)" if b["ID"] in island_ids else " (an end)" if len(link_ends(b)) <= 1 else ""
           nearest = (f"location {b['ID']}{note} on section {b['Z']:g}, {dz} section(s) from {a['ID']}, "
                      + (f"{d:.1f} µm apart" if d >= 0.05 else "circles overlap"))
       rows.append({
           "cell": cell, "island": " ".join(str(l["ID"]) for l in island),
           "sections": " ".join(f"{z:g}" for z in zs),
           "marks": " ".join(sorted({"Off Edge" for l in island if l["OffEdge"]} |
                                    {"Terminal" for l in island if l["Terminal"]} |
                                    {"radius 0" for l in island if not l["Radius"]})),
           "same_spot_as": ", ".join(sorted(set(same))),
           "in_other_cell": " ".join(map(str, sorted(others))),
           "nearest": nearest if near else f"none within {reach} sections",
           "outcome": ""})

   # 3. Print, and write the work list
   for r in rows:
       print(f"\ncell {r['cell']}: island {r['island']} on section(s) {r['sections']}"
             + (f"  {r['marks']}" if r["marks"] else ""))
       if r["same_spot_as"]:
           print(f"  same spot as location {r['same_spot_as']} of the cell: traced twice")
       if r["in_other_cell"]:
           print(f"  lies on cell {r['in_other_cell']}")
       print(f"  nearest other location of the cell: {r['nearest']}")
   with open("islands.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print("\nwork list: islands.csv")
   ```

With a few cells it takes seconds. With `cells = []` it takes about a minute for 16 sections of RC1, and
about ten minutes for the whole volume.

Example on RC1 with `cells = [4570, 8720, 13858]`, checked 2026-12-07:

```text
islands: 7 in 3 cell(s)

cell 4570: island 1365966 on section(s) 252
  same spot as location 1365967 (another island) of the cell: traced twice
  nearest other location of the cell: location 55799 on section 251, 1 section(s) from 1365966, 1.9 µm apart

cell 4570: island 1365967 on section(s) 252
  same spot as location 1365966 (another island) of the cell: traced twice
  nearest other location of the cell: location 55799 on section 251, 1 section(s) from 1365967, 1.9 µm apart

cell 8720: island 286732 on section(s) 238
  nearest other location of the cell: location 787534 on section 239, 1 section(s) from 286732, 23.6 µm apart

cell 8720: island 286736 on section(s) 243
  nearest other location of the cell: location 286737 (another island) on section 244, 1 section(s) from 286736, circles overlap

cell 8720: island 286737 on section(s) 244
  nearest other location of the cell: location 286736 (another island) on section 243, 1 section(s) from 286737, circles overlap

cell 13858: island 272035 on section(s) 114
  nearest other location of the cell: location 272034 (an end) on section 115, 1 section(s) from 272035, 1.6 µm apart

cell 13858: island 1565481 1565482 1565483 on section(s) 132 133 134
  nearest other location of the cell: location 271913 on section 134, 1 section(s) from 1565482, 4.2 µm apart

work list: islands.csv
```

And with `cells = []` on sections 240 to 255 (two of the lines):

```text
islands: 51 in 48 cell(s)

cell 184: island 353836 on section(s) 249
  lies on cell 15796
  nearest other location of the cell: none within 3 sections

cell 286: island 421584 on section(s) 245
  same spot as location 347455 of the cell: traced twice
  nearest other location of the cell: location 347454 on section 246, 1 section(s) from 421584, circles overlap
```

% check: odata Locations(421584)
```json
{"ID": 421584, "ParentID": 286, "Z": 245}
```

### Read the output

| Part of a line | What it tells you | What it usually means |
| --- | --- | --- |
| `island 1565481 1565482 1565483 on section(s) 132 133 134` | The island's locations and sections. Several numbers: they are linked to each other, but not to the rest. | A short stretch traced on its own. |
| `same spot as location ... : traced twice` | On the island's section, the cell already has a location over the same profile. | A doubled circle. The island is usually the one to delete. |
| `(another island)` | The location named is itself an island. | Two loose locations that belong together, or two doubled ones. Settle them together. |
| `lies on cell ...` | Another cell's location covers the island on its section. | The island was placed on the wrong profile, or the two cells are traced through one profile ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)). |
| `nearest ...: 1 section(s) ... circles overlap` | The cell continues right next to the island on the next section. | A missed link. |
| `... 4.2 µm apart`, or several sections away | The cell's nearest location is off to the side or farther in Z. | Another branch of the cell, or a location on the wrong process. Look before you link. |
| `(an end)` | The nearest location has one link or none. | Two loose ends facing each other: the usual sign of a missed link. |
| `none within 3 sections` | No other location of the cell near the island in Z. | A stray location, or a piece of the cell traced from far away. |
| `Off Edge`, `Terminal` | The island carries an end mark. | Someone stopped here on purpose; read the cell's notes. |
| `radius 0` | A location with no size: a point. | Usually a stray click. |

The distance in µm uses volume positions. On RC1 those are stale, by a few µm on some sections
({ref}`RC1 volume positions <rc1-volume-positions-stale>`), so read it as a hint and judge in Viking. `same spot`
and `lies on` use positions on one section, which are not affected.

## 2. Decide each one from the tissue

1. In Viking, press **F12**, type the island's location number and press **Enter**. Viking centres on it.
2. Step with **+** and **-**, one section at a time, to the nearest location the script named and one section
   beyond. Don't use **Shift+Plus**: it skips ten sections.
3. Follow the membrane and the contents
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
   Where another annotation hides the profile, point at it and press **Del**: that hides it for a while and deletes
   nothing; **Insert** over the spot brings it back.
4. Choose:

   | What you see | What to do |
   | --- | --- |
   | The island sits on the cell's process, and the cell continues on the next section | Link it |
   | The island and another of the cell's locations cover the same profile on one section | Delete the island (if the island's shape is the better one, delete the other and link the island in its place) |
   | The island sits on another cell's profile | Delete it, unless that cell is the one traced wrong ([Split or merge a cell](split-or-merge-a-cell.md)) |
   | The island sits in empty space or on a membrane, or is a point of radius 0 | Delete it |
   | The island is a real stretch of the cell, but sections lie between it and the rest | Trace across them, then link |
   | You can't tell | Leave it; tag it **Questionable** and write a note |

## 3. Link or delete

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do.

**Link it.** With Pen Mode off, drag from the island's link ring (between the centre and the edge of the circle) to
the arrow of the cell's location on the section above or below, and release; over a valid target the line snaps and
turns green ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"). Viking
links only two locations of the same structure on different sections, and only to a location it draws on the
adjacent section. If the cell's location is more than one section away, trace across the sections between, from one
side, and link the last new location to the island; for a damaged section between, use **Reference Above** or
**Reference Below** as in
[Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md), "Make each link in Viking". Don't press
**Enter** after **Shift+Plus** to bridge the gap: that makes one link across ten sections.

When the island is the middle of a stretch (both the section above and the section below have the cell), link it on
both sides.

**Delete it.** Right double-click the island's location and choose **Delete**. That removes the location and its
links, and does not relink anything. An island of one location has no links to lose; in an island of several, delete
from the end, or link what is left. Don't use **Del** for this: it only hides.

**Leave it.** Put the mouse on the island and press **Shift+Q** to tag it **Questionable** (a tag on that one
location). Write in the cell's notes the location number and what you saw. The tagged location then shows on
[Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md).

A location someone else placed is theirs to delete unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
Linking and deleting need Annotate rights.

## 4. Check the cell

Run the script again with `cells` set to the cells you fixed. Each island you linked or deleted is gone. For a whole
cell, the pieces count in [Review a finished cell](review-a-finished-cell.md) should be 1.

## Limits

- **With `cells = []`, only single locations with no link are found.** Islands of two or more linked locations need
  `cells` set. Run it on the cells you work on.
- **Islands larger than `max_island` are not listed.** Those are pieces of a cell:
  [Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md).
- **The largest group is taken as the cell.** In a cell that is mostly unlinked, that guess can be wrong; the pieces
  page shows every group.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `islands: 0 in 0 cell(s)` | No islands in the cells or sections given, or `cell_types` is not the volume's cell type. | Check `cell_types` ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name or cell number. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
| `ModuleNotFoundError: No module named 'shapely'` | Step 1 ran in another Python, or not at all. | Run step 1 with the same `python` you start in step 2. |
| The drag does not snap, or the line is red | The other location is not on an adjacent section, is of another structure, or is already linked. | Check both numbers belong to the cell, and step to the section next to the island. |
| The island vanished when you pressed **Del**, but the script still lists it | **Del** only hides an annotation for a while. | Point at the spot and press **Insert**. Delete with right double-click, **Delete**. |
| A `Soma` tag appeared on, or went from, the whole cell | **F2** toggles the **Soma** tag on the cell under the mouse, all of it. | Press **F2** again over the cell. |
| An island you fixed is still listed | The change did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
