---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's types appear only as examples; boundary markers known only by StructureTypeID)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on a location; Change Parent... for a structure that has a parent or whose type needs one)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Change Parent mode)"
  - "Viking-Net4.8:AnnotationInterfaces/LocationType.cs (TypeCode 0 point, 1 circle; higher codes are lines and outlines)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (StepNSections, SectionExistsInVolume: Viking steps over section numbers the volume does not have)"
  - "connectomes-docs:source/how-to/find-child-structures-on-the-wrong-cell.md, check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md, find-gaps-inside-a-structures-run-of-sections.md, find-structures-with-no-locations-or-with-locations-on-a-missing-section.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures ID, TypeID, ParentID; Locations grouped by ParentID and Z with min ID, min and max VolumeX and VolumeY, max Radius; Structures(73709), (64823) Locations and links; Locations(1195682); script run 2026-12-07)"
---

# Find synapse halves that sit outside their cell's sections

A read-only script that lists, across a volume or your cells, every synapse half, gap junction half and other
{term}`child structure` with a {term}`location` on a section where its parent cell has none, or far sideways from
every location of the parent on that section, and how to fix each one.

A child structure sits on its parent's membrane, so its sections should lie inside the parent's run of sections and
next to the parent's locations ([Annotation conventions](../explanation/annotation-conventions.md)). When it does
not, one of three things is true:

- **One stray location.** The half is on the cell, but one of its locations was placed on the wrong section or in
  the wrong place. The contact looks larger than it is, or reaches a part of the volume nobody traced.
- **The wrong parent.** The half sits on another cell. Every network export counts the connection on the wrong cell.
- **The cell is unfinished there.** The half is right, but nobody traced the cell as far as the half. Lengths,
  skeletons and distances along the cable stop short of the synapse.

This check works on whole sections and on the box round each structure's locations, so it covers a whole volume in
under two minutes. It does not name the cell a half really sits on. For that, run
[Find child structures on the wrong cell](find-child-structures-on-the-wrong-cell.md) on the cells this page lists:
it measures to the real outlines and names the other cell. Scientists who check a class before an analysis use
[Check that a cell's synapses and gap junctions lie on its traced cable](check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md).

## What the script lists

For each child structure and each section it has locations on, the script compares the child with its direct
parent:

| Kind | What it means |
| --- | --- |
| `beyond the parent's ends` | The parent has no location on this section or within `near` sections of it, and the section lies above or below the parent's last location. |
| `inside the parent's run` | The same, but the parent has locations on both sides: a gap in the parent's tracing. |
| `far sideways` | The parent has locations on this section, but the child is more than `sideways_um` (5 µm) from all of them, seen from above. |
| `parent has no locations` | The parent has no location anywhere: [Find structures with no locations](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md). |

A child is listed once, under its worst section. `near` (1) lets a half reach one section past the cell's last
location, which is common at the end of a process and across a damaged section. Section numbers the volume does
not have are not counted: Viking steps over them.

Distances use each structure's locations on the section: the box round their centres, widened by the largest
radius. A point has radius 0; a circle counts as drawn; an outline or line counts by its bounding circle. A cell with
two branches on one section has one box round both, so a half between the branches is not listed.

Put the type numbers of {term}`boundary marker`s in `skip_types`: they are placed on chosen sections only
([Boundary markers](../explanation/boundary-markers.md) says how to find your volume's). RC1's are 224 and 235.

## 1. List the child structures

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking,
and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, `volume_xml` to the address under **Selected URL:** when you open the volume, and `skip_types` to its
   boundary marker types. Put cell numbers in `cells` to check only those cells and their child structures.

   % check: run
   ```python
   import csv
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = []               # your cell numbers, e.g. [476, 410]; [] for the whole volume
   skip_types = [224, 235]  # boundary marker types: placed on chosen sections only (RC1's; use your volume's)
   near = 1                 # a parent location this many sections up or down still counts
   sideways_um = 5.0        # µm: list a child farther than this from every parent location on its section
   show = 3                 # lines to print for each kind; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   index = {z: i for i, z in enumerate(present)}
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per volume pixel
   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   structures = {s["ID"]: s for s in get_all("Structures", **{"$select": "ID,TypeID,ParentID"})}

   # 1. For each structure and section: one location, the box round its locations' centres and the largest radius
   #    (0 for a point; an outline or line counts by its bounding circle)
   FOOTPRINT = ("groupby((ParentID,Z),aggregate(ID with min as Loc,VolumeX with min as X0,VolumeX with max as X1,"
                "VolumeY with min as Y0,VolumeY with max as Y1,Radius with max as R))")
   per = {}
   if cells:  # only your cells and their child structures, 100 numbers per request (the service refuses longer lists)
       ids = sorted(set(cells) | {s["ID"] for s in structures.values() if s["ParentID"] in cells})
       groups = []
       for i in range(0, len(ids), 100):
           groups += get_all("Locations", **{"$apply": f"filter(ParentID in ({','.join(map(str, ids[i:i + 100]))}))/"
                                                       + FOOTPRINT})
   else:
       groups = get_all("Locations", **{"$apply": FOOTPRINT})
   for g in groups:
       per.setdefault(g["ParentID"], {})[int(g["Z"])] = g

   def span(zs):
       return "none" if not zs else (f"{min(zs)}" if min(zs) == max(zs) else f"{min(zs)}-{max(zs)}")

   def apart(a, b):
       """Distance in µm between two sections' footprints seen from above; 0 when they overlap."""
       dx = max(a["X0"] - a["R"] - b["X1"] - b["R"], b["X0"] - b["R"] - a["X1"] - a["R"], 0)
       dy = max(a["Y0"] - a["R"] - b["Y1"] - b["R"], b["Y0"] - b["R"] - a["Y1"] - a["R"], 0)
       return (dx * dx + dy * dy) ** 0.5 * um

   # 2. Each child structure's sections against its parent's
   rows = []
   for sid, by_z in per.items():
       s = structures.get(sid)
       if s is None or s["ParentID"] is None or s["TypeID"] in skip_types:
           continue
       parent = per.get(s["ParentID"], {})
       p_idx = sorted(index[z] for z in parent if z in index)
       worst, off = None, 0
       for z, g in by_z.items():
           if z not in index:
               continue  # a section the volume does not have: another page
           if z in parent:
               d = apart(g, parent[z])
               if d <= sideways_um:
                   continue
               found = ("far sideways", d, g, f"{d:.1f} µm from the parent's locations on this section")
           else:
               steps = min((abs(index[z] - p) for p in p_idx), default=None)
               if steps is not None and steps <= near:
                   continue
               if steps is None:
                   kind = "parent has no locations"
               elif p_idx[0] < index[z] < p_idx[-1]:
                   kind = "inside the parent's run"
               else:
                   kind = "beyond the parent's ends"
               found = (kind, steps or 0, g, "the parent has no locations at all" if steps is None
                        else f"nearest parent location {steps} sections away")
           off += 1
           if worst is None or (found[0] != "far sideways", found[1]) > (worst[0] != "far sideways", worst[1]):
               worst = found
       if worst:
           kind, far, g, how = worst
           p = structures.get(s["ParentID"], {})
           rows.append({"kind": kind, "structure": sid, "type": name.get(s["TypeID"], s["TypeID"]),
                        "parent": s["ParentID"], "parent_type": name.get(p.get("TypeID"), p.get("TypeID")),
                        "sections_off": f"{off} of {len(by_z)}", "child_sections": span(by_z),
                        "section": int(g["Z"]), "how_far": how, "far": far,
                        "parent_sections": span(parent),
                        "location": g["Loc"], "outcome": ""})

   # 3. Counts, the farthest of each kind, and the work list
   kinds = ["beyond the parent's ends", "inside the parent's run", "far sideways", "parent has no locations"]
   rows.sort(key=lambda r: (kinds.index(r["kind"]), -r["far"]))
   for k in kinds:
       these = [r for r in rows if r["kind"] == k]
       print(f"{k}: {len(these)}")
       for r in these[:show]:
           print(f"  {r['type']} {r['structure']} (sections {r['child_sections']}) on {r['parent_type']} {r['parent']}"
                 f" (sections {r['parent_sections']}): {r['sections_off']} sections off; section {r['section']},"
                 f" {r['how_far']}; location {r['location']}")
   with open("children-off-their-cell.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["kind"])
       w.writeheader()
       w.writerows(rows)
   print("work list: children-off-their-cell.csv")
   ```

It takes about a minute and a half for all of RC1, and a few seconds with `cells` set.

Example on RC1 for the whole volume, checked 2026-12-07 (shortened):

```text
beyond the parent's ends: 480
  Postsynapse 64823 (sections 239-341) on Cell 458 (sections 1-259): 1 of 5 sections off; section 341, nearest parent location 72 sections away; location 1260569
  Conventional 148391 (sections 167-171) on Cell 148374 (sections 103-120): 4 of 4 sections off; section 171, nearest parent location 50 sections away; location 1355504
  ...
inside the parent's run: 0
far sideways: 260
  Postsynapse 73709 (sections 266-293) on Cell 68539 (sections 197-303): 1 of 4 sections off; section 293, 135.5 µm from the parent's locations on this section; location 1195682
  ...
parent has no locations: 8
  Postsynapse 60359 (sections 216) on Cell 60358 (sections none): 1 of 1 sections off; section 216, the parent has no locations at all; location 789452
  ...
work list: children-off-their-cell.csv
```

The type names are RC1's; your volume prints its own. Most of RC1's `beyond the parent's ends` lines are two or
three sections past the cell's last location.

The location in the `far sideways` example is a point (`TypeCode` 0) on section 293, while the half's other
locations are on 266 to 268:

% check: odata Locations(1195682)?$select=ID,ParentID
```json
{"ID": 1195682, "ParentID": 73709}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `Postsynapse 64823 (sections 239-341)` | The child, and the first and last section of its locations. |
| `on Cell 458 (sections 1-259)` | Its direct parent, and the parent's first and last section. |
| `1 of 5 sections off` | On how many of the child's sections it lies outside its parent. One of several points at a stray location; all of them at the wrong parent or an unfinished cell. |
| `section 341, nearest parent location 72 sections away` | The child's worst section, and how far it is from the parent. |
| `location 1260569` | A location of the child on that section, for **F12**. |

`children-off-their-cell.csv` has every line, sorted by kind and then by distance, with an empty `outcome` column
for your notes.

## 2. Decide what each one means

In Viking, press **F12**, enter the location, and press **Enter**. Step one section at a time (**=**, **-**) across
the child's sections and to the parent's nearest location. Then find the row that matches:

| `sections off` | What you see in Viking | What it is | Fix |
| --- | --- | --- | --- |
| Some of the child's sections | The listed location lies far from the child's other locations, on another section or in another place | A stray location | Right double-click that location and choose **Delete**. The child's other locations and its links stay. |
| All of them | The child lies on a process of the parent that nobody traced this far: the parent's last location leads to it | The cell is unfinished there | Trace the cell on to the half with an outline on each section ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). |
| All of them | The child lies on another cell's membrane | The wrong parent | Right double-click the child, **Change Parent...**, and click the cell it sits on ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| All of them | The child lies on a process that is not traced as any cell | The process is untraced | Start the cell there, or trace the parent's branch to it if it is the parent's ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)). |
| Any | The child sticks out of the cell by nature, such as a cilium | Right as it is | Nothing; write it in the `outcome` column. |
| Any | You can't tell | | Tag the child `Questionable` or write a note on it ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

A `far sideways` child whose parent has a branch on that section that the box missed, or a branch that is not yet
traced, takes the second or fourth row. For an `inside the parent's run` line, the parent's gap is the thing to
fix: [Find gaps inside a structure's run of sections](find-gaps-inside-a-structures-run-of-sections.md) tells a real
gap from a damaged section.

After **Change Parent...**, check the link between the halves: a half moved onto its partner's cell gives a link from
a cell to itself ([Find synapse halves linked to their own cell](find-synapse-halves-linked-to-their-own-cell.md)).
Halves and cells another annotator made are theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

Run the script again when you are done: a child you fixed is gone from the list.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A boundary marker type fills the list | Its type number is not in `skip_types` | Add it. |
| Many children of one cell listed `beyond the parent's ends`, a few sections past the same end | The cell's tracing stops short of its synapses there | Trace the cell on; the children then drop off the list. |
| Many `far sideways` lines on one section, all a few micrometres off | The section's stored volume positions do not match its registration | Judge from the tissue in Viking. On RC1 see {ref}`RC1 volume positions <rc1-volume-positions-stale>`. |
| A child you fixed is still listed | The change did not save, or the script read the volume first | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public | Open the volume in Viking and copy the address under **Selected URL:**. |
