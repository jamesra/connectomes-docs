---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge: the structure leaves the volume at this location)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, ContextMenu_OnOffEdge: the menu item turns the mark on and off)"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs (a section is shown with its transform marked UseForVolume, or its first transform if none is)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py (ParseGridTransform, ParseMeshTransform: the variable parameters hold each tile point's position in the mosaic)"
  - "connectomes-docs:source/reference/viking/server/server/viking_volume_xml.rst (Section, Transform, UseForVolume)"
  - "connectomes-docs:source/reference/annotation-records.md (X, Y in mosaic space; 0 for lines; Radius 0 for a point)"
  - "connectomes-docs:source/how-to/choose-off-edge-or-untraceable.md, recognise-damaged-and-missing-sections-while-tracing.md, find-cells-whose-end-marks-contradict-children-beyond-them.md, estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number, Path, Transform UseForVolume)"
  - "RC1 mosaics:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/TEM/Grid.mosaic (tile grids of every section with an Off Edge mark; all 1835 circles on section 112 fall inside its tiles; 2026-12-07)"
  - "RC1 tiles:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/TEM/Quantized/Tileset/128/ (overviews of sections 56 and 112 with the tile outline and the Off Edge marks drawn on; 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations with OffEdge true, with Parent and LocationLinksA/B expanded; MosaicShape of the line marks; script run on sections 56, 112 and 115 and on the whole volume, 2026-12-07)"
---

# Find Off Edge marks placed away from the volume's edge

A read-only script that measures how far each **Off Edge** mark lies inside its section's imaged area, lists the ones
far from any edge, and what to do with each in Viking.

**Off Edge** on a location says the process leaves the volume there
([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). Analyses take it at its word: a cell with an
Off Edge mark is counted as cut by the volume, and its field and partner counts are read as incomplete
([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)).
A mark set deep inside the tissue is wrong in one of three ways: the process goes on, it was lost at damage and should
be **Untraceable**, or it ends in a tip and should be **Terminal**. Each case changes the cell's length and the
synapses it can still have.

## What the script measures

A section's **imaged area** is where its tiles are. The script reads it from the {term}`mosaic` Viking shows the
section with: the section's transform marked `UseForVolume` in the volume's {term}`VikingXML` (or its first transform
if none is). Each tile's outline in that mosaic is the hull of its grid points; the union of the outlines is the
imaged area. A gap inside the union is a hole of missing tiles.

The marks are stored in the same {term}`mosaic space`
([Annotation records](../reference/annotation-records.md)), so the comparison needs no registration and is not
affected by stale volume positions. For each mark:

| Column | Means |
| --- | --- |
| `inside_um` | Distance from the mark's shape to the outer edge of the imaged area, in µm: from a circle's or an outline's rim (centre minus radius), from a point (radius 0), or from the nearest point of a line. Negative: the centre is outside the tiles. |
| `hole_um` | The same distance to the nearest hole of missing tiles, if the section has one. |
| `where` | `end section` (the volume's first or last section, where a process can leave through the top or bottom), `at the edge` (within `far_um`), `at missing tiles` (far from the edge, but within `far_um` of a hole), or `far inside`. |
| `links` | Which sections the marked location is linked to: `above and below` (the process goes on both ways, so this is no end), `one side`, or `none`. |
| `no_section` | The neighbouring section numbers the volume does not have. A mark beside a missing section is often a process someone stopped at the gap. |

`far_um` is 25 µm by default. An edge mark is rarely right on the edge of the tiles: the outermost tiles can hold
folded or empty resin, and the mark sits on the last location the annotator could place, while the process may leave
on the next section, which the registration shifts. The script prints where half and nine in ten of your marks lie;
set `far_um` above the second figure if most of the volume's marks are further in.

## 1. List the marks

The script reads the volume's public {term}`OData` service, its VikingXML and the mosaic files. It needs no account
and no Viking, and it changes nothing.

1. Install the two packages it needs:

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume. Put section numbers in
   `sections` to check only those; leave it empty (`[]`) for every section with an Off Edge mark.

   % check: run
   ```python
   import csv
   import re
   import xml.etree.ElementTree as ET
   from concurrent.futures import ThreadPoolExecutor
   from pathlib import Path

   import requests
   from shapely.geometry import LineString, MultiPoint, Point, Polygon
   from shapely.ops import unary_union

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   sections = [56, 112, 115]  # section numbers to check; [] for every section with an Off Edge mark
   far_um = 25        # a mark whose shape stays more than this inside the imaged area is listed
   cache = Path("mosaics")  # the mosaic files are kept here, so the next run is quick
   show = 10          # marks to print; every mark goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def batches(ids):  # the service refuses longer lists than 100 numbers
       ids = sorted(ids)
       for i in range(0, len(ids), 100):
           yield ",".join(map(str, ids[i:i + 100]))

   def attr(e, name):  # older VikingXML files spell attributes in lower case
       return e.get(name) or e.get(name[0].lower() + name[1:])

   # 1. The volume's sections, and the mosaic Viking shows each one with, as Viking picks it: the transform with
   #    UseForVolume="true", or the section's first transform if none has it
   root = ET.fromstring(requests.get(volume_xml, timeout=120).content)
   base = attr(root, "Path").rstrip("/")
   mosaic_url = {}
   for s in root.iter():
       if s.tag.lower() == "section":
           z = int(attr(s, "Number"))
           for t in s:
               if t.tag.lower() == "transform" and (z not in mosaic_url or (attr(t, "UseForVolume") or "").lower() == "true"):
                   mosaic_url[z] = f"{base}/{attr(s, 'Path')}/{attr(t, 'Path')}"
   first, last = min(mosaic_url), max(mosaic_url)
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per mosaic pixel
   type_name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   # 2. The Off Edge marks, with their structure's type and the sections of their linked locations
   LOC = {"$select": "ID,ParentID,Z,X,Y,Radius,TypeCode",
          "$expand": "Parent($select=TypeID),LocationLinksA($select=B;$expand=LocationB($select=Z)),"
                     "LocationLinksB($select=A;$expand=LocationA($select=Z))"}
   if sections:
       marks = []
       for zs in batches(sections):
           marks += get_all("Locations", **LOC, **{"$filter": f"OffEdge eq true and Z in ({zs})"})
   else:
       marks = get_all("Locations", **LOC, **{"$filter": "OffEdge eq true"})

   # A line (types 3, 5, 7) has no X, Y: read its points
   lines = {m["ID"] for m in marks if m["TypeCode"] in (3, 5, 7)}
   points = {}
   for ids in batches(lines):
       for r in get_all("Locations", **{"$filter": f"ID in ({ids})", "$select": "ID,MosaicShape"}):
           wkt = r["MosaicShape"]["Geometry"]["WellKnownText"]
           points[r["ID"]] = [tuple(map(float, p.split())) for p in re.findall(r"-?[\d.]+ -?[\d.]+", wkt)]

   def shape_of(m):
       """The mark's shape on its section, and the radius to take off its centre (0 for a point or a line)."""
       if m["ID"] in points:
           xy = points[m["ID"]]
           return (LineString(xy) if len(xy) > 1 else Point(xy[0])), 0.0
       return Point(m["X"], m["Y"]), m["Radius"]  # a circle, an outline, or a point (Radius 0)

   # 3. Each section's imaged area: the union of its tiles' outlines in the mosaic
   def imaged_area(z):
       url = mosaic_url[z]
       file = cache / url.split("/", 3)[3].replace("/", "_")
       if not file.exists():
           cache.mkdir(exist_ok=True)
           r = requests.get(url, timeout=300)
           r.raise_for_status()
           file.write_bytes(r.content)
       tiles = []
       for line in file.read_text().splitlines():
           kind, _, rest = line.partition(" ")
           if kind not in ("GridTransform_double_2_2", "MeshTransform_double_2_2"):
               continue
           vp = [float(v) for v in rest.split(" fp ")[0].split()[2:]]
           # Grid: the mosaic X, Y of each grid point. Mesh: tile X, Y (0 to 1), then mosaic X, Y, for each point
           xy = list(zip(vp[0::2], vp[1::2])) if kind.startswith("Grid") else list(zip(vp[2::4], vp[3::4]))
           tiles.append(MultiPoint(xy).convex_hull)
       if not tiles:
           raise ValueError(f"{url}: no grid or mesh tile transforms; this script reads only those")
       return unary_union(tiles)

   wanted = sorted({m["Z"] for m in marks if m["Z"] in mosaic_url})
   with ThreadPoolExecutor(8) as pool:
       area = dict(zip(wanted, pool.map(imaged_area, wanted)))

   # 4. How far inside the imaged area each mark is, and how near a hole of missing tiles
   rows = []
   for m in marks:
       z = m["Z"]
       if z not in area:
           continue
       shape, r = shape_of(m)
       parts = getattr(area[z], "geoms", [area[z]])
       outline = unary_union([Polygon(p.exterior) for p in parts])  # the imaged area with its holes filled
       inside_um = (outline.boundary.distance(shape) - r) * um
       if not outline.covers(shape.centroid):
           inside_um = -inside_um
       holes = [Polygon(h) for p in parts for h in p.interiors]
       hole_um = min((h.boundary.distance(shape) - r) * um for h in holes) if holes else None
       if z in (first, last):
           where = "end section"
       elif inside_um <= far_um:
           where = "at the edge"
       elif hole_um is not None and hole_um <= far_um:
           where = "at missing tiles"
       else:
           where = "far inside"
       linked = [k["LocationB"]["Z"] for k in m["LocationLinksA"]] + [k["LocationA"]["Z"] for k in m["LocationLinksB"]]
       links = ("above and below" if any(n > z for n in linked) and any(n < z for n in linked)
                else "one side" if any(n != z for n in linked) else "none")
       rows.append({"location": m["ID"], "structure": m["ParentID"],
                    "type": type_name.get(m["Parent"]["TypeID"], m["Parent"]["TypeID"]), "section": z,
                    "where": where, "inside_um": round(inside_um, 1),
                    "hole_um": "" if hole_um is None else round(hole_um, 1), "links": links,
                    "no_section": ",".join(str(n) for n in (z - 1, z + 1) if first < n < last and n not in mosaic_url),
                    "outcome": ""})

   order = {"far inside": 0, "at missing tiles": 1, "at the edge": 2, "end section": 3}
   rows.sort(key=lambda r: (order[r["where"]], -r["inside_um"]))
   depth = sorted(r["inside_um"] for r in rows if r["where"] != "end section")
   print(f"Off Edge marks: {len(rows)} on {len(area)} sections; "
         + ", ".join(f"{w}: {sum(r['where'] == w for r in rows)}" for w in order))
   if depth:
       print(f"half of them lie within {depth[len(depth) // 2]} µm of the edge of the imaged area,"
             f" nine in ten within {depth[len(depth) * 9 // 10]} µm")
   for r in [r for r in rows if order[r["where"]] < 2][:show]:
       print(f"  location {r['location']} ({r['type']} {r['structure']}), section {r['section']}: {r['where']},"
             f" {r['inside_um']} µm in; linked {r['links']}"
             + (f"; the volume has no section {r['no_section']}" if r["no_section"] else ""))
   with open("off-edge-marks-inside.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["location"])
       w.writeheader()
       w.writerows(rows)
   print("work list: off-edge-marks-inside.csv")
   ```

Each section's mosaic file is downloaded once (about 1 MB on RC1) into `mosaics`. Every section of RC1 takes a few
minutes the first time; a few sections, seconds.

Example on RC1 for sections 56, 112 and 115, checked 2026-12-07:

```text
Off Edge marks: 18 on 3 sections; far inside: 7, at missing tiles: 10, at the edge: 1, end section: 0
half of them lie within 66.8 µm of the edge of the imaged area, nine in ten within 78.8 µm
  location 1461974 (Cell 170952), section 115: far inside, 104.2 µm in; linked one side; the volume has no section 116
  location 21317 (Cell 427), section 56: far inside, 78.8 µm in; linked above and below; the volume has no section 55
  location 19959 (Cell 421), section 56: far inside, 74.7 µm in; linked above and below; the volume has no section 55
  ...
work list: off-edge-marks-inside.csv
```

These three sections were picked to show the cases; over all of RC1 on the same day, half of the Off Edge marks lay
within 9 µm of the edge of the imaged area and nine in ten within 25 µm. The type names (`Cell`) are RC1's; your
volume prints its own. The first mark belongs to cell 170952:

% check: odata Locations(1461974)?$select=ID,ParentID
```json
{"ID": 1461974, "ParentID": 170952}
```

<!-- media wanted: the downsample-128 overview of RC1 section 56 with the tile outline and its Off Edge marks drawn on
(the marks run along the tear and round the holes of missing tiles), beside section 112 with its one mark near the
west edge; made by a script from the Tileset level 128 images and the mosaic, as in this page's check. -->

## 2. Settle each mark

Work down `off-edge-marks-inside.csv` from the top: `far inside` first, then `at missing tiles`. Changing a mark
changes another annotator's cell: check who is working on it first
([Work alongside other annotators](work-alongside-other-annotators.md)).

1. Press **F12**, type the `location` number and press **Enter**. Look at the process on this section, and step two
   or three sections each way with **+** and **-**.
2. Zoom out (**PgDn**) to see where the section's edge is, and whether the section is torn, folded or has a black
   patch of missing tiles there.
3. Decide, and fix:

   | What you see | What to do |
   | --- | --- |
   | `links` is `above and below`: the process goes on through this location | Not an end. Right double-click the location and click the checked **Off Edge** to clear it. If the mark was set to point at damage on this section, write that in the cell's notes instead ([Label, tag and add notes](label-tag-and-note-a-structure.md)). |
   | The process stops at a missing section (`no_section`) or a damaged one, and goes on beyond it | Clear **Off Edge** and carry the cell across the gap ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section"). |
   | The process runs into a hole of missing tiles or a tear, and you can't pick it up on any section beyond | Clear **Off Edge** and tag the location **Untraceable** (**Shift+U**), with a note naming the section and the damage ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). Report the missing tiles ([Report a bad section](report-a-bad-section.md)). |
   | The process ends in a tip you can see | Clear **Off Edge** and mark **Terminal** (**Shift+X**) ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |
   | The tissue is good and the process goes on | Clear **Off Edge** and trace on, with outlines ([Draw outlines](draw-outlines-pen-and-segmentation.md)). Mark the real end where it stops. |
   | The process really does reach the edge here (the imaged area is wider than the tissue on this section) | Leave the mark. Write `edge of tissue` in `outcome`. |
   | You can't tell | Leave the mark, tag the location **Questionable** and say why in a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. A mark on a child structure (a synapse or gap junction half, `type` is not a cell type) is settled the same way;
   far from the edge, the contact ends where the half's last location is, so the mark is cleared.
5. Write what you did in the `outcome` column.
6. Run the script again with the same `sections`. A cleared mark drops out of the list.

When you clear an Off Edge mark and the process goes on, check the cell for children past the old end
([Find cells whose end marks contradict children beyond them](find-cells-whose-end-marks-contradict-children-beyond-them.md)).

## Limits

- **Tiles, not tissue.** The imaged area is where tiles were taken. Where the outermost tiles hold resin or a fold,
  the tissue ends inside them, and a right mark there shows a few µm in. `far_um` covers that; the step in Viking
  decides.
- **Black tiles are not holes.** A tile that is in the mosaic but black (a failed capture) is part of the imaged
  area. The script sees only tiles missing from the mosaic. Look at the section in Viking.
- **Grid and mesh mosaics only.** The script reads the tile transforms Nornir writes for a volume's final mosaics.
  A section shown with another transform type stops the script with the message in the table below.
- **A mosaic replaced after the marks were placed.** If an operator replaced a section's mosaic and the annotations
  were not moved with it, the marks and the tiles no longer match
  ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `ValueError: <url>: no grid or mesh tile transforms; this script reads only those` | The section is shown with another transform type. | Leave that section out of `sections`, and check its marks in Viking. |
| `requests.exceptions.HTTPError: 404 Client Error` on a `.mosaic` URL | The mosaic file named in the VikingXML is not on the image server. | Tell an operator the section number and the URL ([Report a bad section](report-a-bad-section.md)). Leave the section out meanwhile. |
| `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
| A mark listed `far inside` sits at the edge of the tissue in Viking | The outermost tiles of that section hold empty resin, or `far_um` is too small for your volume. | Write `edge of tissue` in `outcome`; raise `far_um` if many marks are like this. |
| Every mark on one section is listed | The section's mosaic does not match its annotations (a replaced mosaic). | Check with an operator before changing any mark. |
