---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples; boundary markers known only by StructureTypeID)"
  - "connectomes-docs:source/how-to/find-synapse-halves-that-sit-outside-their-cells-sections.md (the beyond-the-parent's-ends rule and near; built on, not repeated)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/AutoPolygonizeSelection.cs (IsCell: a structure with no parent)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureGoTo.cs (F11 goes to the structure's location nearest the last click)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SectionExistsInVolume: Viking steps over section numbers the volume does not have)"
  - "connectomes-docs:source/how-to/mark-the-ends-of-a-cell.md (Unmarked process terminals; linked)"
  - "connectomes-docs:source/how-to/find-child-structures-on-the-wrong-cell.md, start-a-partner-cell-from-an-unlinked-synapse-half.md, pick-a-cell-and-hand-it-on.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; Structures ID, TypeID, ParentID, Label; Locations grouped by ParentID with min and max Z; Structures(76039), (76049), (458), (64823); script run 2026-12-07)"
---

# Rank cells whose tracing stops short of their synapses

A read-only script that ranks the cells of a volume by how many of their synapse halves, gap junction halves and
other {term}`child structure`s lie on sections beyond the cell's own first or last section, so you can plan which
cells to trace on, and how far.

A child structure sits on its cell's membrane, so its sections lie inside the cell's run of sections. When several
children of one cell reach past the same end of the cell, the cell was most likely not traced that far: its
lengths, 3D shape and the distances along its cable stop short of the synapses it makes there. Tracing it on puts
those synapses back on the cell's cable.

[Find synapse halves that sit outside their cell's sections](find-synapse-halves-that-sit-outside-their-cells-sections.md)
lists the children one by one and says what each one is. This page uses the same rule as that page's
`beyond the parent's ends` lines and the same `near`, but counts per cell and per end, to rank the work.

## What the script counts

For each cell (a {term}`structure` with no parent) the script takes the first and last section of its
{term}`location`s. For each of its children, at any depth (a child's own children count for the cell), it takes the
child's first and last section and counts how many of the volume's sections the child reaches past each end of the
cell. A child more than `near` (1) sections past an end counts for that end. Section numbers the volume does not have
are not counted: Viking steps over them. A point or a circle counts by its section like any other shape.

Put the type numbers of {term}`boundary marker`s in `skip_types`: they are placed on chosen sections only
([Boundary markers](../explanation/boundary-markers.md) says how to find your volume's). RC1's are 224 and 235.

The script compares whole runs of sections. A branch that stops short while another branch of the cell goes on past
the same sections is not counted here; {ref}`Unmarked process terminals <find-unfinished-branches>` finds those ends.

## 1. Rank the cells

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking,
and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, `volume_xml` to the address under **Selected URL:** when you open the volume, and `skip_types` to its
   boundary marker types. Put cell numbers in `cells` to rank only those.

   % check: run
   ```python
   import bisect
   import csv
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = []               # your cell numbers, e.g. [476, 410]; [] for every cell in the volume
   skip_types = [224, 235]  # boundary marker types: placed on chosen sections only (RC1's; use your volume's)
   near = 1                 # a child this many sections past the cell's end still counts as on the cell
   show = 10                # cells to print; every cell goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})

   def past_ends(child, cell):
       """How many of the volume's sections a child's run (first, last) reaches past its cell's run: (below, above)."""
       at = lambda z: bisect.bisect_left(present, z)  # steps over section numbers the volume does not have
       return max(at(cell[0]) - at(child[0]), 0), max(at(child[1]) - at(cell[1]), 0)

   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   structures = {s["ID"]: s for s in get_all("Structures", **{"$select": "ID,TypeID,ParentID,Label"})}
   run = {g["ParentID"]: (int(g["Z0"]), int(g["Z1"])) for g in get_all(
       "Locations", **{"$apply": "groupby((ParentID),aggregate(Z with min as Z0,Z with max as Z1))"})}

   def cell_of(sid):
       """The cell (the structure with no parent) a child structure belongs to, through any number of parents."""
       seen = set()
       while structures.get(sid, {}).get("ParentID") is not None and sid not in seen:
           seen.add(sid)
           sid = structures[sid]["ParentID"]
       return sid

   # 1. Each child structure's run of sections against its cell's
   past = {}  # cell -> {"below": [(sections past, section, child)], "above": [...]}
   for sid, s in structures.items():
       if s["ParentID"] is None or s["TypeID"] in skip_types or sid not in run:
           continue
       cell = cell_of(sid)
       if cell not in run or (cells and cell not in cells):
           continue  # a cell with no locations is another page's work
       below, above = past_ends(run[sid], run[cell])
       p = past.setdefault(cell, {"below": [], "above": []})
       if below > near:
           p["below"].append((below, run[sid][0], sid))
       if above > near:
           p["above"].append((above, run[sid][1], sid))

   # 2. One row per cell
   rows = []
   for cell, p in past.items():
       if not (p["below"] or p["above"]):
           continue
       row = {"cell": cell, "label": (structures[cell]["Label"] or "").strip(),
              "cell_sections": "{}-{}".format(*run[cell]), "children_past_ends": len(p["below"]) + len(p["above"])}
       for side in ("below", "above"):
           far = max(p[side], default=(0, "", ""))
           row[f"{side}_children"] = len(p[side])
           row[f"{side}_reach_to"], row[f"{side}_sections_past"], row[f"{side}_farthest_child"] = far[1], far[0], far[2]
       row["outcome"] = ""
       rows.append(row)

   # 3. Most children past the ends first; among equals, the shortest reach (one child far past is often a stray location)
   rows.sort(key=lambda r: (-r["children_past_ends"], max(r["below_sections_past"], r["above_sections_past"])))
   print(f"cells with child structures past their ends: {len(rows)}")
   for r in rows[:show]:
       parts = [f"{r[f'{s}_children']} {s} to section {r[f'{s}_reach_to']} ({r[f'{s}_sections_past']} sections past;"
                f" {name.get(structures[r[f'{s}_farthest_child']]['TypeID'], '')} {r[f'{s}_farthest_child']})"
                for s in ("below", "above") if r[f"{s}_children"]]
       print(f"  {r['cell']} {r['label']} (sections {r['cell_sections']}): {'; '.join(parts)}")
   with open("cells-short-of-their-children.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print("work list: cells-short-of-their-children.csv")
   ```

It takes about half a minute for RC1; it reads the whole volume even when `cells` is set.

Example on RC1, checked 2026-12-07 (shortened):

```text
cells with child structures past their ends: 459
  76039 AC (sections 234-248): 4 below to section 230 (4 sections past; Adherens 76049)
  81831  (sections 249-249): 2 below to section 246 (3 sections past; Conventional 81833); 1 above to section 251 (2 sections past; Adherens 81832)
  168055 AC (sections 257-271): 3 below to section 249 (8 sections past; Postsynapse 168056)
  ...
work list: cells-short-of-their-children.csv
```

With `cells = [76039, 458]`:

```text
cells with child structures past their ends: 2
  76039 AC (sections 234-248): 4 below to section 230 (4 sections past; Adherens 76049)
  458 CBa2-5 (sections 1-259): 1 above to section 341 (72 sections past; Postsynapse 64823)
work list: cells-short-of-their-children.csv
```

The labels and type names are RC1's; your volume prints its own. The child named in each line is the one that
reaches farthest past that end:

% check: odata Structures(76049)?$select=ID,ParentID,TypeID
```json
{"ID": 76049, "ParentID": 76039, "TypeID": 85}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `76039 AC (sections 234-248)` | The cell, its label, and the first and last section of its locations. |
| `4 below` | Four children reach past the cell's first section (`above`: past its last). |
| `to section 230` | The farthest section those children reach: how far to trace. |
| `(4 sections past; Adherens 76049)` | How many of the volume's sections that is, and the child that reaches it. |

`cells-short-of-their-children.csv` has every cell, with both ends, and an empty `outcome` column for your notes.

## 2. Plan the work

1. Read the line's shape, then pick the row that matches:

   | What the line shows | What it most likely is | What to do |
   | --- | --- | --- |
   | Several children past one end, a few sections each | The cell was not traced that far | Trace the cell on from that end to the `reach_to` section, with an outline on each section ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). |
   | A cell on one or two sections, with children on more | A partner cell started at a synapse and left there | Trace it on, or merge it into its cell if it is a piece of one ([Find fragments to merge across a volume](find-fragments-to-merge-across-a-volume.md)). |
   | One child far past an end, such as `72 sections past` | Often a stray location of the child, or a child on the wrong cell | Check that child with [Find synapse halves that sit outside their cell's sections](find-synapse-halves-that-sit-outside-their-cells-sections.md); its table says which it is. |
   | Children past an end that carries an end mark | The end mark is wrong, or the children are | Go to the end and look; [Mark the ends of a cell](mark-the-ends-of-a-cell.md). |

2. Work down the list: the cells with most children past their ends come first, so the first hours of tracing put
   back the most synapses. Among equal counts, short reaches come first: they are quick to finish.
3. Before you trace a cell, check that nobody else is working on it and claim it
   ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)). To share a long list, give each person
   whole cells, not ends of one cell.
4. In Viking, press **F11** and enter the farthest child's number to go to it; step back towards the cell's end one
   section at a time (**+**, **-**). [Trace a wide-field process across many sections efficiently](trace-a-wide-field-process-across-many-sections-efficiently.md)
   helps when the reach is long.
5. Write what you did in the `outcome` column, and run the script again: a cell traced as far as its children drops
   off the list.

Cells another annotator traced are theirs to change unless you agree otherwise
([Work alongside other annotators](work-alongside-other-annotators.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A boundary marker type fills the list | Its type number is not in `skip_types` | Add it. |
| A cell you traced on is still listed | The new locations did not save, or a child reaches past the new end too | Run [Find synapse halves that sit outside their cell's sections](find-synapse-halves-that-sit-outside-their-cells-sections.md) with `cells` set to that cell; if a location is missing, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| A cell you expected is missing | Its children all lie inside its run of sections, within `near` of an end, or the cell has no locations | A cell with no locations: [Find structures with no locations](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public | Open the volume in Viking and copy the address under **Selected URL:**. |
