---
page-kind: how-to
sources:
  - "connectomes-docs:source/how-to/merge-a-fragment-into-its-cell.md (the checks for one pair, the steps in Viking and the merge; linked, not repeated)"
  - "connectomes-docs:source/how-to/check-whether-unlabelled-partners-are-fragments.md (a fragment spans fewer than 20 sections)"
  - "connectomes-docs:source/how-to/find-two-cells-traced-through-one-profile.md (overlap on one section from mosaic outlines and circles; linked)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/MergeStructures.sql (what a merge moves and deletes)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (F12 and Ctrl+G clear the last edited location, Backspace keeps it; Del hides the annotation under the mouse for a while, Insert brings it back)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations grouped by ParentID with count, first and last Z; Structures of type 1 with Label; Structures grouped by ParentID; Locations by Z with MosaicShape, VolumeX, VolumeY and Radius; script run 2026-12-07 on sections 240-255 and on the whole volume)"
---

(find-fragments-to-merge)=
# Find fragments to merge across a volume

A read-only script that ranks, over a whole volume or a range of sections, the pairs of a {term}`fragment` and the
cell it may belong to, and how to work through the list.

A fragment is a piece of a process traced as its own cell. Until it is merged, every analysis counts it as a cell of
its own, and the real cell misses the fragment's synapses and cable. One fragment at a time is
[Merge a fragment into its cell](merge-a-fragment-into-its-cell.md): it has the checks, the steps in Viking and the
merge. This page finds the candidates for that page, many at once, and puts the likeliest first.

The list is of places to look at, not of merges to make. A wrong merge gives one cell another cell's synapses, and
it can't be undone with **Ctrl+Z**.

## What the script measures

A fragment here is a cell that spans fewer than `max_sections` sections (20, as on
[Check whether unlabelled partners are fragments](check-whether-unlabelled-partners-are-fragments.md)). For each
location of each fragment, the script compares the locations of other cells:

| Measure | How | What it points to |
| --- | --- | --- |
| **one profile on** | On the same section, the fragment's location and the cell's share at least `min_match` (half) of the larger one. Real outlines and circles, in {term}`mosaic space`. | The same stretch of process traced under two numbers. |
| **best match** | On a section up to `reach` (3) above or below, the two locations, as discs of their radius in {term}`volume space`, share at least half of the larger. 1.00 is the same disc. | The fragment's process goes on in the cell's. |

Only the larger of the two (more sections, then more locations) is taken as the cell to keep, as on the merge page.
Pairs come in this order:

1. one profile on most sections first;
2. then a best match on a section past the fragment's first or last one: the fragment's end goes on in the cell;
3. then a best match on a section the fragment already spans. A process that crosses the fragment's path gives this
   too, so these lines carry `CHECK: the match is within the fragment's sections`;
4. within each, the higher match first.

`reach` lets a match bridge a damaged or missing section or two.

## 1. Run the script

It reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes nothing.

1. Install the two packages it needs (`shapely` measures the shapes):

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` in the folder where you want the list, and paste the script. Set `sections` to the part of the
   volume you work on, or to `None` for the whole volume. For another volume, change `RC1` in `odata` and set
   `cell_types` to the numbers of the types that are cells there
   ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

   % check: run
   ```python
   import csv
   import requests
   from shapely import wkt, STRtree
   from shapely.geometry import Point

   odata = "https://websvc.codepharm.net/RC1/OData"
   sections = range(240, 256)  # only fragments with a location on these sections; None for the whole volume
   cell_types = [1]            # the structure types that are cells on your volume (RC1: 1, Cell)
   max_sections = 20           # a cell spanning fewer sections than this is a fragment
   reach = 3                   # sections above and below a fragment's location to compare
   min_match = 0.5             # two locations match when they share at least this much of the larger one
   show = 20                   # pairs to print; every pair goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   is_cell = "(" + " or ".join(f"Parent/TypeID eq {t}" for t in cell_types) + ")"

   # Every cell: how many locations, its first and last section, its label and type, its child structures
   span = {r["ParentID"]: r for r in get_all("Locations", **{
       "$apply": f"filter({is_cell})/groupby((ParentID),aggregate($count as N, Z with min as First, Z with max as Last))"})}
   info = {s["ID"]: s for s in get_all("Structures", **{
       "$filter": " or ".join(f"TypeID eq {t}" for t in cell_types), "$select": "ID,TypeID,Label"})}
   children = {r["ParentID"]: r["N"] for r in get_all("Structures", **{
       "$apply": "filter(ParentID ne null)/groupby((ParentID),aggregate($count as N))"})}

   def size(c):
       """Sections spanned, then locations: the larger of two cells is the one to keep."""
       return (span[c]["Last"] - span[c]["First"] + 1, span[c]["N"], -c)

   fragments = {c for c in span if size(c)[0] < max_sections}
   todo = sorted({z for c in fragments for z in range(span[c]["First"], span[c]["Last"] + 1)
                  if sections is None or z in sections})

   def mosaic_area(loc):
       """A location's area on its own section: its outline, or its circle; None for a line."""
       text = loc["MosaicShape"]["Geometry"]["WellKnownText"]
       if text.startswith(("CURVEPOLYGON", "CIRCULARSTRING", "POINT")):  # circles
           return Point(loc["X"], loc["Y"]).buffer(loc["Radius"])
       shape = wkt.loads(text)
       return shape.buffer(0) if shape.geom_type.endswith("Polygon") else None

   loaded = {}  # section -> its locations, their areas and discs, and a search tree of each

   def section(z):
       if z not in loaded:
           locs = get_all("Locations", **{"$filter": f"Z eq {z} and {is_cell}",
                                          "$select": "ID,ParentID,Z,X,Y,VolumeX,VolumeY,Radius,MosaicShape"})
           areas = [mosaic_area(l) for l in locs]
           has_area = [i for i, a in enumerate(areas) if a is not None]
           discs = [Point(l["VolumeX"], l["VolumeY"]).buffer(l["Radius"]) for l in locs]
           loaded[z] = (locs, areas, has_area, STRtree([areas[i] for i in has_area]), discs, STRtree(discs))
       return loaded[z]

   def match(a, b):
       """The area two shapes share, as a share of the larger: 1 is the same profile."""
       return a.intersection(b).area / max(a.area, b.area)

   pairs = {}  # (fragment, cell) -> sections with one profile, best match on another section
   for z in todo:
       for old in [k for k in loaded if k < z - reach]:
           del loaded[old]
       locs, areas, has_area, area_tree, discs, _ = section(z)
       for i, a in enumerate(locs):
           f = a["ParentID"]
           if f not in fragments:
               continue

           def pair(c):
               if c == f or c not in span or size(c) < size(f):
                   return None
               return pairs.setdefault((f, c), {"profile": set(), "best": (False, False, 0.0)})

           # Same section, mosaic positions: the fragment and the cell cover one profile (traced twice)
           if areas[i] is not None:
               for j in area_tree.query(areas[i], predicate="intersects"):
                   b = locs[has_area[j]]
                   p = pair(b["ParentID"])
                   if p is not None and match(areas[i], areas[has_area[j]]) >= min_match:
                       p["profile"].add(z)
           # Other sections, volume positions: the fragment's profile continues in the cell's
           for dz in range(-reach, reach + 1):
               if dz == 0:
                   continue
               olocs, _, _, _, odiscs, disc_tree = section(z + dz)
               for j in disc_tree.query(discs[i], predicate="intersects"):
                   b = olocs[j]
                   p = pair(b["ParentID"])
                   if p is None:
                       continue
                   m = match(discs[i], odiscs[j])
                   # beyond the fragment's first or last section: the fragment's end continues in the cell
                   beyond = z + dz < span[f]["First"] or z + dz > span[f]["Last"]
                   best = (m >= min_match, beyond, m, -abs(dz), a["ID"], z, b["ID"], z + dz)
                   if best[:4] > p["best"][:4]:
                       p["best"] = best

   pairs = {k: p for k, p in pairs.items() if p["profile"] or p["best"][0]}
   candidates = {}
   for f, c in pairs:
       candidates[f] = candidates.get(f, 0) + 1

   def label(c):
       return (info.get(c, {}).get("Label") or "").strip()

   def checks(f, c, beyond):
       out = []
       if pairs[(f, c)]["best"][0] and not beyond:
           out.append("the match is within the fragment's sections: a crossing process?")
       if info[f]["TypeID"] != info[c]["TypeID"]:
           out.append("types differ")
       lf, lc = label(f).rstrip("?").strip().lower(), label(c).rstrip("?").strip().lower()
       if lf and lc and lf != lc:
           out.append("labels differ")
       if candidates[f] > 1:
           out.append(f"{candidates[f]} candidate cells")
       return out

   ranked = sorted(pairs.items(), key=lambda kv: (-len(kv[1]["profile"]), not (kv[1]["best"][0] and kv[1]["best"][1]),
                                                   not kv[1]["best"][0], -kv[1]["best"][2]))
   print(f"fragments (fewer than {max_sections} sections): {len(fragments)}; "
         f"sections read: {len(todo)}; fragment-cell pairs: {len(pairs)}")
   with open("fragment-pairs.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.writer(out)
       w.writerow(["rank", "fragment", "fragment_label", "fragment_locations", "fragment_first", "fragment_last",
                   "fragment_children", "cell", "cell_label", "cell_first", "cell_last", "one_profile_sections",
                   "best_match", "fragment_location", "fragment_section", "cell_location", "cell_section", "checks",
                   "outcome"])
       for rank, ((f, c), p) in enumerate(ranked, 1):
           good, beyond, m, _, la, za, lb, zb = p["best"] + (None,) * (8 - len(p["best"]))
           w.writerow([rank, f, label(f), span[f]["N"], span[f]["First"], span[f]["Last"], children.get(f, 0),
                       c, label(c), span[c]["First"], span[c]["Last"], len(p["profile"]), f"{m:.2f}",
                       *(("", "", "", "") if la is None else (la, za, lb, zb)), "; ".join(checks(f, c, beyond)), ""])
           if rank <= show:
               print(f"{rank}. fragment {f} {label(f)!r}: {span[f]['N']} location(s), sections "
                     f"{span[f]['First']}-{span[f]['Last']}, {children.get(f, 0)} children")
               print(f"   cell {c} {label(c)!r}: sections {span[c]['First']}-{span[c]['Last']}")
               print(f"   one profile on {len(p['profile'])} section(s)"
                     + (f"; best match {m:.2f}: location {la} (section {za}) and {lb} (section {zb})" if good else "")
                     + "".join(f"; CHECK: {x}" for x in checks(f, c, beyond)))
   print("all pairs: fragment-pairs.csv")
   ```

It reads every cell location on the sections it needs, one section at a time. On RC1, sections 240 to 255 take
about a minute and a half; the whole volume (`sections = None`) took about 13 minutes on 2026-12-07. Work through
the volume a range of sections at a time if that is too long.

Example on RC1 with `sections = range(240, 256)`, checked 2026-12-07 (shortened):

```text
fragments (fewer than 20 sections): 13018; sections read: 16; fragment-cell pairs: 185
1. fragment 114564 'AC': 17 location(s), sections 245-263, 2 children
   cell 108045 'AC': sections 213-248
   one profile on 4 section(s); best match 0.91: location 1183243 (section 245) and 1146152 (section 244)
2. fragment 62179 '': 1 location(s), sections 250-250, 1 children
   cell 62152 '': sections 247-252
   one profile on 1 section(s); best match 0.63: location 806800 (section 250) and 806809 (section 251)
3. fragment 174247 '': 2 location(s), sections 251-252, 1 children
   cell 8901 'MC': sections 1-370
   one profile on 1 section(s); best match 0.84: location 1476996 (section 252) and 1465059 (section 251); CHECK: the match is within the fragment's sections: a crossing process?
...
5. fragment 95530 '': 11 location(s), sections 249-259, 2 children
   cell 180 'CBb6': sections 1-305
   one profile on 0 section(s); best match 0.92: location 1065068 (section 250) and 1027727 (section 247)
...
7. fragment 101439 'AC': 11 location(s), sections 240-250, 4 children
   cell 9693 'CBb6': sections 1-279
   one profile on 0 section(s); best match 0.86: location 1104316 (section 249) and 212223 (section 251); CHECK: labels differ
...
all pairs: fragment-pairs.csv
```

The labels are RC1's and show the pattern only; your volume prints its own. `fragments` counts every cell under
`max_sections` in the volume, whatever `sections` is; `fragment-cell pairs` counts those found on `sections`.

### Read the output

- **fragment ... children**: the fragment's synapse and gap junction halves. These are what a merge would give the
  cell. A fragment with no children and few locations changes little; one with several halves changes the cell's
  partners.
- **cell ... sections**: the cell's first and last section. A fragment that starts where the cell stops (rank 1:
  the cell ends on 248, the fragment runs on to 263) is the usual pattern of a trace continued under a new number.
- **one profile on N section(s)**: the two numbers cover one profile on N sections: the same stretch traced twice.
  Rank 1 is the pair worked through on [Merge a fragment into its cell](merge-a-fragment-into-its-cell.md).
- **best match ...**: the two locations, one of each, that cover the most of one place on different sections. Go to
  the first of them in Viking.
- **CHECK: the match is within the fragment's sections**: the cell's location lies where the fragment also runs. A
  process crossing the fragment's path, or a fragment that is a branch of the cell, gives this.
- **CHECK: labels differ**: both carry a label and the labels differ (a doubt mark `?` aside). One of them is wrong,
  or they are two cells. In the example, rank 7 pairs a fragment labelled `AC` (RC1's broad amacrine label) with a
  cell labelled `CBb6` (a bipolar label): look closely before you trust the match.
- **CHECK: types differ**: only when `cell_types` holds several types. Merge Structures joins only one type.
- **CHECK: N candidate cells**: the fragment matches more than one cell. At most one of them is right; decide
  between them in the tissue before you merge any.

`fragment-pairs.csv` holds every pair, in the same order, with the two locations and their sections in their own
columns, and an empty `outcome` column for you.

## 2. Work through the list

Open `fragment-pairs.csv` in a spreadsheet and go down the ranks. For each pair:

1. **Skip what is someone else's.** A fragment someone is still tracing is theirs: look for an **In Progress** tag
   or a note, and ask them first
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
2. **Run the merge page's check** with the two numbers
   ({ref}`Merge a fragment into its cell, step 2 <merge-fragment>`). It reads both records, every link that would
   change, and the shared partners that would make the merge fail. This list doesn't.
3. **Look in Viking.** Press **F12**, type the fragment's location from `fragment_location` and press **Enter**.
   Step one section at a time with **+** and **-** across the sections of the line and two or three beyond. Don't
   use **Shift+Plus** here: it skips ten sections. Where an annotation hides the profile, point at it and press
   **Del** to hide it for a while (nothing is deleted; **Insert** brings it back).
4. **Decide**, and write it in the `outcome` column:

   | What the tissue shows | Outcome | Next |
   | --- | --- | --- |
   | One process, and the check script raises nothing you can't fix | merge | Prepare and merge as on [Merge a fragment into its cell](merge-a-fragment-into-its-cell.md), steps 4 to 6 |
   | One process, but sections between them are untraced | trace first | Trace the gap on the cell, then merge |
   | Two processes: crossing, touching or side by side | not this cell | Write a note on the fragment (below); go to the fragment's next candidate, if any |
   | The fragment is a piece of the cell, but someone else's work | ask | Leave the request in the cell's notes |
   | You can't tell | open | Tag one location of the join **Questionable** (**Shift+Q**) and write what you saw ([Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md)) |

5. **For "not this cell", leave a note** on the fragment: right double-click one of its locations, **Properties**,
   **Notes** tab, and add a line such as `Not part of cell <number>: crossing process on <sections>.
   <date>, <your name>`. The script reads no notes and will list the pair again; the note tells the next person it was
   checked.

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do. When you link the two
parts after a merge, don't press **Enter** after **Shift+Plus**: that makes one link across ten sections.

Merging needs Review rights on the volume. Without them, do steps 1 to 5, write the request in the cell's notes,
and hand the list of `merge` rows to a reviewer.

## 3. Run it again

Each merged fragment is gone from the list: its number no longer exists. Pairs marked `not this cell` come back;
keep your `outcome` column and the notes. A merge can create a new pair: the cell has grown, and a second fragment
near its new end may now match.

## Limits

- **Volume positions.** The best match compares locations on different sections in volume space. On RC1 those
  positions are stale, by a few µm for some locations ({ref}`RC1 volume positions <rc1-volume-positions-stale>`), so
  a true continuation can score low and a neighbour high. **one profile** uses mosaic positions on one section and
  is not affected.
- **Discs across sections.** Across sections every location is a disc of its radius, so an outline that is long and
  thin matches more than it covers. **one profile** uses the real outlines.
- **Lines have no area.** Locations drawn as lines are left out of **one profile**.
- **Gaps longer than `reach`.** A fragment separated from its cell by more {term}`untraced sections <untraced section>` than `reach` is not
  found. Raise `reach` for a volume with runs of damaged sections; the list gets longer and slower.
- **Only cells.** Child structures (synapse halves) on the wrong cell are a different problem:
  [Find child structures on the wrong cell](find-child-structures-on-the-wrong-cell.md).
- **Two big cells.** A cell that spans `max_sections` or more is never a fragment here. For two large cells under one
  profile, see [Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error. |
| `ModuleNotFoundError: No module named 'shapely'` | Step 1 ran in another Python, or not at all. | Run step 1 with the same `python` you start in step 2. |
| `sections read: 0` | No fragment has a location in `sections`, or `cell_types` doesn't hold your volume's cell type. | Check the range against the volume's sections; look the type up ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). |
| `fragment-cell pairs: 0` with many fragments | `min_match` is too strict for the volume, or every fragment is far from any cell. | Lower `min_match` to 0.3 and run again; look at a few pairs in Viking before you trust the lower bar. |
| `PermissionError` on `fragment-pairs.csv` | The file is open in a spreadsheet. | Close it, or rename the old file, and run again. |
| A pair you merged is still listed | The merge did not save, or the script read the volume first. | Run it again; if it stays, the fragment's number still exists: see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| `Merge error` or a refusal in **Merge Structures** | A shared partner, another type, or no Review rights. | The merge page's troubleshooting table ({ref}`Merge a fragment into its cell <merge-fragment>`). |

<!-- media wanted: RC1 fragment 95530 and cell 180 on sections 246-251: the fragment's end over the cell's location
three sections away (best match 0.92), as stepped through with + and -; a still per section is enough. -->
