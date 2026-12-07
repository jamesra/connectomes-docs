---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Docs RC, 2026-12-07 (operators' read-only check of every RC1 section: tile gaps come from tiles left out when the mosaic was built; most interior gaps are blank resin, among them sections 125 and 222; section 120's gap held tissue)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete: removes the location only; its links go with it and nothing is relinked)"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs (a section is shown with its transform marked UseForVolume, or its first transform if none is)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py (ParseGridTransform, ParseMeshTransform: tile points in mosaic space)"
  - "connectomes-docs:media/scripts/imaged_area.py (mosaic_urls, imaged_area, outline_and_holes, location_shape)"
  - "connectomes-docs:source/reference/annotation-records.md (X, Y in mosaic pixels, 0 for lines; Radius 0 for a point; MosaicShape)"
  - "connectomes-docs:source/how-to/find-cells-whose-tracing-stops-at-a-hole-of-missing-tiles.md, report-a-bad-section.md, link-the-pieces-a-merge-left-apart.md, check-your-cells-after-a-section-was-rebuilt-or-remapped.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (sections and their Grid.mosaic)"
  - "RC1 mosaics:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/TEM/Grid.mosaic (holes of missing tiles; every section checked 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations of child structures on sections with holes, with MosaicShape; Structures with Locations; script run on sections 120, 125 and 222 and on the whole volume, 2026-12-07)"
---

# Find synapses that sit over a hole of missing tiles

A read-only list of the synapse halves, gap junction halves and other {term}`child structure`s that have a
{term}`location` inside a hole of missing tiles, and what to do with each in Viking.

A section's imaged area is where its {term}`tile`s are. A hole is a gap inside it where the {term}`mosaic` has no
tiles: Viking shows it black, with tissue or resin all round. Nobody can see a contact there, so a location of a
synapse half drawn over a hole records nothing you can check. It adds a section to the contact that the tissue does not show,
and every measure of synapse size or sections spanned includes it.

The list finds child structure locations whose shape lies wholly or partly in a hole, on their own section, in
{term}`mosaic space` (where both the tiles and the annotations are stored, so no registration is involved). Cells
whose tracing stops at a hole are on
[Find cells whose tracing stops at a hole of missing tiles](find-cells-whose-tracing-stops-at-a-hole-of-missing-tiles.md).

A gap in the tiles is either a hole in the tissue (bright resin or a ragged tissue edge round it; most gaps) or
tissue left out of the mosaic (tissue cut off at a straight tile edge). How to tell them apart in Viking, and which
to report, is on that page under "Tell a hole in the tissue from missing tissue". On RC1, for example, the gap on
section 222 is resin, and the gap on section 120 is tissue cut off at tile edges.

## 1. List the child structures

The script reads the volume's public {term}`OData` service, its {term}`VikingXML` and the mosaic files. It needs no
account and no Viking, and it changes nothing.

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests shapely numpy
   ```

2. Download {download}`imaged_area.py <../../media/scripts/imaged_area.py>` into an empty folder.

3. Start `python` in that folder and paste the script. Put section numbers in `sections` to look for holes only on
   those; leave it empty (`[]`) for every section. For another volume, change `RC1` in `odata`, and `volume_xml` to
   the address under **Selected URL:** when you open the volume.

% check: run
```python
import csv
from concurrent.futures import ThreadPoolExecutor

import requests

from imaged_area import imaged_area, location_shape, mosaic_urls, outline_and_holes

volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
odata = "https://websvc.codepharm.net/RC1/OData"
sections = [120, 125, 222]  # sections to look for holes on; [] for every section of the volume
min_hole_um2 = 10  # smaller gaps between tiles are ignored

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

# 1. The holes of missing tiles inside each section's imaged area
urls = mosaic_urls(volume_xml)
um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel
check = [z for z in (sections or sorted(urls)) if z in urls]
with ThreadPoolExecutor(8) as pool:
    found = pool.map(lambda z: outline_and_holes(imaged_area(urls[z]), min_hole_um2 / um ** 2)[1], check)
holes = {z: h for z, h in zip(check, found) if h}
print(f"sections with holes of missing tiles: {len(holes)} of {len(check)} checked"
      + (f" ({', '.join(map(str, holes))})" if len(holes) <= 30 else ""))

# 2. The locations of child structures on those sections, with their shapes
locs = []
for zs in batches(holes):
    locs += get_all("Locations", **{"$filter": f"Z in ({zs}) and Parent/ParentID ne null",
                                    "$select": "ID,ParentID,Z,X,Y,Radius,TypeCode,MosaicShape",
                                    "$expand": "Parent($select=TypeID,ParentID)"})

# 3. Which of them lie wholly or partly in a hole
rows = []
for l in locs:
    z = int(l["Z"])
    shape = location_shape(l, (l["MosaicShape"] or {}).get("Geometry", {}).get("WellKnownText"))
    for h in holes[z]:
        if not h.intersects(shape):
            continue
        part = shape.intersection(h)
        share = part.area / shape.area if shape.area else part.length / shape.length if shape.length else 1
        rows.append({"structure": l["ParentID"], "type": l["Parent"]["TypeID"], "cell": l["Parent"]["ParentID"],
                     "location": l["ID"], "section": z, "in_hole": "wholly" if share > 0.99 else "partly",
                     "hole_size_um2": round(h.area * um ** 2), "also_on": "", "outcome": ""})

# 4. The other sections each listed structure has locations on, and the type names
names = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
for ids in batches({r["structure"] for r in rows}):
    for s in get_all("Structures", **{"$filter": f"ID in ({ids})", "$select": "ID",
                                      "$expand": "Locations($select=Z)"}):
        for r in rows:
            if r["structure"] == s["ID"]:
                r["also_on"] = " ".join(str(z) for z in sorted({int(l["Z"]) for l in s["Locations"]}) if z != r["section"])
for r in rows:
    r["type"] = names.get(r["type"], r["type"])

rows.sort(key=lambda r: (r["section"], r["cell"], r["structure"]))
print(f"child structure locations in a hole: {len(rows)} on {len({r['structure'] for r in rows})} structures")
for r in rows:
    print(f"  {r['type']} {r['structure']} of cell {r['cell']}: location {r['location']}, section {r['section']},"
          f" {r['in_hole']} in a hole of {r['hole_size_um2']} µm²; also on sections {r['also_on'] or 'none'}")
with open("child-structures-in-holes.csv", "w", newline="", encoding="utf-8") as out:
    w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["structure"])
    w.writeheader()
    w.writerows(rows)
print("work list: child-structures-in-holes.csv")
```

Each section's mosaic file is downloaded once (about 1 MB on RC1) into `mosaics`. A few sections take seconds; every
section of RC1 takes a few minutes the first time.

Example on RC1 for sections 120, 125 and 222, checked 2026-12-07:

```text
sections with holes of missing tiles: 3 of 3 checked (120, 125, 222)
child structure locations in a hole: 4 on 4 structures
  Postsynapse 49252 of cell 5279: location 1075131, section 222, wholly in a hole of 4825 µm²; also on sections 218 219 220 221 223
  Ribbon Synapse 170058 of cell 6156: location 1442935, section 222, wholly in a hole of 4825 µm²; also on sections 223
  Ribbon Synapse 16222 of cell 10625: location 425236, section 222, wholly in a hole of 4825 µm²; also on sections 219 220 221 223
  Conventional 97183 of cell 97175: location 1075133, section 222, wholly in a hole of 4825 µm²; also on sections 218 219 220 221 223
work list: child-structures-in-holes.csv
```

Over every section of RC1 on the same day the list was the same: these four, all in the resin hole on section 222.
The type names (`Postsynapse`, `Ribbon Synapse`) are RC1's; your volume prints its own. The first location belongs
to structure 49252:

% check: odata Locations(1075131)?$select=ID,ParentID
```json
{"ID": 1075131, "ParentID": 49252}
```

| Column | Means |
| --- | --- |
| `structure`, `type`, `cell` | The child structure, its type, and the structure it belongs to. |
| `location`, `section` | The location in the hole. |
| `in_hole` | `wholly`: the whole shape lies in the hole. `partly`: part of it lies on tiles. |
| `hole_size_um2` | The size of the hole, in µm². A tile on RC1 covers about 80 µm². |
| `also_on` | The other sections the structure has locations on. Sections on both sides of `section`: the location sits in the middle of the contact's run. |
| `outcome` | Empty; write what you did. |

## 2. Settle each location

Work down `child-structures-in-holes.csv`. Changing a location changes the cell it belongs to: if it isn't yours,
check who is working on it first ([Work alongside other annotators](work-alongside-other-annotators.md)).

1. Press **F12**, type the `location` number and press **Enter**. Zoom out (**PgDn**) until you see the black patch
   and the tiles round it.
2. Decide what the gap is: a hole in the tissue, or tissue cut off at a straight tile edge (above).
3. Step to the sections in `also_on` with **+** and **-**, and look at the contact there.
4. Decide, and write what you did in the `outcome` column. Delete only locations you drew yourself. An annotator
   may have placed a location in a hole on purpose, to carry a structure across it; for someone else's location,
   tag it **Questionable** (**Shift+Q**) with a note and tell the cell's annotator instead.

   | What you see | What to do |
   | --- | --- |
   | `partly`: the contact is on the tissue beside the hole, and the shape runs on into the black | Redraw the location on the tissue only ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)). |
   | `wholly`, a hole in the tissue, and `also_on` lists sections on one side only | The contact ends on the last section with tissue. Delete the location: right double-click it, **Delete**. |
   | `wholly`, a hole in the tissue, and `also_on` lists sections on both sides | The location bridges the hole. Link the locations on the two sections round it to each other first ([Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md), "Make each link in Viking": **Reference Above** or **Reference Below** for a section with nothing to place on). Then delete the location in the hole. Viking does not relink when you delete a location, so deleting first leaves the contact in two pieces. |
   | Tissue cut off at a straight tile edge | The contact may go on in the tiles left out. Keep the location, tag it **Questionable** (**Shift+Q**) with a note naming the section and the gap ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)), and report the gap once, with a position (**Ctrl+C**) ([Report a bad section or registration](report-a-bad-section.md)). |
   | The location's **Last Editor** is an operator and **Modified** is the date the section's mosaic was replaced | The section was remapped after the location was drawn. Check it as on [Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md) before you delete anything. |
   | You can't tell | Leave it, tag the location **Questionable** (**Shift+Q**) and say why in a note. |

5. Run the script again with the same `sections`. A location you deleted or redrew off the hole drops out; a
   **Questionable** one stays.

## Limits

- **Missing tiles only.** A tile that is in the mosaic but black or blank is part of the imaged area and is not
  found. Look at the section in Viking.
- **Grid and mesh mosaics only.** The script reads the tile transforms Nornir writes for a volume's final mosaics.
  A section shown with another transform type stops the script with the message in the table below.
- **All child structures.** The list does not filter by type. A marker placed on purpose in a hole (a
  {term}`boundary marker` at a layer border, for example) is listed too; leave it.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'imaged_area'` | The downloaded file is not in the folder where `python` started. | Download it into that folder (step 2). |
| `ValueError: <url>: no grid or mesh tile transforms; this script reads only those` | A section is shown with another transform type. | Leave that section out of `sections`, and check it in Viking. |
| `requests.exceptions.HTTPError: 404 Client Error` on a `.mosaic` URL | The mosaic file named in the VikingXML is not on the image server. | Tell an operator the section number and the URL ([Report a bad section or registration](report-a-bad-section.md)). Leave the section out meanwhile. |
| `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
| `sections with holes of missing tiles: 0` | None of the sections has a gap larger than `min_hole_um2` inside its tiles. | Nothing to do on those sections; try `[]` for the whole volume. |

<!-- media wanted: RC1 section 222 at downsample 128 with the tile outline and its resin hole drawn on, and the four
child structure locations of the list marked; beside it section 120's gap where tissue is cut off at tile edges;
made by a script from the Tileset level 128 images, the mosaics and the work list, as in this page's check. -->
