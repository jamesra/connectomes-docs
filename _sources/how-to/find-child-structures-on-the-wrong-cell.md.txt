---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete; Change Parent... for a structure that has a parent or whose type needs one)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Select New Parent; Parent refused; Parent not changed)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (the new parent must be of a type the child's type sits under)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_update trigger sets LastModified on every update)"
  - "connectomes-docs:source/how-to/check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md (the scientists' check for a class; linked, not repeated)"
  - "connectomes-docs:source/how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md (Change Parent steps; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures(180) and (410): Locations with VolumeShape, Children with Locations, SourceOfLinks, TargetOfLinks; Locations filtered by Z, VolumeX, VolumeY and Parent/TypeID; Structures(95515), (95516) links; script run 2026-12-07)"
---

# Find child structures on the wrong cell

A read-only script that lists, on every cell you traced, the synapse halves, gap junction halves and other
{term}`child structure`s whose locations sit away from their parent cell, names any other cell they sit on, and how
to fix each one in Viking.

A child structure belongs to one parent cell, and each of its {term}`location`s should lie on that cell's membrane
or inside it ([Annotation conventions](../explanation/annotation-conventions.md)). A half whose parent is the wrong
cell moves a connection to that cell in every network export; a stray location of a half on another section makes
the contact look larger, or puts it on a part of the volume where the cell was never traced.

[Check your own cell before you tag it Done](check-your-own-cell-before-you-tag-it-done.md) has a quick version for
one cell. This page checks all your cells at once, measures to the real outlines rather than circles, and names the
other cells a stray location touches. Scientists who need the same check for a whole class before an analysis use
[Check that a cell's synapses and gap junctions lie on its traced cable](check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md).

## What the script measures

For each location of each child structure, the distance in µm from its edge to the edge of the nearest location of
its own cell, on the same section or one section up or down (across sections the section thickness counts too). A
location within `max_gap` (1 µm) is fine and not listed. For each listed location the script also reads, from the
same section, the locations of other structures of the cell's type, and names every one the child location
touches (within `touch`, 0.5 µm). A cell that is linked to the child's partner half is marked `(partner)`.

## Run the script

It reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cells` to your cells, or set it to `[]` and `me` to your user name
   exactly as Viking shows it under **Last Editor**. For another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import re
   import requests
   from collections import Counter

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [180, 410]  # your cells; or [] to find them by `me`
   min_mine = 5        # a cell counts as yours when you last saved at least this many of its locations
   max_gap = 1.0       # µm: list a child location farther than this outside its own cell
   touch = 0.5         # µm: name another cell when the child location is within this of it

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
   types = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   FIELDS = "ID,ParentID,Z,VolumeX,VolumeY,Radius,VolumeShape"

   shapes = {}
   def shape(loc):
       """A location's kind, points, radius and bounding box, read once from its volume shape."""
       if loc["ID"] not in shapes:
           wkt = loc["VolumeShape"]["Geometry"]["WellKnownText"]
           if wkt.startswith(("CURVEPOLYGON", "POINT")):  # a circle, or a point
               kind, points, r = "circle", [(loc["VolumeX"], loc["VolumeY"])], loc["Radius"]
           else:  # an outline's outer ring, or a line's points
               ring = re.search(r"\(+([^()]*)\)", wkt).group(1)
               kind, points, r = wkt.split()[0], [tuple(map(float, p.split())) for p in ring.split(",")], 0.0
           xs, ys = [p[0] for p in points], [p[1] for p in points]
           shapes[loc["ID"]] = kind, points, r, (min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)
       return shapes[loc["ID"]]

   def edge(p, kind, points, r):
       """Distance in pixels from point p to a cell location's edge; below 0 inside it."""
       if kind == "circle":
           return ((p[0] - points[0][0]) ** 2 + (p[1] - points[0][1]) ** 2) ** 0.5 - r
       best, inside = float("inf"), False
       for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
           dx, dy = x2 - x1, y2 - y1
           t = max(0, min(1, ((p[0] - x1) * dx + (p[1] - y1) * dy) / (dx * dx + dy * dy or 1)))
           best = min(best, ((p[0] - x1 - t * dx) ** 2 + (p[1] - y1 - t * dy) ** 2) ** 0.5)
           if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * dx / dy:
               inside = not inside
       return -best if inside and kind == "POLYGON" else best

   def gap(child_loc, cell_loc, limit=float("inf")):
       """Edge-to-edge distance in µm, in 3D (across sections too); infinite when surely beyond `limit`."""
       _, child_points, child_r, (ax0, ay0, ax1, ay1) = shape(child_loc)
       kind, points, r, (bx0, by0, bx1, by1) = shape(cell_loc)
       dz = (child_loc["Z"] - cell_loc["Z"]) * section_px
       boxes = max(bx0 - ax1, ax0 - bx1, by0 - ay1, ay0 - by1, 0)
       if (boxes ** 2 + dz ** 2) ** 0.5 * um > limit:
           return float("inf")
       xy = min(edge(p, kind, points, r) for p in child_points) - child_r
       return (xy if dz == 0 else (max(xy, 0) ** 2 + dz ** 2) ** 0.5) * um

   if not cells:
       mine = get_all("Locations", **{"$filter": f"Username eq '{me}'",
                                     "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}")

   for cell in cells:
       cell_type = get_all("Structures", **{"$filter": f"ID eq {cell}", "$select": "TypeID"})[0]["TypeID"]
       by_z = {}
       for l in get_all(f"Structures({cell})/Locations", **{"$select": FIELDS}):
           by_z.setdefault(l["Z"], []).append(l)
       children = get_all(f"Structures({cell})/Children", **{
           "$select": "ID,TypeID",
           "$expand": f"Locations($select={FIELDS}),SourceOfLinks($select=TargetID;$expand=Target($select=ParentID)),"
                      "TargetOfLinks($select=SourceID;$expand=Source($select=ParentID))"})
       found = []
       for child in children:
           partners = ({k["Target"]["ParentID"] for k in child["SourceOfLinks"]}
                       | {k["Source"]["ParentID"] for k in child["TargetOfLinks"]})
           for c in child["Locations"]:
               near = [l for dz in (-1, 0, 1) for l in by_z.get(c["Z"] + dz, [])]
               if any(gap(c, l, max_gap) <= max_gap for l in near):
                   continue
               own = min((gap(c, l) for l in near), default=float("inf"))
               # Other structures of the cell's type with a location on the same section that the child touches
               reach = (touch + 10) / um + c["Radius"]  # centres up to 10 µm away: large outlines and somata
               others = get_all("Locations", **{
                   "$filter": f"Z eq {c['Z']} and ParentID ne {cell} and Parent/TypeID eq {cell_type}"
                              f" and VolumeX gt {c['VolumeX'] - reach:.0f} and VolumeX lt {c['VolumeX'] + reach:.0f}"
                              f" and VolumeY gt {c['VolumeY'] - reach:.0f} and VolumeY lt {c['VolumeY'] + reach:.0f}",
                   "$select": FIELDS})
               touching = {}
               for l in others:
                   d = gap(c, l, touch)
                   if d <= touch:
                       touching[l["ParentID"]] = min(d, touching.get(l["ParentID"], d))
               found.append((own, types.get(child["TypeID"]), child["ID"], c["ID"], c["Z"],
                             [f"{n}{' (partner)' if n in partners else ''}" for n in sorted(touching, key=touching.get)]))
       print(f"\ncell {cell}: {len(children)} child structures, {len(found)} locations listed")
       for own, name, sid, lid, z, touching in sorted(found, reverse=True):
           own_text = "no location of the cell within one section" if own == float("inf") else f"{own:.1f} µm outside"
           print(f"  {name} {sid}, location {lid} on section {z:g}: {own_text}; "
                 f"touches {', '.join(touching) or 'no other cell'}")
   ```

It takes about 10 seconds for two cells with about 1,500 child structures between them.

Example on RC1 with `cells = [180, 410]`, checked 2026-12-07 (shortened):

```text
cells: 2

cell 180: 586 child structures, 9 locations listed
  Postsynapse 95755, location 1066363 on section 257: 2.0 µm outside; touches 95751 (partner)
  BC Conventional Synapse 95516, location 1064996 on section 263: 1.3 µm outside; touches 90979, 95515 (partner), 4890
  ...

cell 410: 974 child structures, 7 locations listed
  Conventional 175135, location 1480090 on section 1: 18.4 µm outside; touches 481
  Cilium 21416, location 360054 on section 60: 2.8 µm outside; touches no other cell
  ...
```

The type names are RC1's; on another volume the script prints that volume's names.

### Read the output

- **child structures, locations listed**: how many children the cell has, and how many of their locations lie more
  than `max_gap` outside it. Most cells list none or a few.
- **One line per listed location**: the child's type and number, the location to go to, its section, how far it is
  from the cell, and which other cells it touches, nearest first.
- **`no location of the cell within one section`**: the cell has no location on that section or the two beside it.
- **`(partner)`**: the child is linked to a half on that cell. A synapse half lies on the membrane between two cells,
  so touching the partner is normal; touching only the partner while your own cell is a micrometre away is not.

The list is of places to look at, not of mistakes. In the example, contact 175135 has a location on section 1, 18 µm
from cell 410 and inside cell 481, while its other locations are on the cell more than 50 sections away: one stray
location. Cilium 21416 sticks out of the cell by nature, so its locations are listed and are right.

## Decide and fix each one

1. In Viking, press **F12**, type the location number and press **Enter**. Viking centres on the child location.
2. Step one section up and down with **=** and **-**, and look at whose membrane the child lies on.
3. Fix it:

   | What you see in Viking | Fix |
   | --- | --- |
   | The child lies on another cell's membrane, not your cell's: the line names that cell, and it is not the `(partner)` | Move it to that cell: right double-click it, **Change Parent...**, click the cell ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
   | One location of a child sits far from the others of the same child (another section, another place) | A stray location: right double-click that location and choose **Delete**. The child's other locations and its links stay. |
   | The child is right, and your cell's process is there, but your cell has no location on that section, or a circle too small to reach the membrane | Trace the cell there, or resize its location ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). |
   | The child lies on its partner's side of the contact, and your cell has no process there | Look again at both cells: the half may belong to a third cell (Change Parent), or your cell's tracing left the right process ([Fix a cell traced into its neighbour](split-or-merge-a-cell.md)). |
   | A child that sticks out of the cell by nature, such as a cilium | Nothing. |
   | You can't tell | Tag the child `Questionable`, or write a note on it ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Run the script again when you are done: the locations you fixed are gone from the list.

After the jump with **F12**, **Enter** places nothing until you click a location: the jump clears the location Viking
continues from. A child another annotator placed is theirs to move unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
After **Change Parent...**, check the link between the halves: a half moved onto its partner's cell gives a link
from a cell to itself ([Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md)).

## Limits

- **A half on the wrong cell right beside the right one is not found.** When both cells touch the child, its
  distance to its own cell is small. The link check in
  [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) finds the commonest form of this:
  both halves on one cell.
- **Only cells of the same type count as "other cells".** A child on a structure of another type, or on a cell no one
  traced, shows as `touches no other cell`.
- **The thresholds are choices.** `max_gap` 1 µm matches the scientists' check; on a volume with thicker processes or
  coarser sections raise it.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else (a reviewer, or an operator's remap, which makes the operator the **Last Editor**). | Copy the name from **Last Editor**, or set `cells` by hand. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)`, `KeyError: 'value'` or `IndexError: list index out of range` | The OData service answered with an error or nothing, for example a wrong volume name or cell number, or a user name with a `'` in it. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error; write a `'` in `me` as `''`. |
| Many locations of one cell listed on a run of sections, each `no location of the cell within one section` | The cell is not traced on those sections. | Look at one; if the cell is visible there, trace it ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)). |
| A child you moved is still listed with its old cell | Viking saved the new parent after the script read the volume, or the change did not save. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| **Parent refused**: "That structure cannot be the parent: ..." | The cell you clicked is of a type the child's type does not sit under. | Click the cell itself, not another child on it ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| You want to know when a child was moved | `LastModified` is rewritten by every volume position refresh, not only by edits. | Read the history as in [Read a cell's history](read-a-cells-history-who-changed-what-and-when.md). |
