---
page-kind: how-to
sources:
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode 1 circle, stored as a CURVEPOLYGON; 4 polygon and 6 curve polygon are outlines)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Radius: sqrt(area / pi) for a shape with an area; Location_update trigger sets LastModified on every update)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ResizeCircleCommand.cs (drag the edge of a circle)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/CellOverlapIndex.cs (the checkerboard is drawn for outlines only)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear LastEditedAnnotationID, Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (where to place a disc: inside the plasma membrane; linked, not repeated)"
  - "connectomes-docs:source/how-to/find-two-cells-traced-through-one-profile.md (two cells on one profile; linked)"
  - "connectomes-docs:source/how-to/trace-a-varicosity-and-a-rapidly-narrowing-process.md (sizing circles; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(163639) and (2610) Locations and LocationLinks; Locations filtered by Z, Parent/TypeID, VolumeX and VolumeY with TypeCode and VolumeShape; TypeCode counts on cells; script run 2026-12-07)"
---

# Find circles larger than their membrane

A read-only script that lists the circles on your cells that reach past the cell's membrane into a neighbouring
cell, and what to do with each one.

## Why it matters

A circle {term}`location` stands for one profile of a process or soma: the cut through it on one section. Its
centre should sit in the middle of the profile and its edge on the membrane, never past it
([Annotation conventions](../explanation/annotation-conventions.md), "Where to place a disc"). The radius is a
measurement, and morphometrics take it as one:

- Skeleton exports carry it as each node's radius ([Get a cell skeleton](get-a-cell-skeleton.md)), and 3D views
  draw tubes of that radius ([Render a cell in 3D](render-a-cell-in-3d.md)).
- A {term}`compartmental model`'s axial resistance goes with one over the radius squared, and its membrane area with the
  radius ([Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md)). A circle twice too
  large gives a process a quarter of its true resistance.
- Soma size and volume add up circle areas section by section
  ([Measure soma volume and how much circles inflate it](measure-soma-volume-and-how-much-circles-inflate-it.md)).
- A circle that covers part of a neighbour puts that neighbour's area, and anything placed there, inside your cell.

On a section, an outline drawn along a membrane shows where the neighbouring cell is. Where your circle reaches into
such an outline, one of the two shapes is past the membrane between them.

## What the script measures

For each circle of each of your cells (outlines and lines are left out), on the circle's own section:

| Check | Listed when |
| --- | --- |
| **Under an outline** | Other cells' outlines cover at least `min_cover` (a fifth) of the circle. |
| **Holds a centre** | The centre of a smaller location of another cell lies inside the circle. This works where the neighbours are drawn as circles too. |
| **Size jump** | The circle's radius is at least `size_ratio` (2) times the median radius of the locations linked to it. |

A circle whose own centre lies inside another cell's outline is not listed but counted: there the whole circle is
in the other cell, which is two cells on one profile, not a circle too large
([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)).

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
   import statistics
   import requests
   from collections import Counter
   from shapely import wkt
   from shapely.geometry import Point
   from shapely.ops import unary_union

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [163639]       # your cells; [] to find them by `me`
   sections = None        # only these sections, e.g. range(30, 40); None for all
   cell_types = [1]       # the structure types that are cells on your volume (RC1: 1, Cell)
   min_mine = 5           # a cell counts as yours when you last saved at least this many of its locations
   min_cover = 0.2        # list a circle when other cells' outlines cover at least this share of it
   size_ratio = 2.0       # or when its radius is this many times that of the locations linked to it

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
   FIELDS = "ID,ParentID,Z,TypeCode,VolumeX,VolumeY,Radius,VolumeShape"
   is_cell = "(" + " or ".join(f"Parent/TypeID eq {t}" for t in cell_types) + ")"

   def disc(loc):
       return Point(loc["VolumeX"], loc["VolumeY"]).buffer(loc["Radius"])

   def outline(loc):
       """The area of an outline (TypeCode 4 or 6); None for a circle or a line."""
       if loc["TypeCode"] not in (4, 6):
           return None
       return wkt.loads(loc["VolumeShape"]["Geometry"]["WellKnownText"]).buffer(0)

   def others_on(z, box, cell):
       """Other cells' locations on section z whose centre lies in the box."""
       return get_all("Locations", **{  # whole pixels: OData refuses numbers with more than 15 digits
           "$filter": f"Z eq {z} and ParentID ne {cell} and {is_cell}"
                      f" and VolumeX gt {box[0]:.0f} and VolumeX lt {box[2]:.0f}"
                      f" and VolumeY gt {box[1]:.0f} and VolumeY lt {box[3]:.0f}",
           "$select": FIELDS})

   if cells == []:
       mine = get_all("Locations", **{"$filter": f"Username eq '{me}'",
                                     "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}")

   reach = 10 / um  # read outlines whose centre is up to 10 µm beyond a circle's edge
   for cell in cells:
       locs = {l["ID"]: l for l in get_all(f"Structures({cell})/Locations", **{"$select": FIELDS})}
       linked = {i: [] for i in locs}
       for e in get_all(f"Structures({cell})/LocationLinks", **{"$select": "A,B"}):
           if e["A"] in locs and e["B"] in locs:
               linked[e["A"]].append(e["B"])
               linked[e["B"]].append(e["A"])
       circles = [l for l in locs.values() if l["TypeCode"] == 1 and (not sections or l["Z"] in sections)]
       found, inside = [], 0
       for z in sorted({c["Z"] for c in circles}):
           here = [c for c in circles if c["Z"] == z]
           others = others_on(z, (min(c["VolumeX"] - c["Radius"] for c in here) - reach,
                                  min(c["VolumeY"] - c["Radius"] for c in here) - reach,
                                  max(c["VolumeX"] + c["Radius"] for c in here) + reach,
                                  max(c["VolumeY"] + c["Radius"] for c in here) + reach), cell)
           shapes = [(o["ParentID"], outline(o)) for o in others if outline(o) is not None]
           for c in here:
               d = disc(c)
               if any(s.contains(Point(c["VolumeX"], c["VolumeY"])) for _, s in shapes):
                   inside += 1  # the circle sits in another cell's outline: not this page's check
                   continue
               under = [(p, s) for p, s in shapes if s.intersects(d)]
               cover = unary_union([s for _, s in under]).intersection(d).area / d.area if under else 0
               of = sorted({p for p, _ in under})
               holds = sorted({o["ParentID"] for o in others if o["Radius"] < c["Radius"]
                               and d.contains(Point(o["VolumeX"], o["VolumeY"]))})
               near = [locs[i]["Radius"] for i in linked[c["ID"]]]
               ratio = c["Radius"] / statistics.median(near) if near else 0
               if cover >= min_cover or holds or ratio >= size_ratio:
                   found.append((cover, len(holds), ratio, c, of, holds))
       print(f"\ncell {cell}: {len(circles)} circles, {len(found)} listed, {inside} inside another cell's outline")
       for cover, n, ratio, c, of, holds in sorted(found, key=lambda f: (-f[0], -f[1], -f[2])):
           print(f"  location {c['ID']} (section {c['Z']:g}): radius {c['Radius'] * um:.2f} µm"
                 + (f", {ratio:.1f} x its linked locations" if ratio else ", not linked")
                 + (f"; {cover:.0%} under the outline of cell {', '.join(map(str, of))}" if cover else "")
                 + (f"; holds the centre of cell {', '.join(map(str, holds))}" if holds else ""))
   ```

It reads one box of locations per section of each cell: seconds for a small cell, a few minutes for a large one
(cell 2610 below, with about 4000 circles: two and a half).

Example on RC1 with `cells = [163639]`, checked 2026-12-07:

```text
cells: 1

cell 163639: 31 circles, 4 listed, 0 inside another cell's outline
  location 1406513 (section 271): radius 0.29 µm, 0.7 x its linked locations; 52% under the outline of cell 5048
  location 1406512 (section 270): radius 0.42 µm, 1.0 x its linked locations; 37% under the outline of cell 5048
  location 1406501 (section 257): radius 0.80 µm, 0.9 x its linked locations; 34% under the outline of cell 5048
  location 1406508 (section 266): radius 0.80 µm, 1.0 x its linked locations; 21% under the outline of cell 5048
```

And with `cells = [2610]`, the same day (shortened):

```text
cell 2610: 3992 circles, 22 listed, 7 inside another cell's outline
  location 270757 (section 272): radius 0.38 µm, 1.0 x its linked locations; 43% under the outline of cell 5573
  location 450639 (section 277): radius 0.48 µm, 1.4 x its linked locations; 33% under the outline of cell 5573; holds the centre of cell 5573
  location 36910 (section 77): radius 0.67 µm, 1.2 x its linked locations; holds the centre of cell 382
  location 384049 (section 112): radius 0.82 µm, 4.2 x its linked locations
  ...
```

### Read the output

- **circles, listed, inside another cell's outline**: how many circles the cell has, how many are listed, and how
  many sit wholly in another cell's outline (not listed; see above).
- **radius**: the circle's radius on its section, in µm.
- **x its linked locations**: its radius over the median radius of the locations linked to it, on the sections
  above and below. About 1 means it matches its neighbours along the cell; `not linked` means it has no links.
- **under the outline of cell**: the share of the circle's area that other cells' outlines cover, and which cells.
- **holds the centre of cell**: another cell's smaller location has its centre inside this circle.

Circles most covered come first. The list is of places to look at, not of mistakes. In the examples, cell 163639's
circles keep their size along the cell (ratio about 1) and reach into the outline of one neighbour on several
sections. Either the circles are drawn past their membrane on those sections, or the neighbour's outline is drawn
past its own. Location 384049 of cell 2610 is four times the size of its linked locations: a swelling, or a circle
left at the size of a larger location it continued.

## Check and fix each one

1. In Viking, press **F12**, type the location number and press **Enter**. Viking centres on it.
2. Look at the membrane around the circle. Step up and down with **+** and **-** to see the process on the
   neighbouring sections, and compare its size there.
3. Fix it:

   | What you see in Viking | Fix |
   | --- | --- |
   | Your circle crosses its membrane into the neighbour | Make the circle fit inside its own membrane: with Pen Mode off, drag its edge; move it if its centre is off the middle of the profile ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)). |
   | The profile is long, bent or flat, so no circle fits it without crossing a membrane | Replace the circle with an outline ([Draw outlines](draw-outlines-pen-and-segmentation.md)). |
   | Your circle fits its membrane; the neighbour's outline reaches into your process | The outline is wrong, not your circle. Write the location numbers in the other cell's notes, or fix the outline if it is yours ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)). |
   | The neighbour's outline is drawn round a whole region (for example a cell drawn around the processes it wraps), not along a membrane | Leave your circle. Note it for whoever traces that cell: every circle inside such an outline is listed. |
   | **Holds the centre**: a separate process lies inside your circle | Shrink your circle to its own profile. |
   | **Holds the centre**: the other cell's location sits in your process | That location is on the wrong cell, or two cells share the profile ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)). |
   | **Size jump**: the process really swells here | Nothing; a varicosity is traced as a stack of circles of changing size ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)). |
   | **Size jump**: the process is the same size as on the next sections | Resize the circle to the profile. |
   | You can't tell | Tag the location `Questionable`, or write the location numbers and your doubt in the cell's notes ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Run the script again. A circle you fixed is gone from the list.

Resize or move a circle; don't delete it and place a new one. Deleting a location removes its links too, and Viking
does not link its neighbours to each other, so the cell falls into pieces there. After the jump with **F12** (or
**Ctrl+G**), **Enter** places nothing until you click a location: the jump clears the location Viking continues
from. **Backspace**, which goes back to the location you edited last, keeps it.

## Limits

- **Outlines are needed for the first check.** Where every neighbour is a circle, only **holds a centre** and
  **size jump** can find a circle that is too large. Tissue no one traced is not seen at all.
- **Only cells of the types in `cell_types`** are read as neighbours. Child structures (synapses, gap junctions) are
  not.
- **The thresholds are choices.** Lower `min_cover` to see circles that only touch a neighbour, raise `size_ratio`
  to see only the largest jumps.
- **Positions are volume positions**, the copy the volume keeps for queries. If they are out of date on a section, a
  circle and an outline drawn there at different times can seem to overlap when they don't in Viking
  ([Update volume positions](update-volume-positions.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else (a reviewer, or an operator's remap, which makes the operator the **Last Editor**; a position refresh keeps it). | Copy the name from **Last Editor**, or set `cells` by hand. |
| `ModuleNotFoundError: No module named 'shapely'` | Step 1 was skipped, or ran in another Python. | Run step 1 with the same `python` you start in step 2. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)` or `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name or cell number, or a user name with a `'` in it. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error; write a `'` in `me` as `''`. |
| `0 circles` on a traced cell | The cell is drawn with outlines only. | Nothing to check here; outlines are checked in [Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md). |
| Many circles listed under one neighbour's outline on every section | That outline is drawn round a region, not along a membrane. | Row 4 of the table. |
| A circle you fixed is still listed | Viking saved the change after the script read the volume, or the change did not save. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| You want to know when the circle was drawn this size | `LastModified` is rewritten by every volume position refresh, not only by edits. | Read the history as in [Read a cell's history](read-a-cells-history-who-changed-what-and-when.md). |
