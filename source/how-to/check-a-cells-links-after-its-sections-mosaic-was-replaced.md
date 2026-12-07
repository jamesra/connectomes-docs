---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Viking:Clients/VikingAU/MosaicRemap.cs (NewCellOverlaps: the move's report lists new overlaps between different cells on the section; it does not compare a location with the locations it is linked to on other sections)"
  - "Viking-Net4.8:.cursor/rules/annotation-volume-geometry.mdc (Viking draws every location from its mosaic shape through the current transform; stored volume positions are a cache)"
  - "Viking-Net4.8:Clients/Viking/NGVV/ViewModels/VolumeViewModel.cs (ActiveVolumeTransform starts at DefaultVolumeTransform)"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs (a section is shown with its transform marked UseForVolume, or its first transform if none is)"
  - "connectomes-docs:media/scripts/imaged_area.py (mosaic_urls, imaged_area, location_shape, to_volume)"
  - "connectomes-docs:media/scripts/volume_frame_check.py (Group, Grid.forward: mosaic to volume through a StosGroup's grid .stos, as Viking's GridTransformHelper builds the triangles)"
  - "connectomes-docs:source/reference/annotation-records.md (TypeCode; X, Y, Radius in mosaic pixels; Radius 0 for a point; MosaicShape; LocationLinks A < B)"
  - "connectomes-docs:source/how-to/check-your-cells-after-a-section-was-rebuilt-or-remapped.md, replace-a-section-mosaic.md, recover-edits-made-while-a-sections-mosaic-was-being-replaced.md, explanation/keeping-annotations-safe-while-rebuilding.md, explanation/section-corrections-for-annotators.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (sections, Grid.mosaic, StosGroup SliceToVolume1)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations of cells 382, 514 and 5048 on sections 57 to 63 with LocationLinksA; MosaicShape; script run 2026-12-07)"
---

# Check a cell's links after its section's mosaic was replaced

A read-only script, and what to look at in Viking, to check that the cells you own still run straight through a
section after an operator rebuilt its {term}`mosaic` and moved its annotations: each linked pair of locations still
meets, and each shape still sits on the section's tiles.

This page is the per-cell check. What the move does to the section, when to reopen Viking, and the lists the
operators hand on (skipped, clipped, deleted, overlapping) are in
[Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md);
edits made during the move are in
[Recover edits made while a section's mosaic was being replaced](recover-edits-made-while-a-sections-mosaic-was-being-replaced.md).
The operators' steps are in [Replace a section's mosaic](replace-a-section-mosaic.md), and why annotations can move
with their tiles in
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md).

Why it matters: a {term}`location link` says "the same process, on the next section". If the move put a location
beside the process, the link now joins two different profiles: the cell's skeleton takes a sideways step, and a
synapse placed on that branch can end up counted on the wrong neighbour. The move's own report compares cells on the
one section with each other; it does not compare a location with the locations it is linked to on the sections
above and below. That is what this check adds.

## What the script checks

| Check | How | Listed when |
| --- | --- | --- |
| On the tiles | The location's shape on the replaced section against the section's imaged area: the union of its {term}`tile` outlines in the new mosaic, in {term}`mosaic space`, so no registration is involved. | More than 1 % of an outline or circle lies outside the tiles, or a point lies outside. |
| Links meet | Both shapes of each link to another section, mapped into {term}`volume space` through the current registration of each section (the volume's first {term}`StosGroup`, the transform Viking opens with). | The two shapes lie more than `apart_um` apart (0.5 µm by default). |
| Comparison | The same link check on the cells' links between other sections up to `around` sections away. | Printed as a count, so you can see how often the cells' links miss each other anyway. |

The script maps the shapes from their stored mosaic positions itself, so it shows what Viking shows. It does not
read the stored volume positions, which the operators refresh only after the last registration fix.

Shapes are compared as they are stored: an outline by its outer ring, a circle as a circle, and a point (radius 0) or
a line by its distance alone. Two circles on a thin process often only touch; that is why a link is listed by the
gap between the shapes, not by missing overlap.

## 1. Run the check

You need Python 3 and the numbers of your cells
([List the cells you have claimed or left open](list-the-cells-you-have-claimed-or-left-open.md)). The script reads
the volume's public {term}`OData` service, its {term}`VikingXML`, the section's mosaic and the registration files.
It needs no account and changes nothing.

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests shapely numpy
   ```

2. Download {download}`imaged_area.py <../../media/scripts/imaged_area.py>` and
   {download}`volume_frame_check.py <../../media/scripts/volume_frame_check.py>` into an empty folder.

3. Start `python` in that folder and paste the script. Set `section` to the section the operators named, and `cells`
   to your cells' numbers. For another volume, change `RC1` in `odata`, and `volume_xml` to the address under
   **Selected URL:** when you open the volume.

% check: run
```python
import csv
import statistics
import xml.etree.ElementTree as ET

import requests

import volume_frame_check
from imaged_area import imaged_area, location_shape, mosaic_urls, to_volume

volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
odata = "https://websvc.codepharm.net/RC1/OData"
section = 60       # the section whose mosaic was replaced
cells = [382, 514, 5048]  # your cells: their structure numbers
apart_um = 0.5     # linked shapes further apart than this in the volume are listed
around = 3         # also check the cell's links up to this many sections away, for comparison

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

# 1. The section's imaged area, and the volume's first transform group (what Viking shows by default)
urls = mosaic_urls(volume_xml)
um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel
tiles = imaged_area(urls[section])
root = ET.fromstring(requests.get(volume_xml, timeout=120).content)
group = volume_frame_check.Group(requests.Session(), root.get("path").rstrip("/"), next(root.iter("StosGroup")))

# 2. The cells' locations on the section and the sections round it, with their links
lo, hi = section - around, section + around
locs = {}
for ids in batches(cells):
    for l in get_all("Locations", **{"$filter": f"ParentID in ({ids}) and Z ge {lo} and Z le {hi}",
                                     "$select": "ID,ParentID,Z,X,Y,Radius,TypeCode",
                                     "$expand": "LocationLinksA($select=B)"}):
        locs[l["ID"]] = l
wkt = {}
for ids in batches(i for i, l in locs.items() if l["TypeCode"] not in (0, 1)):
    for r in get_all("Locations", **{"$filter": f"ID in ({ids})", "$select": "ID,MosaicShape"}):
        wkt[r["ID"]] = r["MosaicShape"]["Geometry"]["WellKnownText"]
shape = {i: location_shape(l, wkt.get(i)) for i, l in locs.items()}
volume = {}

def in_volume(i):
    if i not in volume:
        t = group.transform(int(locs[i]["Z"]))
        volume[i] = to_volume(t, shape[i]) if t else None
    return volume[i]

def areal(g):
    return g.area > 0

rows, base_n, base_bad, shifts = [], 0, 0, []
# 3. Each location on the section: is its shape on the tiles?
for i, l in locs.items():
    if int(l["Z"]) != section:
        continue
    s = shape[i]
    off = (1 - s.intersection(tiles).area / s.area) if areal(s) else (0.0 if tiles.covers(s) else 1.0)
    if off > 0.01:
        rows.append({"cell": l["ParentID"], "location": i, "section": section, "check": "off the tiles",
                     "linked_to": "", "linked_section": "", "overlap": "", "gap_um": "",
                     "value": f"{off:.0%} outside", "outcome": ""})

# 4. Each link: do the two shapes overlap in the volume?
for i, l in locs.items():
    for k in l["LocationLinksA"]:
        j = k["B"]
        if j not in locs:
            continue
        a, b = in_volume(i), in_volume(j)
        if a is None or b is None:
            continue
        overlap = a.intersection(b).area / min(a.area, b.area) if areal(a) and areal(b) else None
        ok = a.distance(b) * um <= apart_um
        za, zb = int(l["Z"]), int(locs[j]["Z"])
        if section in (za, zb):
            here, there = (i, j) if za == section else (j, i)
            shifts.append(((volume[here].centroid.x - volume[there].centroid.x) * um,
                           (volume[here].centroid.y - volume[there].centroid.y) * um))
            if not ok:
                rows.append({"cell": l["ParentID"], "location": here, "section": section, "check": "link apart",
                             "linked_to": there, "linked_section": int(locs[there]["Z"]),
                             "overlap": "" if overlap is None else round(overlap, 2),
                             "gap_um": round(a.distance(b) * um, 2), "value": "", "outcome": ""})
        else:
            base_n += 1
            base_bad += not ok

on = sum(1 for l in locs.values() if int(l["Z"]) == section)
apart = [r for r in rows if r["check"] == "link apart"]
print(f"section {section}, cells {', '.join(map(str, cells))}: {on} locations, {len(shifts)} links to other sections")
print(f"  off the tiles: {sum(r['check'] == 'off the tiles' for r in rows)}")
print(f"  links whose shapes lie more than {apart_um} µm apart: {len(apart)} of {len(shifts)}"
      f"; on the cells' other links within {around} sections: {base_bad} of {base_n}")
if shifts:
    dx, dy = statistics.median(s[0] for s in shifts), statistics.median(s[1] for s in shifts)
    print(f"  median offset of the section's shapes from their linked shapes: {dx:.2f}, {dy:.2f} µm (x, y)")
    if (dx * dx + dy * dy) ** 0.5 > apart_um and len(apart) > len(shifts) / 2:
        print("  most links are apart by one common offset: the section is not registered to its neighbours yet")
for r in rows:
    print(f"  cell {r['cell']}, location {r['location']}: {r['check']}"
          + (f" from location {r['linked_to']} on section {r['linked_section']}, {r['gap_um']} µm" if r["linked_to"]
             else f", {r['value']}"))
with open(f"links-after-remap-{section}.csv", "w", newline="", encoding="utf-8") as out:
    w = csv.DictWriter(out, fieldnames=["cell", "location", "section", "check", "linked_to", "linked_section",
                                        "overlap", "gap_um", "value", "outcome"])
    w.writeheader()
    w.writerows(rows)
print(f"work list: links-after-remap-{section}.csv")
```

Example on RC1, run 2026-12-07 for three cells on section 60. That section was not replaced; this is what a section
whose cells run straight through looks like:

```text
section 60, cells 382, 514, 5048: 31 locations, 63 links to other sections
  off the tiles: 0
  links whose shapes lie more than 0.5 µm apart: 3 of 63; on the cells' other links within 3 sections: 8 of 121
  median offset of the section's shapes from their linked shapes: 0.03, 0.03 µm (x, y)
  cell 382, location 842832: link apart from location 842830 on section 59, 1.28 µm
  cell 382, location 842896: link apart from location 842834 on section 61, 1.0 µm
  cell 514, location 1388835: link apart from location 1383701 on section 59, 0.53 µm
work list: links-after-remap-60.csv
```

The first location listed belongs to cell 382:

% check: odata Locations(842832)?$select=ID,ParentID
```json
{"ID": 842832, "ParentID": 382}
```

## 2. Read the summary

| What the summary shows | What it means | What to do |
| --- | --- | --- |
| Few links apart, about the same share as on the other sections, offset near 0 | The move kept your cells on their processes. | Look at the listed links in step 3; most are thin or slanted processes that were apart before the move too. |
| `most links are apart by one common offset` | The section's tissue and annotations moved together, but the section is not yet registered to its neighbours again. | Nothing to fix on your cells. Wait until the operators re-register the section, reopen the volume and run the check again ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md), "Expect two later steps"). |
| Many more links apart than on the other sections, with no common offset | Parts of the section moved by different amounts, or the move missed part of it. | Don't fix them one by one. Tell the operators, with the work list ([Report a bad section or registration](report-a-bad-section.md)). |
| `off the tiles` entries | A shape now lies wholly or partly where the new mosaic has no tiles: it was drawn on tissue the new mosaic left out, or the move left it behind. | Step 3. |

## 3. Look at each entry in Viking

Close Viking and open the volume again first, so that it reads the new mosaic.

1. Press **F12**, type the `location` number and press **Enter**.
2. For `link apart`: step to the `linked_section` with **+** or **-**, and back. Ask whether both shapes sit on the
   same process.
3. For `off the tiles`: zoom out (**PgDn**) until you see the black area with no tiles, and whether the shape lies
   in it.
4. Decide, and write what you did in the `outcome` column:

   | What you see | What to do |
   | --- | --- |
   | Both shapes are on the same process; it runs at a slant or is thinner than the gap | Nothing. Write `same process`. |
   | The shape on the replaced section sits beside its process, on tissue or on resin | Redraw it round the process and keep the link ([Draw outlines](draw-outlines-pen-and-segmentation.md)). If its synapses or other child structures sit on the same spot, check them too. |
   | The shape lies off the tiles and the process is on the tiles nearby | Redraw it on the tiles. |
   | The shape lies off the tiles and the process isn't there: the new mosaic leaves that tissue out | Delete the location and link its neighbours across the section, or end the branch there with the right mark ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). Tell the operators which part of the section is missing ([Report a bad section or registration](report-a-bad-section.md)). |
   | The link joins two different processes, and the section looks right | A tracing mistake, not the move: fix it as in [Find where a trace left its cell](find-where-a-trace-left-its-cell.md). |

5. Run the script again. A fixed entry drops out of the list.

Fix single entries on your own cells. Don't move many locations of the section by hand: the operators can undo and
redo the move as one step, and a hand move on top would be moved twice.

## Limits

- **Tiles, not tissue.** The imaged area is where tiles are; it can hold resin or a fold. The step in Viking decides.
- **Grid and mesh mosaics, grid registrations only.** The script reads the tile transforms Nornir writes for a
  volume's final mosaics and the grid registration files of the volume's first StosGroup. A section without one is
  left out of the link check.
- **Corrections are not applied.** Viking can shift the view by a {term}`correction set`
  ([Section corrections for annotators](../explanation/section-corrections-for-annotators.md)); the script compares
  the registration alone.
- **Links further away.** A link to a location more than `around` sections away (across several missing sections) is
  not checked; raise `around` to include it.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'imaged_area'` | The two downloaded files are not in the folder where `python` started. | Download them into that folder (step 1). |
| `KeyError: 60` on `urls[section]` | The volume has no section with that number. | Check the number with the operators. |
| `ValueError: <url>: no grid or mesh tile transforms; this script reads only those` | The section is shown with another transform type. | Check that section's cells in Viking only. |
| `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
| `0 locations` | None of `cells` has a location on the section, or a number is a child structure, not a cell. | Check the numbers (**F11** in Viking, [Find a cell](find-a-cell.md)). |
