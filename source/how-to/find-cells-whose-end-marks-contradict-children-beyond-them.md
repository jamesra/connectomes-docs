---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples; boundary markers known only by StructureTypeID)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Terminal and OffEdge are fields of a location)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, ContextMenu_OnTerminal, ContextMenu_OnOffEdge: each item turns its mark on and off)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleLocationIsTerminalCommand.cs (Shift+X)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Change Parent)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SectionExistsInVolume: Viking steps over section numbers the volume does not have)"
  - "connectomes-docs:source/how-to/mark-the-ends-of-a-cell.md, choose-off-edge-or-untraceable.md (the marks; linked, not repeated)"
  - "connectomes-docs:source/how-to/find-synapse-halves-that-sit-outside-their-cells-sections.md, rank-cells-whose-tracing-stops-short-of-their-synapses.md (whole-run checks; near = 1; linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations with Terminal or OffEdge on cells, with LocationLinksA/B expanded to the linked location's Z; Locations grouped by ParentID and Z with min and max VolumeX, VolumeY and max Radius; Locations filtered on Parent/ParentID and Parent/Parent/ParentID in (...); Structures(514), (410), (29277); script run 2026-12-07 on three cells and on the whole volume)"
---

# Find cells whose end marks contradict children beyond them

A read-only script that lists every **Terminal** or **Off Edge** mark on a cell's branch end that has the cell's own
synapse halves, gap junction halves or other {term}`child structure`s past it, and how to settle each one in Viking.

An {term}`end mark` says the branch stops there: **Terminal**, the tip is in the tissue; **Off Edge**, the process
leaves the volume ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). A child structure sits on its cell's
membrane. So when children of the cell lie a few sections past a marked end, on the side the end points to, and the
cell has no location there, one of the two is wrong:

- **The mark is wrong.** The process goes on, and the children sit on the part nobody traced. The cell's length,
  {term}`skeleton` and the distances along its cable stop short of those synapses, and an analysis reads the end as
  real.
- **The child is wrong.** It sits on another cell, or one of its locations was placed on the wrong section. A network
  export counts the contact on the wrong cell.

[Find synapse halves that sit outside their cell's sections](find-synapse-halves-that-sit-outside-their-cells-sections.md)
and [Rank cells whose tracing stops short of their synapses](rank-cells-whose-tracing-stops-short-of-their-synapses.md)
compare whole runs of sections. This page starts from each marked end, so it also finds a branch marked as ended
while another branch of the cell goes on past the same sections.

## What the script lists

For each location of a cell (a {term}`structure` with no parent) that carries **Terminal** or **Off Edge**:

1. **Which way the end points.** The end's {term}`location link`s go to the section before it; the end points the
   other way. `up` means towards higher section numbers. An end with no links to other sections is checked both
   ways. A marked location linked both above and below is not an end (a process that runs along the volume's edge,
   or a bud) and is left out.
2. **Children past it.** Locations of the cell's children, and of their own children, on the sections past the end:
   more than `near` (1) and at most `reach_sections` (10) of the volume's sections away. Section numbers the volume
   does not have are not counted: Viking steps over them. A half one section past a real end is common, so `near`
   leaves those out.
3. **Near it, where the cell is not.** The child's location is at most `reach_um` (5 µm) sideways from the end,
   edge to edge, and the cell has no location near it on that section.

A point (radius 0), a circle, an outline and a line count alike by their centre and radius. The cell's locations on
a section count as one box round them, widened by the largest radius and 1 µm, so a child between two branches of
the cell on one section is not listed.

Put in `skip_types` the types that may rightly pass a cell's end: {term}`boundary marker`s, placed on chosen
sections only ([Boundary markers](../explanation/boundary-markers.md) says how to find your volume's), and parts
of the cell traced as children that stick out of it, such as a cilium. On RC1 these are 224 and 235 (boundary
markers) and 183 (Cilium). Check one listed end of a type before you add the type.

The script reads the stored volume positions. On a volume whose positions are stale (RC1:
{ref}`RC1 volume positions <rc1-volume-positions-stale>`) a child can shift a few µm; `reach_um` covers most of it,
and the step in Viking decides.

**Untraceable** and **Varicosity Cap** are tags, not marks, and are not read here.

## 1. List the ends

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking,
and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, `volume_xml` to the address under **Selected URL:** when you open the volume, and `skip_types` to its
   types. Put cell numbers in `cells` to check only those; leave it empty for every cell with an end mark.

   % check: run
   ```python
   import csv
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = [514, 410, 29277]  # your cell numbers; [] for every cell with an end mark
   skip_types = [224, 235, 183]  # types to leave out: on RC1, boundary markers 224 and 235, Cilium 183
   near = 1                 # a child this many sections past the end is common: not listed
   reach_sections = 10      # how many sections past the end to look
   reach_um = 5             # how far sideways from the end, beyond both radii
   show = 10                # ends to print; every end goes to the file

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

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   index = {z: i for i, z in enumerate(present)}
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel
   type_name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   # 1. The marked ends: Terminal or Off Edge on a cell's location, with the sections of its linked locations
   MARK = "(Terminal eq true or OffEdge eq true)"
   LOC = "ID,ParentID,Z,VolumeX,VolumeY,Radius,Terminal,OffEdge"
   LINKS = "LocationLinksA($select=B;$expand=LocationB($select=Z)),LocationLinksB($select=A;$expand=LocationA($select=Z))"
   ends = []
   if cells:
       for ids in batches(cells):
           ends += get_all("Locations", **{"$filter": f"{MARK} and ParentID in ({ids})", "$select": LOC, "$expand": LINKS})
   else:
       ends = get_all("Locations", **{"$filter": f"{MARK} and Parent/ParentID eq null", "$select": LOC, "$expand": LINKS})
   ends = [e for e in ends if int(e["Z"]) in index]
   marked_cells = {e["ParentID"] for e in ends}

   # 2. Where each cell has locations: one box per section round their centres, widened by the largest radius
   BOX = ("groupby((ParentID,Z),aggregate(VolumeX with min as x0,VolumeX with max as x1,"
          "VolumeY with min as y0,VolumeY with max as y1,Radius with max as r))")
   box = {}
   for ids in batches(marked_cells):
       for b in get_all("Locations", **{"$apply": f"filter(ParentID in ({ids}))/" + BOX}):
           box[(b["ParentID"], int(b["Z"]))] = b

   # 3. The cells' child structures' locations, children and their own children
   skip = f" and not (Parent/TypeID in ({','.join(map(str, skip_types))}))" if skip_types else ""
   CHILD = "ID,ParentID,Z,VolumeX,VolumeY,Radius"
   children = {}  # cell -> child locations
   for ids in batches(marked_cells):
       for depth, up in (("child", "Parent/ParentID"), ("grandchild", "Parent/Parent/ParentID")):
           for c in get_all("Locations", **{"$filter": f"{up} in ({ids}){skip}", "$select": CHILD,
                                            "$expand": "Parent($select=TypeID,ParentID)"}):
               cell = c["Parent"]["ParentID"] if depth == "child" else None
               c["cell"] = cell
               children.setdefault(cell, []).append(c)
   # grandchildren: their parent's parent is the cell
   if None in children:
       kids = {s["ID"]: s["ParentID"] for ids in batches({c["Parent"]["ParentID"] for c in children[None]})
               for s in get_all("Structures", **{"$filter": f"ID in ({ids})", "$select": "ID,ParentID"})}
       for c in children.pop(None):
           c["cell"] = kids[c["Parent"]["ParentID"]]
           children.setdefault(c["cell"], []).append(c)

   def lateral_um(a, b):
       """Distance seen from above between the edges of two locations, in µm; 0 when they overlap."""
       d = ((a["VolumeX"] - b["VolumeX"]) ** 2 + (a["VolumeY"] - b["VolumeY"]) ** 2) ** 0.5
       return max(0.0, d - a["Radius"] - b["Radius"]) * um

   def cell_is_there(cell, c):
       """True when the cell has a location on c's section near c (the section's box, widened by 1 µm)."""
       b = box.get((cell, int(c["Z"])))
       if not b:
           return False
       pad = b["r"] + c["Radius"] + 1 / um
       return b["x0"] - pad <= c["VolumeX"] <= b["x1"] + pad and b["y0"] - pad <= c["VolumeY"] <= b["y1"] + pad

   label = {}
   for ids in batches(marked_cells):
       for s in get_all("Structures", **{"$filter": f"ID in ({ids})", "$select": "ID,Label"}):
           label[s["ID"]] = (s["Label"] or "").strip()

   rows = []
   for e in ends:
       cell, z = e["ParentID"], int(e["Z"])
       linked = [k["LocationB"]["Z"] for k in e["LocationLinksA"]] + [k["LocationA"]["Z"] for k in e["LocationLinksB"]]
       below, above = any(n < z for n in linked), any(n > z for n in linked)
       if below and above:
           continue  # linked above and below: not an end (a process along the edge, a bud)
       # The end points away from its linked locations; with no links to other sections, look both ways
       sides = [+1] if below else [-1] if above else [+1, -1]
       hits = {}
       for c in children.get(cell, []):
           cz = int(c["Z"])
           if cz not in index or cz == z:
               continue
           steps = index[cz] - index[z]
           if not any(near < steps * s <= reach_sections for s in sides):
               continue
           if lateral_um(e, c) > reach_um or cell_is_there(cell, c):
               continue
           child = c["ParentID"]
           h = hits.setdefault(child, {"type": type_name.get(c["Parent"]["TypeID"], c["Parent"]["TypeID"]),
                                       "sections": set(), "loc": c["ID"]})
           h["sections"].add(cz)
       if not hits:
           continue
       mark = " + ".join(m for m, on in (("Terminal", e["Terminal"]), ("Off Edge", e["OffEdge"])) if on)
       far = max(abs(index[cz] - index[z]) for h in hits.values() for cz in h["sections"])
       rows.append({"cell": cell, "label": label.get(cell, ""), "end_location": e["ID"], "section": z, "mark": mark,
                    "looks": "up" if sides == [+1] else "down" if sides == [-1] else "both ways",
                    "children": len(hits), "farthest_sections": far,
                    "child_list": "; ".join(f"{k} {h['type']} on {','.join(map(str, sorted(h['sections'])))} (location {h['loc']})"
                                            for k, h in sorted(hits.items())),
                    "outcome": ""})

   rows.sort(key=lambda r: (-r["children"], -r["farthest_sections"]))
   print(f"marked ends: {len(ends)} on {len(marked_cells)} cells")
   print(f"ends with child structures past them: {len(rows)} on {len({r['cell'] for r in rows})} cells")
   for r in rows[:show]:
       print(f"  cell {r['cell']} {r['label']}: {r['mark']} at location {r['end_location']}, section {r['section']},"
             f" looking {r['looks']}; child structures past it: {r['children']}, the farthest"
             f" {r['farthest_sections']} sections away")
   with open("end-marks-with-children-beyond.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print("work list: end-marks-with-children-beyond.csv")
   ```

It takes a few seconds for a list of cells and under two minutes for every cell of RC1.

Example on RC1 for three cells, checked 2026-12-07:

```text
marked ends: 85 on 3 cells
ends with child structures past them: 3 on 3 cells
  cell 514 GAC Aii: Terminal at location 1378233, section 94, looking up; child structures past it: 2, the farthest 10 sections away
  cell 29277 AC: Terminal at location 490152, section 281, looking up; child structures past it: 1, the farthest 5 sections away
  cell 410 GAC Aii: Off Edge at location 1454740, section 196, looking down; child structures past it: 1, the farthest 4 sections away
work list: end-marks-with-children-beyond.csv
```

The labels are RC1's; your volume prints its own. Cell 514's two halves are on section 106, twelve section numbers
past 94 but ten of the volume's sections, because RC1 has no sections 101 and 102. The end's location belongs to the
cell itself:

% check: odata Locations(1378233)?$select=ID,ParentID
```json
{"ID": 1378233, "ParentID": 514}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `Terminal at location 1378233, section 94` | The marked end. Go to it with **F12** and the location number. |
| `looking up` | The children are on higher section numbers than the end. `both ways`: the end has no links to other sections. |
| `child structures past it: 2` | How many of the cell's children have locations past this end. |
| `the farthest 10 sections away` | The farthest of them, counted in the volume's sections. Far means the cell may go on a long way. |

`end-marks-with-children-beyond.csv` has every end, with `child_list` (each child's number, type, sections and one of
its locations, for **F12**) and an empty `outcome` column for your notes. The list is sorted with the most children
first.

## 2. Settle each end

Changing the mark or the child changes another annotator's cell: check who is working on it first
([Work alongside other annotators](work-alongside-other-annotators.md)).

1. Press **F12**, type the `end_location` number and press **Enter**. Look at the tip on this section and on the
   sections it points to (**+** and **-** step one section).
2. Press **F12** again and go to the child's location from `child_list`. Check which process it sits on.
3. Decide, and fix:

   | What you see | What to do |
   | --- | --- |
   | The process goes on past the mark, and the child sits on it | Right double-click the end and click the checked **Terminal** or **Off Edge** to clear it (**Shift+X** clears **Terminal**). Trace on to the child ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)), and mark the real end where the process stops. |
   | The process leaves the volume and comes back in a few sections on | Clear **Off Edge**, and trace the part that comes back as the same cell, linked to its locations on the nearest sections. |
   | The process really ends, and the child sits on another cell | Move the child: **Change Parent...** ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). The mark stays. |
   | The process really ends, and one location of the child was placed on the wrong section | Delete or move that location ([Find synapse halves that sit outside their cell's sections](find-synapse-halves-that-sit-outside-their-cells-sections.md)). The mark stays. |
   | The child is a part of the cell that sticks out past the end (a cilium) | Nothing to fix. Add its type to `skip_types`. |
   | You cannot tell | Leave both, and record the doubt ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Write what you decided in the `outcome` column.
5. Run the script again with the same `cells`. A settled end drops out of the list.

To choose between **Off Edge** and **Untraceable** at the new end, see
[Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A cell you asked for is missing from the list | None of its marked ends has children past it, or its marks are on locations linked both above and below | Nothing to settle. For ends with no mark at all, use {ref}`Unmarked process terminals <find-unfinished-branches>`. |
| `marked ends: 0` | The cells carry no **Terminal** or **Off Edge** mark, or the numbers are not cells | Give the numbers of cells (structures with no parent), not of synapses. |
| Every end of one cell is listed with the same child | The child is a part of the cell, such as a cilium, or a boundary marker | Add its type to `skip_types`. |
| The child in Viking sits right on the cell, not past the end | The cell has a location there that the box missed, or the stored volume positions are stale | Check the location in Viking; on a volume with stale positions, ask for a refresh ([Update volume positions](update-volume-positions.md)). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public | Open the volume in Viking and copy the address under **Selected URL:**. |
