---
page-kind: how-to
sources:
  - "Viking-Net4.8:.cursor/rules/cell-boundaries-never-overlap.mdc (one section's area inside a cell's outline belongs to that cell alone; new outlines are clipped against other cells' outlines and circles)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/CellOverlapIndex.cs (the checkerboard: outlines only, of the locations loaded on screen; a cell and its own child or parent structures are not reported)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/AssignOverlapAction.cs (Give overlap to)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID unless kept for Backspace)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_update trigger sets LastModified on every update)"
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (checklist item 7, the checkerboard; linked, not repeated)"
  - "connectomes-docs:source/how-to/split-or-merge-a-cell.md (split and merge steps; linked)"
  - "connectomes-docs:source/how-to/link-the-pieces-a-merge-left-apart.md (links after a merge; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations filtered by Z, Parent/TypeID, VolumeX and VolumeY with VolumeShape; Structures(108045), (114564), (5550), (7279) Locations; whole-volume run of the script, about 5 minutes; script run 2026-12-07)"
---

# Find two cells traced through one profile

A read-only script that lists the places where locations of two different cells cover the same area of a section,
over your cells or over the whole volume, and what to do at each one.

On one section, the area inside a cell's membrane belongs to that cell alone. Where two cells' {term}`location`s
cover the same profile (the cut through one process or soma on that section), at least one of them is wrong there: one cell is traced under two numbers, a trace
ran into its neighbour, or a circle is drawn larger than its process. Each of these changes the data: one cell
counted as two, a cell given its neighbour's synapses, or a process measured thicker than it is.

Viking already shows one form of this while you trace: where two cells' outlines overlap, it draws a checkerboard,
and **Give overlap to** cuts the area out of one of them
([Review a finished cell](review-a-finished-cell.md), checklist item 7). The checkerboard covers outlines only, and
only on the section you look at. This script also measures circles, and checks every section of your cells, or of
the volume, at once.

## What the script measures

For each section, it reads the locations of structures of the cell types (`cell_types`), and for every two
locations of different cells that touch it measures the area they share, from their real outlines; a circle counts
as its disc. Two locations are listed when the shared area is at least `min_share` (half) of the smaller one. Lines
have no area and are left out.

The script also says on how many sections the overlap covers at least half of the larger location too: there the
two cells claim one profile, not a small one inside a large one.

## Run the script

It reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes nothing.

1. Install the two packages it needs (`shapely` measures the areas):

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` and paste the script. Set `cells` to your cells, or set it to `[]` and `me` to your user name
   exactly as Viking shows it under **Last Editor**. For another volume, change `RC1` in `odata`, and set
   `cell_types` to the numbers of the types that are cells there
   ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

   % check: run
   ```python
   import requests
   from collections import Counter
   from shapely import wkt, STRtree
   from shapely.geometry import Point

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [108045, 114564]  # your cells; [] to find them by `me`; None for every cell of the volume
   sections = None           # only these sections, e.g. range(30, 40); None for all
   cell_types = [1]          # the structure types that are cells on your volume (RC1: 1, Cell)
   min_mine = 5              # a cell counts as yours when you last saved at least this many of its locations
   min_share = 0.5           # list two locations when they overlap by at least this share of the smaller one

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

   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per volume pixel
   FIELDS = "ID,ParentID,Z,VolumeX,VolumeY,Radius,VolumeShape"
   is_cell = "(" + " or ".join(f"Parent/TypeID eq {t}" for t in cell_types) + ")"

   def area(loc):
       """A location's area on its section: its outline, or its circle; None for a line."""
       text = loc["VolumeShape"]["Geometry"]["WellKnownText"]
       if text.startswith(("CURVEPOLYGON", "POINT")):
           return Point(loc["VolumeX"], loc["VolumeY"]).buffer(loc["Radius"])
       shape = wkt.loads(text)
       return shape.buffer(0) if shape.geom_type.endswith("Polygon") else None

   def overlaps(z, box=None, only=None):
       """Pairs of locations of different cells on section z that overlap by at least min_share of the smaller."""
       where = f"Z eq {z} and {is_cell}"
       if box:  # whole pixels: OData refuses numbers with more than 15 digits
           where += (f" and VolumeX gt {box[0]:.0f} and VolumeX lt {box[2]:.0f}"
                     f" and VolumeY gt {box[1]:.0f} and VolumeY lt {box[3]:.0f}")
       locs = [l for l in get_all("Locations", **{"$filter": where, "$select": FIELDS}) if area(l)]
       shapes = [area(l) for l in locs]
       if not shapes:
           return
       for i, j in zip(*STRtree(shapes).query(shapes, predicate="intersects")):
           a, b = locs[i], locs[j]
           if i >= j or a["ParentID"] == b["ParentID"]:
               continue
           if only and only not in (a["ParentID"], b["ParentID"]):
               continue
           shared = shapes[i].intersection(shapes[j]).area
           small, large = sorted((shapes[i].area, shapes[j].area))
           if shared >= min_share * small:
               yield z, a, b, shared, small, large

   if cells == []:
       mine = get_all("Locations", **{"$filter": f"Username eq '{me}'",
                                     "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)

   found = []
   if cells is None:
       top = get_all("Locations", **{"$filter": is_cell, "$orderby": "Z desc", "$top": "1", "$select": "Z"})
       for z in sections or range(int(top[0]["Z"]) + 1):
           found += overlaps(z)
   else:
       print(f"cells: {len(cells)}")
       for cell in cells:
           boxes = {}  # per section, the box around the cell's locations
           for l in get_all(f"Structures({cell})/Locations", **{"$select": FIELDS}):
               if area(l) and (not sections or l["Z"] in sections):
                   x0, y0, x1, y1 = area(l).bounds
                   b = boxes.get(l["Z"], (x0, y0, x1, y1))
                   boxes[l["Z"]] = (min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1))
           for z, (x0, y0, x1, y1) in sorted(boxes.items()):
               found += overlaps(z, (x0 - 1, y0 - 1, x1 + 1, y1 + 1), cell)

   pairs = {}  # (cell, other cell) -> {(location, other location): overlap}
   for z, a, b, shared, small, large in found:
       if a["ParentID"] > b["ParentID"]:
           a, b = b, a
       pairs.setdefault((a["ParentID"], b["ParentID"]), {})[(a["ID"], b["ID"])] = (z, shared, small, large)
   print(f"pairs of cells with overlapping locations: {len(pairs)}")

   def sections_of(rows, both=False):
       """The sections of these overlaps; with both, only where they cover most of the larger location too."""
       return sorted({z for z, shared, small, large in rows if not both or shared >= min_share * large})

   for (c1, c2), rows in sorted(pairs.items(), key=lambda kv: (-len(sections_of(kv[1].values(), True)),
                                                              -len(sections_of(kv[1].values())))):
       zs, both = sections_of(rows.values()), sections_of(rows.values(), True)
       (l1, l2), (z, shared, small, large) = max(rows.items(), key=lambda kv: kv[1][1])
       print(f"\ncell {c1} and cell {c2}: {len(zs)} section(s), {zs[0]:g} to {zs[-1]:g}; "
             f"one profile on {len(both)}")
       print(f"  largest on section {z:g}: locations {l1} and {l2}, {shared * um * um:.2f} µm² shared, "
             f"{shared / small:.0%} of the smaller ({small * um * um:.2f} µm²), "
             f"{shared / large:.0%} of the larger ({large * um * um:.2f} µm²)")
   ```

It reads one box of locations per section of each cell: under a minute for a small cell, a few minutes for a large
one. With `cells = None` it reads every section of the volume; on RC1 that takes about five minutes. Set
`sections` to a range to check part of the volume.

Example on RC1 with `cells = [108045, 114564]`, checked 2026-12-07:

```text
cells: 2
pairs of cells with overlapping locations: 1

cell 108045 and cell 114564: 4 section(s), 245 to 248; one profile on 4
  largest on section 248: locations 1146144 and 1183240, 1.15 µm² shared, 97% of the smaller (1.18 µm²), 92% of the larger (1.24 µm²)
```

And with `cells = [5550, 7279]`, checked the same day:

```text
cell 5550 and cell 7279: 14 section(s), 23 to 40; one profile on 0
  largest on section 37: locations 121792 and 149181, 12.82 µm² shared, 99% of the smaller (12.95 µm²), 16% of the larger (82.25 µm²)
```

### Read the output

- **pairs of cells with overlapping locations**: how many pairs of cells overlap anywhere. A pair is one line
  however many sections it overlaps on.
- **section(s)**: on how many sections the two cells overlap, and the first and last of them.
- **one profile on**: on how many of those sections the overlap covers at least half of both locations. Pairs
  with the most such sections come first.
- **largest on section**: the two locations with the largest shared area, and their sizes. Go to one of them first.

The list is of places to look at, not of mistakes. The two examples show the two usual patterns:

- Cells 108045 and 114564 both cover the same small profile, of nearly the same size, on four sections in a row,
  where one number's locations end and the other's begin. That is the pattern of one process traced under two
  numbers, or of a trace that crossed into another cell for a stretch.
- Cell 7279's location lies almost wholly inside cell 5550's, which is more than six times larger, on 14 sections:
  a small cell or process inside a large location. Either the large circle or outline is drawn beyond its membrane, or
  the small one was placed in the wrong cell.

## Decide and fix each one

1. In Viking, press **F12**, type a location number from the line and press **Enter**. Viking centres on it.
2. Look at the membranes, and step up and down with **+** and **-** across the sections the line names.
3. Fix it:

   | What you see in Viking | Fix |
   | --- | --- |
   | Both numbers follow one process on these sections, and it is one cell | One cell under two numbers: merge them, then link the pieces ([Split or merge a cell](split-or-merge-a-cell.md), [Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md)). Merging needs Review rights. The second page reports the stretch traced twice and says which locations to delete. |
   | One cell's trace leaves its own process and continues in the other's | The trace ran into its neighbour: delete the wrong locations, or split the cell at the first wrong link ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md), [Split or merge a cell](split-or-merge-a-cell.md)). |
   | Two processes lie side by side, and a circle spreads over the other's membrane | Resize the circle to fit inside its own membrane: with Pen Mode off, drag its edge ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)). |
   | A small location inside a large circle or outline, and the small one is a separate process | Make the large location fit its cell: resize the circle or replace it with an outline, or redraw the outline ([Draw outlines](draw-outlines-pen-and-segmentation.md), [Find circles larger than their membrane](find-circles-larger-than-their-membrane.md)). An outline drawn round a whole region (such as a glial cell around the processes it wraps) is for whoever traces that cell; note it there. |
   | Two outlines overlap at their edges | Right double-click the checkerboard, **Give overlap to**, and choose the cell the area belongs to ([Review a finished cell](review-a-finished-cell.md), checklist item 7). |
   | You can't tell | Tag the location `Questionable`, or write the location numbers and your doubt in the cell's notes ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Run the script again. A pair you fixed is gone from the list, or overlaps on fewer sections.

After the jump with **F12**, **Enter** places nothing until you click a location: the jump clears the location Viking
continues from. A location another annotator placed is theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
Write in the other cell's notes what you changed, so its tracer finds it.

## Limits

- **Only cells of the types in `cell_types` are compared.** A cell placed as another type, a child structure, or
  tissue no one traced is not seen.
- **Circles are discs.** A circle is a rough outline, so two neighbours drawn as circles often overlap a little;
  `min_share` (half the smaller) leaves those out. Lower it to see more, raise it to see only the clearest.
- **One section at a time.** Two cells whose locations sit on alternate sections of one process do not overlap on
  any one section. [Find where a trace left its cell](find-where-a-trace-left-its-cell.md) finds a trace that
  crosses into another cell between sections.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else (a reviewer, or an operator's remap, which makes the operator the **Last Editor**). | Copy the name from **Last Editor**, or set `cells` by hand. |
| `ModuleNotFoundError: No module named 'shapely'` | Step 1 was skipped, or ran in another Python. | Run step 1 with the same `python` you start in step 2. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)` or `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name or cell number, or a user name with a `'` in it. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error; write a `'` in `me` as `''`. |
| `pairs of cells with overlapping locations: 0` on a volume where you expect some | `cell_types` does not hold the volume's cell type. | Look the number up ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). |
| Many pairs on one section only, all on cells drawn as circles, with small shares of the larger | Circles of neighbouring processes drawn a little too large. | Fix the ones on your cells as in row 3 of the table; they don't change which cell is which. |
| A pair you fixed is still listed | Viking saved the change after the script read the volume, or the change did not save. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| You want to know when the overlap appeared | `LastModified` is rewritten by every volume position refresh, not only by edits. | Read the history as in [Read a cell's history](read-a-cells-history-who-changed-what-and-when.md). |
