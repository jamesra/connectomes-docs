---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Docs RC, 2026-12-07 (operators' read-only check of every RC1 section: tile gaps come from tiles left out when the mosaic was built; most interior gaps are blank resin, section 125 among them; section 120's gap held tissue)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (IsUnverifiedTerminal: fewer than two links and no Terminal, Off Edge, Varicosity Cap or Untraceable)"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs (a section is shown with its transform marked UseForVolume, or its first transform if none is)"
  - "Viking-Net4.8:Clients/Viking/NGVV/ViewModels/VolumeViewModel.cs (ActiveVolumeTransform starts at DefaultVolumeTransform)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py (ParseGridTransform, ParseMeshTransform: tile points in mosaic space)"
  - "connectomes-docs:media/scripts/imaged_area.py (mosaic_urls, imaged_area, outline_and_holes, location_shape, to_volume)"
  - "connectomes-docs:media/scripts/volume_frame_check.py (Group, Grid.forward: mosaic to volume through a StosGroup's grid .stos)"
  - "connectomes-docs:source/reference/annotation-records.md (TypeCode; X, Y, Radius in mosaic pixels; Radius 0 for a point; MosaicShape; Tags)"
  - "connectomes-docs:source/how-to/find-off-edge-marks-placed-away-from-the-volumes-edge.md (the imaged-area method, now shared in imaged_area.py), recognise-damaged-and-missing-sections-while-tracing.md, report-a-bad-section.md, mark-the-ends-of-a-cell.md, choose-off-edge-or-untraceable.md (linked, not repeated)"
  - "connectomes-docs:source/tutorials/settle-one-cells-unmarked-ends.md (the open-end rule; one cell's ends)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (sections, Grid.mosaic, StosGroup SliceToVolume1)"
  - "RC1 mosaics:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/TEM/Grid.mosaic (every section; holes of missing tiles on sections 120 and 125 among others; 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations of top-level structures with fewer than two links on sections 119 to 126; MosaicShape; script run on sections 120 and 125 and on the whole volume, 2026-12-07)"
---

# Find cells whose tracing stops at a hole of missing tiles

A read-only list of the open ends of cells that sit at a hole of missing tiles inside a section, on the end's own
section or on the next section it points to, and what to do with each in Viking.

A section's imaged area is where its {term}`tile`s are. Where tiles are missing inside it, Viking shows a black patch
with tissue or resin all round it. A process that runs into such a hole is often left where it stops: on the next section
there is nothing to follow, and the annotator moves on. The cell then ends early, and its branches and synapses past
the hole are never traced. Unlike the outer edge of the volume, a hole is rarely where a process ends: past a tear it
comes out on the sections beyond, and under missing tissue it goes on. Where it does not come out, the end gets the
mark that says why (step 2).

## Tell a hole in the tissue from missing tissue

A gap in the tiles is one of two things. Look at the tiles round the black patch in Viking:

| What you see round the black patch | What it is | Report it? |
| --- | --- | --- |
| The tissue ends before the black: a band of bright, empty resin or a ragged tissue edge runs round it, inside the tiles | A hole in the section (a tear, or a space with no tissue). The tiles over it held only resin and were left out when the mosaic was built. | No. There was nothing to image. |
| Tissue runs right up to the black and is cut off along a straight line. **Section → Colorize Tiles** shows the line is a tile's edge. | Tiles of tissue were left out of the mosaic. | Yes, as a tile (mosaic) error ([Report a bad section or registration](report-a-bad-section.md)). |

Most gaps are holes in the tissue. In the RC1 example below, the gap on section 125 is resin, and the gap on
section 120 is tissue cut off at tile edges.

An open end here is a location of a cell with fewer than two links and no end mark: no **Terminal** or **Off Edge**,
no {term}`Untraceable` or {term}`Varicosity Cap` tag ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). Ends at the
outer edge of the tiles are in
[Find Off Edge marks placed away from the volume's edge](find-off-edge-marks-placed-away-from-the-volumes-edge.md).

## What the script finds

For each section you name, it reads the imaged area from the section's {term}`mosaic` (the union of the tiles'
outlines) and keeps the gaps inside it larger than `min_hole_um2`. Then it takes the open ends of cells on those
sections and on the sections next to them, and measures:

| Column | Means |
| --- | --- |
| `points` | The way the end points: `up` (towards higher section numbers, away from the location it is linked to), `down`, or `no links` (both ways are checked). |
| `hole_on` | Where the hole is: `this section` (the end's own section, measured in {term}`mosaic space`), or `section N, the next up` or `down` (the next section that exists, in the direction the end points, measured in {term}`volume space` through the current registration, as Viking shows it). |
| `hole_um` | Distance from the end's shape to the hole, in µm: from a circle's rim or an outline, from a point (radius 0), or from a line. 0: the shape touches the hole or lies over it. |
| `hole_size_um2` | The size of the hole, in µm². A tile on RC1 covers about 80 µm². |
| `edge_um` | Distance to the outer edge of the end's own section, for comparison. |

Ends within `near_um` of a hole (5 µm by default) are listed, nearest first.

## 1. List the ends

The script reads the volume's public {term}`OData` service, its {term}`VikingXML`, the mosaic files and the
registration files. It needs no account and no Viking, and it changes nothing.

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests shapely numpy
   ```

2. Download {download}`imaged_area.py <../../media/scripts/imaged_area.py>` and
   {download}`volume_frame_check.py <../../media/scripts/volume_frame_check.py>` into an empty folder.

3. Start `python` in that folder and paste the script. Put section numbers in `sections` to look for holes only on
   those; leave it empty (`[]`) for every section. For another volume, change `RC1` in `odata`, and `volume_xml` to
   the address under **Selected URL:** when you open the volume.

% check: run
```python
import csv
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import requests

import volume_frame_check
from imaged_area import imaged_area, location_shape, mosaic_urls, outline_and_holes, to_volume

volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
odata = "https://websvc.codepharm.net/RC1/OData"
sections = [120, 125]  # sections to look for holes on; [] for every section of the volume
near_um = 5       # an open end within this distance of a hole is listed
min_hole_um2 = 10 # smaller gaps between tiles are ignored
show = 10         # ends to print; every end goes to the file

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

def tag_names(xml):
    try:
        return {a.get("Name") for a in ET.fromstring(xml).iter("Attrib")} if xml else set()
    except ET.ParseError:  # a few old records hold a bare ";" instead of XML
        return set()

# 1. Each section's imaged area, and the holes of missing tiles inside it
urls = mosaic_urls(volume_xml)
present = sorted(urls)
um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel
check = [z for z in (sections or present) if z in urls]
with ThreadPoolExecutor(8) as pool:
    area = dict(zip(check, pool.map(lambda z: imaged_area(urls[z]), check)))
outline, holes = {}, {}
for z, a in area.items():
    outline[z], h = outline_and_holes(a, min_hole_um2 / um ** 2)
    if h:
        holes[z] = h
print(f"sections with holes of missing tiles: {len(holes)} of {len(area)} checked"
      + (f" ({', '.join(map(str, holes))})" if len(holes) <= 20 else ""))

def beside(z, step):  # the next section that exists, up (+1) or down (-1)
    i = present.index(z) + step
    return present[i] if 0 <= i < len(present) else None

# 2. Open ends of cells on those sections and on the sections next to them: fewer than two links, no Terminal or
#    Off Edge mark, no Untraceable or Varicosity Cap tag (the rule of Viking's IsUnverifiedTerminal column)
on = sorted(set(holes) | {n for z in holes for n in (beside(z, -1), beside(z, 1)) if n is not None})
LOC = {"$select": "ID,ParentID,Z,X,Y,Radius,TypeCode,Tags",
       "$expand": "Parent($select=Label),LocationLinksA($select=B;$expand=LocationB($select=Z)),"
                  "LocationLinksB($select=A;$expand=LocationA($select=Z))"}
ends = []
for zs in batches(on):
    for l in get_all("Locations", **LOC, **{"$filter": f"Z in ({zs}) and Parent/ParentID eq null"
                                                      " and Terminal eq false and OffEdge eq false"}):
        if (len(l["LocationLinksA"]) + len(l["LocationLinksB"]) < 2
                and not tag_names(l["Tags"]) & {"Untraceable", "Varicosity Cap"}):
            ends.append(l)
wkt = {}
for ids in batches(l["ID"] for l in ends if l["TypeCode"] not in (0, 1)):
    for r in get_all("Locations", **{"$filter": f"ID in ({ids})", "$select": "ID,MosaicShape"}):
        wkt[r["ID"]] = r["MosaicShape"]["Geometry"]["WellKnownText"]

# 3. How near each end lies to a hole: on its own section (mosaic space), or on the next section it points to
#    (both mapped into volume space through the volume's first transform group, as Viking shows them by default)
root = ET.fromstring(requests.get(volume_xml, timeout=120).content)
group = volume_frame_check.Group(requests.Session(), root.get("path").rstrip("/"), next(root.iter("StosGroup")))
mapped = {}

def holes_in_volume(n):
    if n not in mapped:
        t = group.transform(n)
        mapped[n] = [to_volume(t, h) for h in holes[n]] if t else []
    return mapped[n]

rows = []
for e in ends:
    z = int(e["Z"])
    shape = location_shape(e, wkt.get(e["ID"]))
    linked = [k["LocationB"]["Z"] for k in e["LocationLinksA"]] + [k["LocationA"]["Z"] for k in e["LocationLinksB"]]
    steps = [+1] if linked and all(n < z for n in linked) else [-1] if linked else [-1, +1]
    found = []  # (µm to the hole, which section, hole size)
    if z in holes:
        h = min(holes[z], key=shape.distance)
        found.append((shape.distance(h) * um, "this section", h.area * um ** 2))
    for step in steps:
        n = beside(z, step)
        if n in holes and group.transform(z) is not None and holes_in_volume(n):
            v = to_volume(group.transform(z), shape)
            h = min(holes_in_volume(n), key=v.distance)
            found.append((v.distance(h) * um, f"section {n}, the next {'up' if step > 0 else 'down'}", h.area * um ** 2))
    if not found:
        continue
    hole_um, where, size = min(found)
    if hole_um > near_um:
        continue
    edge_um = outline[z].boundary.distance(shape) * um if z in outline else None
    rows.append({"cell": e["ParentID"], "label": (e["Parent"]["Label"] or "").strip(), "location": e["ID"],
                 "section": z, "points": "up" if steps == [1] else "down" if steps == [-1] else "no links",
                 "hole_on": where, "hole_um": round(hole_um, 1), "hole_size_um2": round(size),
                 "edge_um": "" if edge_um is None else round(edge_um, 1), "outcome": ""})

rows.sort(key=lambda r: (r["hole_um"], r["section"]))
print(f"open ends within {near_um} µm of a hole: {len(rows)} on {len({r['cell'] for r in rows})} cells")
for r in rows[:show]:
    print(f"  cell {r['cell']}: location {r['location']}, section {r['section']}, points {r['points']};"
          f" hole on {r['hole_on']}, {r['hole_um']} µm away, {r['hole_size_um2']} µm²")
with open("open-ends-at-holes.csv", "w", newline="", encoding="utf-8") as out:
    w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
    w.writeheader()
    w.writerows(rows)
print("work list: open-ends-at-holes.csv")
```

Each section's mosaic file is downloaded once (about 1 MB on RC1) into `mosaics`. A few sections take seconds; every
section of RC1 takes a few minutes the first time.

Example on RC1 for sections 120 and 125, checked 2026-12-07:

```text
sections with holes of missing tiles: 2 of 2 checked (120, 125)
open ends within 5 µm of a hole: 15 on 11 cells
  cell 24947: location 405848, section 121, points down; hole on section 120, the next down, 0.0 µm away, 496 µm²
  cell 5402: location 1289600, section 121, points down; hole on section 120, the next down, 0.0 µm away, 496 µm²
  cell 5402: location 1289601, section 121, points down; hole on section 120, the next down, 0.0 µm away, 496 µm²
  cell 128193: location 1281915, section 125, points down; hole on this section, 0.0 µm away, 468 µm²
  cell 463: location 602769, section 126, points down; hole on section 125, the next down, 0.0 µm away, 424 µm²
  ...
work list: open-ends-at-holes.csv
```

The first end listed belongs to cell 24947:

% check: odata Locations(405848)?$select=ID,ParentID
```json
{"ID": 405848, "ParentID": 24947}
```

Over every section of RC1 on the same day, most ends the list found were at a hole on the next section, not on
their own: the process was traced up to the hole and stopped there.

<!-- media wanted: RC1 section 120 at downsample 128 with the tile outline and its hole drawn on, beside section 121
with the open ends of the list marked; made by a script from the Tileset level 128 images, the mosaics and the work
list, as in this page's check. -->

## 2. Settle each end

Work down `open-ends-at-holes.csv` from the top. Settling an end changes a cell: if it isn't yours, check who is
working on it first ([Work alongside other annotators](work-alongside-other-annotators.md)).

1. Press **F12**, type the `location` number and press **Enter**.
2. Step towards the hole with **+** or **-** (the way `points` says). Zoom out (**PgDn**) until you see the black
   patch and the tissue round it, and decide which kind of gap it is ("Tell a hole in the tissue from missing
   tissue" above).
3. Step on past the hole, one section at a time, and look for the process near where it went in.
4. Decide, and write what you did in the `outcome` column:

   | What you see | What to do |
   | --- | --- |
   | The process comes out on a section past the hole | Trace on: go back to the end (**F12**), step to that section, put the mouse on the process and press **Enter**; Viking links the new location to the end across the hole ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section"). Say in the cell's notes which section had the hole. Trace on to the real end. |
   | The hole is on the end's own section and the process goes on in the tissue beside it | Trace on, on this section and the next ones, round the hole. |
   | Several processes of the same size come out past the hole and you can't tell which is yours | Leave the end open, tag the location **Questionable** (**Shift+Q**) and say in a note which hole and which candidates ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |
   | The process doesn't come out on any section you can reach, or the next sections are damaged too | Tag the location **Untraceable** (**Shift+U**), with a note naming the section with the hole ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). Not **Off Edge**: the process does not leave the volume there. |
   | The process ends in a tip before the hole | Mark **Terminal** (**Shift+X**) ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |
   | The black patch is not on the section you see in Viking, or tissue shows where the list says there is none | The mosaic Viking shows and the list disagree. Tell the operators ([Report a bad section or registration](report-a-bad-section.md)). |

5. Report a gap only where tissue is cut off at a straight tile edge, once per gap, with its section and a position
   (**Ctrl+C**) ([Report a bad section or registration](report-a-bad-section.md)). A hole in the tissue needs no
   report. Don't wait for an answer before tracing past the gap.
6. Run the script again with the same `sections`. An end you traced on, marked or tagged drops out; a new end of a
   branch you traced on appears if it is near a hole too.

```{note}
In older cells drawn with circles you may meet Hopscotch: circles that step back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). Next to a hole its last circle can show as an
open end although the process goes on sideways. Trace it on with an outline round the whole profile.
```

## Limits

- **Missing tiles only.** A tile that is in the mosaic but black or blank is part of the imaged area and is not
  found. Look at the section in Viking.
- **The next section only.** A process that stops two sections before a hole is not listed.
- **Grid and mesh mosaics, grid registrations only.** The script reads the tile transforms Nornir writes for a
  volume's final mosaics and the grid registration files of the volume's first {term}`StosGroup`. Ends whose
  section has no such registration are checked on their own section only.
- **Corrections are not applied.** Viking can shift the view by a {term}`correction set`
  ([Section corrections for annotators](../explanation/section-corrections-for-annotators.md)); the script uses the
  registration alone, so a distance of a few µm on the next section is approximate.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'imaged_area'` | The two downloaded files are not in the folder where `python` started. | Download them into that folder (step 1). |
| `ValueError: <url>: no grid or mesh tile transforms; this script reads only those` | A section is shown with another transform type. | Leave that section out of `sections`, and check its ends in Viking. |
| `requests.exceptions.HTTPError: 404 Client Error` on a `.mosaic` URL | The mosaic file named in the VikingXML is not on the image server. | Tell an operator the section number and the URL ([Report a bad section or registration](report-a-bad-section.md)). Leave the section out meanwhile. |
| `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
| `sections with holes of missing tiles: 0` | None of the sections has a gap larger than `min_hole_um2` inside its tiles. | Nothing to do on those sections; try `[]` for the whole volume. |
