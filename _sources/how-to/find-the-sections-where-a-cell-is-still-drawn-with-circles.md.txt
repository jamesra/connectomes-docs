---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells appear only as examples)"
  - "Viking-Net4.8:AnnotationInterfaces/LocationType.cs (TypeCode 0 point, 1 circle, 4 polygon, 6 curve polygon; 3, 5 and 7 are lines)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/AutoPolygonizeSelection.cs (IsCell: a structure with no parent; MeetsMinRadiusNanometers: mosaic radius times nm per pixel against Auto Polygonize Min Size)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/AutoCirclePolygonizeController.cs (only locations with TypeCode CIRCLE are sent)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/SameStructureMerge.cs (an accepted proposal or a pen loop round a circle takes in the cell's circles it touches or holds, with their links; points, lines and curves are not swept in; a manual polygon leaves circles alone)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SectionExistsInVolume: Viking steps over section numbers the volume does not have)"
  - "connectomes-docs:source/how-to/draw-outlines-pen-and-segmentation.md (Pen Mode, automatic proposals, Auto Polygonize Min Size; linked, not repeated)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (one outline per continuous region of a cell on a section; Hopscotch in older circle-traced cells; linked)"
  - "connectomes-docs:source/how-to/find-synapse-halves-that-sit-outside-their-cells-sections.md (get_all, the section list and the 100-number batches; same pattern)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures ID, Label with ParentID eq null; Locations filtered on Parent/ParentID eq null and on ParentID in (...), grouped by ParentID, Z and TypeCode with count, min Radius and min ID; Structures(8894), (5048), (7050); script run 2026-12-07)"
---

# Find the sections where a cell is still drawn with circles

A read-only script that lists, for each cell, the sections where the cell is marked with circles or points instead of
outlines, so a reviewer can plan the redrawing and see which sections need a hand-drawn outline.

A circle says where a cell is on a section and roughly how thick it is there. An outline follows the membrane, so
areas, volumes, 3D shapes and the overlap checks between neighbouring cells are measured from the tissue, not from
a disc ([Measure soma volume and how much circles inflate it](measure-soma-volume-and-how-much-circles-inflate-it.md),
[Find circles larger than their membrane](find-circles-larger-than-their-membrane.md)). Many cells in older volumes
were traced with circles; this page finds where they still are.

The script changes nothing. Redrawing is done in Viking, with
[Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md) and
[Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md).

## What the script lists

A cell here is a top-level {term}`structure`: one with no parent. Viking sends only cells' circles for automatic
proposals; the circles of {term}`child structure`s (synapse halves, organelles) stay circles and are not listed.

For each cell and each section it has {term}`location`s on, the script reads the shapes there:

| Column | Sections where the cell has |
| --- | --- |
| `circle_sections` | circles and no outline: the whole section still needs one. |
| `mixed_sections` | circles beside an outline: part of the cell is outlined, another part (often a second branch) is not. |
| `point_sections` | a point: a location with no size (radius 0). Automatic proposals skip it. |
| `small_circle_sections` | a circle smaller than **Auto Polygonize Min Size** (40 nm by default). Automatic proposals skip it. |
| `several_circles_sections` | more than one circle: separate branches, or several circles along one profile. |

Shapes are read by their `TypeCode`: 0 point, 1 circle, 4 and 6 outline. Lines (3, 5, 7) are left out. A run such
as `73-107` steps over section numbers the volume does not have, as Viking does; locations on those sections are
another page's work
([Find structures with no locations or with locations on a missing section](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md)).

## 1. List the sections

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume. Put cell numbers in
   `cells` to list only those; leave it empty for every cell in the volume. Set `min_radius_nm` to the
   **Auto Polygonize Min Size** in your **Edit > Annotation Preferences**.

   % check: run
   ```python
   import csv
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = [8894, 5048, 7050]  # your cell numbers; [] for every cell in the volume
   min_radius_nm = 40          # Auto Polygonize Min Size in your Annotation Preferences
   show = 10                   # cells to print; every cell goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   index = {z: i for i, z in enumerate(present)}
   nm = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"]  # nm per pixel
   label = {s["ID"]: (s["Label"] or "").strip()
            for s in get_all("Structures", **{"$select": "ID,Label", "$filter": "ParentID eq null"})}

   # For each cell, section and shape: how many locations, the smallest radius, one location
   SHAPES = "groupby((ParentID,Z,TypeCode),aggregate($count as N,Radius with min as R,ID with min as Loc))"
   groups = []
   if cells:  # 100 numbers per request: the service refuses longer lists
       for i in range(0, len(cells), 100):
           ids = ",".join(map(str, cells[i:i + 100]))
           groups += get_all("Locations", **{"$apply": f"filter(ParentID in ({ids}))/" + SHAPES})
   else:      # every cell: a structure with no parent
       groups = get_all("Locations", **{"$apply": "filter(Parent/ParentID eq null)/" + SHAPES})

   per = {}  # cell -> section -> {TypeCode: group}
   for g in groups:
       if int(g["Z"]) in index:  # a section the volume does not have: another page
           per.setdefault(g["ParentID"], {}).setdefault(int(g["Z"]), {})[g["TypeCode"]] = g

   def ranges(zs):
       """Sections as runs: '1-30, 47'. A run steps over section numbers the volume does not have."""
       out = []
       for z in sorted(zs):
           if out and index[z] == index[out[-1][1]] + 1:
               out[-1][1] = z
           else:
               out.append([z, z])
       return ", ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in out)

   OUTLINE, CIRCLE, POINT = {4, 6}, 1, 0  # 4 polygon, 6 curve polygon (outlines); 1 circle; 0 point
   rows = []
   for cell, by_z in per.items():
       circle_only, mixed, outline, small, points, crowded = [], [], [], [], [], []
       for z, shapes in by_z.items():
           has_outline = bool(OUTLINE & set(shapes))
           c, p = shapes.get(CIRCLE), shapes.get(POINT)
           if c and not has_outline:
               circle_only.append(z)
           elif c:
               mixed.append(z)
           elif has_outline:
               outline.append(z)
           if c and c["R"] * nm < min_radius_nm:
               small.append(z)    # automatic proposals skip it: draw by hand
           if p:
               points.append(z)   # a point has no size (radius 0): draw by hand
           if c and c["N"] > 1:
               crowded.append(z)  # several circles on one section
       if not (circle_only or mixed or points):
           continue
       first = min(circle_only or mixed or points)
       rows.append({"cell": cell, "label": label.get(cell, ""), "sections": len(by_z),
                    "circle_only": len(circle_only), "mixed": len(mixed), "outlined": len(outline),
                    "circle_sections": ranges(circle_only), "mixed_sections": ranges(mixed),
                    "point_sections": ranges(points), "small_circle_sections": ranges(small),
                    "several_circles_sections": ranges(crowded),
                    "first_section": first, "location": (by_z[first].get(CIRCLE) or by_z[first][POINT])["Loc"],
                    "outcome": ""})

   # Cells already partly outlined first, nearest to finished first; then cells drawn only with circles
   started = lambda r: r["outlined"] + r["mixed"] > 0
   rows.sort(key=lambda r: (not started(r), r["circle_only"] + r["mixed"]))
   print(f"cells drawn only with outlines: {len(per) - len(rows)}")
   print(f"cells partly outlined: {sum(1 for r in rows if started(r))}")
   print(f"cells with no outline: {sum(1 for r in rows if not started(r))}")
   for r in rows[:show]:
       print(f"  {r['cell']} {r['label']}: circles only on {r['circle_only']} of {r['sections']} sections"
             f" ({r['circle_sections'] or 'none'}); circles beside outlines on {r['mixed']};"
             f" points on {r['point_sections'] or 'none'}; first: section {r['first_section']}, location {r['location']}")
   with open("circle-sections.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print("work list: circle-sections.csv")
   ```

It takes a few seconds for a list of cells and under a minute for every cell of RC1.

Example on RC1 for three cells, checked 2026-12-07:

```text
cells drawn only with outlines: 0
cells partly outlined: 2
cells with no outline: 1
  5048 MC: circles only on 1 of 337 sections (108); circles beside outlines on 24; points on none; first: section 108, location 66938
  8894 MC: circles only on 154 of 334 sections (73-107, 109-123, 125-147, 149-165, 167-221, 223-225, 227-244); circles beside outlines on 42; points on none; first: section 73, location 1496428
  7050 GAC Aii: circles only on 309 of 309 sections (1-4, 7-59, 61-71, 73-123, 125-225, 227-341); circles beside outlines on 0; points on 263; first: section 1, location 137019
work list: circle-sections.csv
```

The labels are RC1's; your volume prints its own. A gap such as `4, 7` means the cell has no location on 5 and 6,
two sections every RC1 cell skips. The listed numbers are cells, structures with no parent:

% check: odata Structures(8894)?$select=ID,ParentID,TypeID
```json
{"ID": 8894, "ParentID": null, "TypeID": 1}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `cells partly outlined` | Cells someone has started to redraw. They come first in the list, the nearest to finished first. |
| `circles only on 154 of 334 sections (73-107, ...)` | The sections that still need an outline, as runs. |
| `circles beside outlines on 42` | Sections that are part outlined. `mixed_sections` in the file lists them. |
| `points on 263` | Sections with a point on the cell. |
| `first: section 73, location 1496428` | Where to start: a circle on the cell's first listed section, for **F12**. |

`circle-sections.csv` has every cell, with all five section lists and an empty `outcome` column for your notes.

## 2. Plan the redrawing

1. Start with the cells that are partly outlined: the list puts them first. A cell with outlines on some sections
   and circles on others gives a 3D shape and a size that change kind half way along.
2. For each cell, split the work by the section columns:

   | Column | How it is redrawn |
   | --- | --- |
   | `circle_sections` | With **AutoPoly** on, each circle on screen gets a proposed outline to accept. Check each against the membrane before you accept it. |
   | `mixed_sections` | Find the circle beside the outline (often a branch). Accept its proposal, or draw a pen loop round it. |
   | `small_circle_sections` | No proposal comes. Draw a pen loop round the profile, or lower **Auto Polygonize Min Size**. |
   | `point_sections` | No proposal comes, and a pen loop does not take the point in. Draw the outline, link it to the cell's locations on the next sections, then delete the point if it only marked the cell's position. **Delete** removes the point's links too. |
   | `several_circles_sections` | Each continuous profile gets one outline, however many circles it holds ([Annotation conventions](../explanation/annotation-conventions.md)). Separate branches get one each. |

   An accepted proposal, or a pen loop drawn round a circle, turns the circle into an outline and takes in the
   cell's other circles on that section that it touches or holds, with their links. The steps and keys are in
   [Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md) and
   [Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md).
3. Share the sections out by runs, not by single sections: one person per run, so two annotators don't redraw the
   same section ([Split one cell's tracing between two annotators by branch](split-one-cells-tracing-between-two-annotators-by-branch.md)
   says how to agree it in the cell's notes).
4. Run the script again with the same `cells`. Redrawn sections move from `circle_sections` to `outlined`.

Note: in older circle-traced cells you will meet "Hopscotch": circles that step along a process running in the
section plane. They show up in `several_circles_sections`; one outline round the profile on each section replaces
them ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

Redrawing changes another annotator's cell: check who is working on it first
([Work alongside other annotators](work-alongside-other-annotators.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A cell you asked for is missing from the list | It has no circles or points: it is drawn only with outlines, or it has no locations | Nothing to redraw. A cell with no locations: [Find structures with no locations](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md). |
| A synapse or organelle number gives nothing | Only cells (structures with no parent) are listed | Give the number of the cell it belongs to. |
| A section you redrew is still in `circle_sections` | The outline did not save, or a circle of the cell is left elsewhere on the section | Go to the section and look for a second circle; if there is none, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| No proposal appears on a listed circle | The circle is a point or smaller than **Auto Polygonize Min Size**, or the view is zoomed out too far | See the troubleshooting table in [Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md#troubleshooting). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public | Open the volume in Viking and copy the address under **Selected URL:**. |
