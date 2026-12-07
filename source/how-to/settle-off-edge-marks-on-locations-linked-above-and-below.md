---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge: the structure leaves the volume at this location)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, ContextMenu_OnOffEdge: Off Edge on the right double-click menu, toggled, undone with Ctrl+Z)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (IsVerifiedTerminal: Terminal, OffEdge, Varicosity Cap or Untraceable, whatever the number of links)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (AdjacentLocationCircleView.IsVisible: no arrow circle on the adjacent sections for a location with an end mark)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py (ParseGridTransform, ParseMeshTransform: tile points in mosaic space)"
  - "connectomes-docs:source/reference/annotation-records.md (X, Y in mosaic space; 0 for lines; Radius 0 for a point; MosaicShape)"
  - "connectomes-docs:source/how-to/find-off-edge-marks-placed-away-from-the-volumes-edge.md (the imaged-area method; marks far from the edge; linked, not repeated)"
  - "connectomes-docs:source/how-to/choose-off-edge-or-untraceable.md, mark-the-ends-of-a-cell.md, estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md, trace-across-a-branch-point-and-a-tangential-process.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (sections and their mosaics)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations with OffEdge true and their linked locations; MosaicShape of lines and outlines; script run on the whole volume, 2026-12-07)"
---

# Settle Off Edge marks on locations linked above and below

A read-only list of every **Off Edge** mark on a location that is linked to sections on both sides, sorted by how
close it lies to the edge of the imaged area, and how to decide in Viking which marks to clear and which to keep.

**Off Edge** says the structure leaves the volume at this location
([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). A location linked to a section above and to a
section below is not where the process stops: it goes on both ways. A mark there is one of two things:

- **A slip.** The mark was set on the wrong location, or meant to point at damage, or left behind when someone traced
  on past an old end. It is wrong: analyses that count Off Edge marks read the cell as cut by the volume
  ([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)),
  and Viking draws no arrow circle for the location on the sections next to it, as it does for any end.
- **A process running along the edge.** The process runs along the side of the imaged area, and on this section part
  of its profile, or a short side branch, lies beyond the tiles. The cell goes on, and it is also cut here. The mark
  is the only record of that cut, so it may be right.

The list tells these apart by distance: a mark far from the edge is a slip; a mark at the edge, on a process whose
linked locations are at the edge too, is likely a process running along it. You decide each one in Viking. This page
handles only marks linked both ways; marks that end a process far from the edge are in
[Find Off Edge marks placed away from the volume's edge](find-off-edge-marks-placed-away-from-the-volumes-edge.md).

## 1. List the marks

The script reads the volume's public {term}`OData` service, its {term}`VikingXML` and the section {term}`mosaic`
files. It needs no account and no Viking, and it changes nothing.

It measures distance to the edge of each section's **imaged area**, the union of its tiles in the mosaic Viking shows
the section with, as on [Find Off Edge marks placed away from the volume's edge](find-off-edge-marks-placed-away-from-the-volumes-edge.md)
("What the script measures"). Holes of missing tiles inside a section are filled here, so a mark beside a hole counts
as inside. A circle is measured from its rim, a point (radius 0) from its centre, and a line or an outline from its
nearest point.

1. Install the two packages it needs:

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import csv
   import re
   import xml.etree.ElementTree as ET
   from concurrent.futures import ThreadPoolExecutor
   from pathlib import Path

   import requests
   from shapely.geometry import MultiPoint, Point, Polygon
   from shapely.ops import unary_union

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   near_um = 10       # a shape whose rim comes this close to the edge of the imaged area is "at the edge"
   cache = Path("mosaics")  # each section's mosaic file is kept here, so the next run is quick

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def batches(ids):  # the service refuses lists longer than 100 numbers
       ids = sorted(ids)
       for i in range(0, len(ids), 100):
           yield ",".join(map(str, ids[i:i + 100]))

   # 1. The volume's sections, and the mosaic Viking shows each one with
   root = ET.fromstring(requests.get(volume_xml, timeout=120).content)
   mosaic_url = {}
   for s in root.iter("Section"):
       for t in s.iter("Transform"):
           if int(s.get("Number")) not in mosaic_url or t.get("UseForVolume") == "true":
               mosaic_url[int(s.get("Number"))] = f"{root.get('path')}/{s.get('Path')}/{t.get('Path')}"
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per mosaic pixel

   def imaged_area(z):
       """The section's imaged area: the union of its tiles' outlines, holes of missing tiles filled."""
       file = cache / f"{z}.mosaic"
       if not file.exists():
           cache.mkdir(exist_ok=True)
           r = requests.get(mosaic_url[z], timeout=300)
           r.raise_for_status()
           file.write_bytes(r.content)
       tiles = []
       for line in file.read_text().splitlines():
           kind, _, rest = line.partition(" ")
           if kind in ("GridTransform_double_2_2", "MeshTransform_double_2_2"):
               vp = [float(v) for v in rest.split(" fp ")[0].split()[2:]]
               xy = list(zip(vp[0::2], vp[1::2])) if kind.startswith("Grid") else list(zip(vp[2::4], vp[3::4]))
               tiles.append(MultiPoint(xy).convex_hull)
       if not tiles:
           raise ValueError(f"{mosaic_url[z]}: no grid or mesh tile transforms; this script reads only those")
       area = unary_union(tiles)
       return unary_union([Polygon(p.exterior) for p in getattr(area, "geoms", [area])])

   # 2. Off Edge marks, with the section, place and shape of every location they are linked to
   SHAPE = "ID,Z,X,Y,Radius,TypeCode"
   marks = get_all("Locations", **{
       "$filter": "OffEdge eq true", "$select": f"{SHAPE},ParentID",
       "$expand": f"Parent($select=TypeID),LocationLinksA($select=B;$expand=LocationB($select={SHAPE})),"
                  f"LocationLinksB($select=A;$expand=LocationA($select={SHAPE}))"})
   for m in marks:
       m["linked"] = ([k["LocationB"] for k in m["LocationLinksA"]] + [k["LocationA"] for k in m["LocationLinksB"]])
   through = [m for m in marks
              if any(n["Z"] > m["Z"] for n in m["linked"]) and any(n["Z"] < m["Z"] for n in m["linked"])]
   type_name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   # Lines (types 3, 5, 7) have no X, Y, and outlines (4, 6) have a shape: read their points
   locs = {m["ID"]: m for m in through} | {n["ID"]: n for m in through for n in m["linked"]}
   points = {}
   for ids in batches([i for i, l in locs.items() if l["TypeCode"] not in (0, 1)]):
       for r in get_all("Locations", **{"$filter": f"ID in ({ids})", "$select": "ID,MosaicShape"}):
           wkt = r["MosaicShape"]["Geometry"]["WellKnownText"]
           points[r["ID"]] = [tuple(map(float, p.split())) for p in re.findall(r"-?[\d.]+ -?[\d.]+", wkt)]

   with ThreadPoolExecutor(8) as pool:
       zs = sorted({int(l["Z"]) for l in locs.values()} & set(mosaic_url))
       area = dict(zip(zs, pool.map(imaged_area, zs)))

   def edge_um(loc):
       """µm from the location's rim to the edge of its section's imaged area; negative: it reaches past the edge."""
       outline = area.get(int(loc["Z"]))
       if outline is None:
           return None
       if loc["ID"] in points:  # a line or an outline: its nearest point
           shape, r = MultiPoint(points[loc["ID"]]), 0.0
       else:                    # a circle, or a point (Radius 0)
           shape, r = Point(loc["X"], loc["Y"]), loc["Radius"]
       d = outline.boundary.distance(shape) - r
       return round((d if outline.contains(shape) else -d) * um, 1)

   # 3. One row per mark: how close it and its neighbours come to the edge
   rows = []
   for m in through:
       z = int(m["Z"])
       mark = edge_um(m)
       above = [edge_um(n) for n in m["linked"] if n["Z"] > z]
       below = [edge_um(n) for n in m["linked"] if n["Z"] < z]
       near = lambda d: d is not None and d <= near_um
       if not near(mark):
           group = "inside"
       elif any(map(near, above)) and any(map(near, below)):
           group = "along the edge"
       else:
           group = "touches the edge"
       rows.append({"location": m["ID"], "structure": m["ParentID"],
                    "type": type_name.get(m["Parent"]["TypeID"], m["Parent"]["TypeID"]), "section": z,
                    "group": group, "edge_um": mark,
                    "above_um": min((d for d in above if d is not None), default=""),
                    "below_um": min((d for d in below if d is not None), default=""),
                    "outcome": ""})

   order = ["inside", "touches the edge", "along the edge"]
   rows.sort(key=lambda r: (order.index(r["group"]), -(r["edge_um"] or 0)))
   print(f"Off Edge marks: {len(marks)}; on locations linked above and below: {len(rows)} ("
         + ", ".join(f"{g}: {sum(r['group'] == g for r in rows)}" for g in order) + ")")
   for r in rows[:10]:
       print(f"  location {r['location']} ({r['type']} {r['structure']}), section {r['section']}: {r['group']},"
             f" {r['edge_um']} µm from the edge; linked locations {r['above_um']} µm above, {r['below_um']} µm below")
   with open("off-edge-marks-linked-both-ways.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["location"])
       w.writeheader()
       w.writerows(rows)
   print("work list: off-edge-marks-linked-both-ways.csv")
   ```

On RC1 it takes about two minutes the first time; each section's mosaic file (about 1 MB) is kept in `mosaics` for
the next run.

Example on RC1, checked 2026-12-07:

```text
Off Edge marks: 474; on locations linked above and below: 229 (inside: 117, touches the edge: 38, along the edge: 74)
  location 307472 (Cell 1620), section 285: inside, 90.5 µm from the edge; linked locations 91.3 µm above, 89.6 µm below
  location 1476540 (Postsynapse 30409), section 205: inside, 82.0 µm from the edge; linked locations 73.4 µm above, 78.2 µm below
  location 21317 (Cell 427), section 56: inside, 78.8 µm from the edge; linked locations 69.0 µm above, 50.3 µm below
  ...
work list: off-edge-marks-linked-both-ways.csv
```

The type names (`Cell`, `Postsynapse`) are RC1's; your volume prints its own. The first mark belongs to cell 1620:

% check: odata Locations(307472)?$select=ID,ParentID
```json
{"ID": 307472, "ParentID": 1620}
```

Each row of `off-edge-marks-linked-both-ways.csv`:

| Column | Means |
| --- | --- |
| `group` | `inside`: the marked shape stays more than `near_um` from the edge of the imaged area. `touches the edge`: the shape comes within `near_um` of the edge, but the process does not stay there on both sides. `along the edge`: the shape and at least one linked location above and one below are within `near_um` of the edge. |
| `edge_um` | µm from the marked shape to the edge of the imaged area. Negative: the shape reaches past the edge of the tiles. |
| `above_um`, `below_um` | The same for the nearest linked location above and below. Empty: that section has no mosaic in the VikingXML. |
| `outcome` | Empty; write what you did. |

`near_um` is 10 µm by default. Raise it if your volume's outermost tiles hold a wide band of empty resin.

## 2. Settle each mark

Work down the list from the top: `inside` first, then `touches the edge`, then `along the edge`. Changing a mark
changes another annotator's cell: check who is working on it first
([Work alongside other annotators](work-alongside-other-annotators.md)).

1. Press **F12**, type the `location` number and press **Enter**. Zoom out (**PgDn**) until you see the edge of the
   tiles, then back in.
2. Step two or three sections each way with **+** and **-**, and follow the process.
3. Decide, and fix:

   | What you see | What to do |
   | --- | --- |
   | The process lies in the tissue, away from the edge (`inside`) | A slip. Right double-click the location and click the checked **Off Edge** to clear it. |
   | The mark was set to point at a tear, fold or missing tiles on this section | Clear **Off Edge**. Write the damage in the cell's notes ([Label, tag and add notes](label-tag-and-note-a-structure.md)). If a branch is lost in the damage, tag that branch's last location **Untraceable** (**Shift+U**). |
   | A branch leaves this location and runs off the edge of the tiles, and has no location of its own | The cell is cut here. Either leave the mark, or trace the branch onto its own location and move the mark there ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)). |
   | The process runs along the edge, and on this section part of its profile is beyond the tiles | The cell is cut here. Leave the mark, and write `along the edge` in `outcome`. Your volume's convention decides whether every cut location carries a mark or only one per run; follow it. |
   | The process runs near the edge, but its whole profile is inside the tiles on this section | Not cut here. Clear **Off Edge**. If the process leaves the volume further on, mark the location where it does ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). |
   | You can't tell | Leave the mark, tag the location **Questionable** and say why in a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. A mark on a child structure (a synapse or gap junction half; `type` is not a cell type) is settled the same way.
   A contact half rarely runs along the edge, so far from the edge the mark is cleared.
5. Write what you did in the `outcome` column.
6. Run the script again. A cleared mark drops out of the list.

**Ctrl+Z** puts back a mark you cleared by mistake ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).

As an example of a run, RC1 cell 15976 carries **Off Edge** on 30 locations linked both ways, sections 176 to 212.
Most are within 10 µm of the edge (`along the edge`), and a few sit 15 to 28 µm in (`inside`). Settle each location
on its own: keep the marks where the profile reaches past the tiles, and clear those where it doesn't.

% check: odata Locations(1048960)?$select=ID,ParentID
```json
{"ID": 1048960, "ParentID": 15976}
```

## Limits

- **Tiles, not tissue.** The imaged area is where tiles were taken; the outermost tiles can hold resin or a fold, so
  the tissue edge can lie a few µm inside it. The step in Viking decides.
- **Holes count as inside.** A mark beside a hole of missing tiles inside the section is listed as `inside`. In
  Viking you see the black patch; treat it as damage (step 2, second row).
- **Grid and mesh mosaics only.** The script reads the tile transforms Nornir writes for a volume's final mosaics.
  A section shown with another transform type stops the script with the message in the table below.
- **A mosaic replaced after the marks were placed** puts every mark on that section in the wrong place against the
  tiles ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `requests.exceptions.HTTPError: 404 Client Error` on a `.mosaic` URL | The mosaic file named in the VikingXML is not on the image server. | Tell an operator the section number and the URL ([Report a bad section](report-a-bad-section.md)). |
| `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
| `ValueError: <url>: no grid or mesh tile transforms; this script reads only those` | That section is shown with another transform type. | Check that section's marks in Viking; tell an operator the section number. |
| Every mark on one section is `inside` | That section's annotations don't match its mosaic (a replaced mosaic). | Check with an operator before changing any mark. |

<!-- media wanted: RC1 cell 15976 on three neighbouring sections near 182, with the tile edge drawn and the Off Edge
locations ringed: the profile running along the edge and partly beyond it; made from the Tileset images and the
mosaic, as in this page's check. -->
