---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (context menu Properties and Delete; Delete asks with the location count and needs the structure's own user or Review access)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureDeletePrompt.cs (Delete {type} #{id} and its {n} locations?; Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (a list row's right-click menu is the structure's menu)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureGoTo.cs (Structure {id} has no locations to go to.)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (CheckForOrphan: deleting a structure's last location deletes the structure unless it has children, e6c2328e9)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (a structure delete removes its links first)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (FK_Structure_Structure: a structure with child structures cannot be deleted)"
  - "connectomes-docs:source/how-to/list-structures-by-type.md (the Structures tab of a type; linked)"
  - "connectomes-docs:source/how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md (Change Parent; Delete the old half; linked)"
  - "connectomes-docs:source/how-to/recognise-damaged-and-missing-sections-while-tracing.md (Viking steps over missing section numbers; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures with not Locations/any(), Children, SourceOfLinks, TargetOfLinks and Parent expanded; Locations grouped by Z; Structures(60358); script run 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
---

# Find structures with no locations or with locations on a missing section

A read-only script that lists the structures Viking cannot show you: those with no {term}`location` at all, and those
with locations on a section the volume does not have. What to do with each.

Viking shows a structure only through its locations. A structure with none still counts in every list by type or
label, so a class looks bigger than it is. If it is a linked synapse half, the network export holds a connection
with no place in the tissue. If it is a cell with child structures, those synapses belong to a cell with no shape.
A location on a section number the volume does not list is never drawn, because Viking steps over that number
([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)),
but exports and analyses still read it.

This page is for reviewers and leads who check a whole volume, and for annotators who find a number that Viking
cannot go to (`Structure {id} has no locations to go to.`).

## 1. List them

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no
Viking, and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import csv
   import re
   from collections import Counter
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   show = 10      # lines to print in each group; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   present = {int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)}
   print(f"sections in the volume: {len(present)}")
   rows = []

   def row(group, s, **more):
       rows.append({"group": group, "structure": s["ID"], "type": name.get(s["TypeID"], s["TypeID"]),
                    "parent": s.get("ParentID") or "", **more, "outcome": ""})

   # 1. Structures with no locations, with their children, links, label and notes
   FIRST = "Locations($select=ID,Z;$orderby=Z;$top=1)"
   empty = get_all("Structures", **{
       "$filter": "not Locations/any()",
       "$select": "ID,TypeID,ParentID,Label,Notes",
       "$expand": f"Children($select=ID,TypeID;$expand={FIRST}),"
                  f"SourceOfLinks($select=TargetID),TargetOfLinks($select=SourceID),"
                  f"Parent($select=ID;$expand={FIRST})"})
   for s in empty:
       partners = [k["TargetID"] for k in s["SourceOfLinks"]] + [k["SourceID"] for k in s["TargetOfLinks"]]
       kept = [c for c in s["Children"] if c["Locations"]]
       if kept:
           group = "no locations, children with locations"
       elif s["Children"]:
           group = "no locations, only empty children"
       elif partners:
           group = "no locations, linked"
       elif (s["Label"] or "").strip() or (s["Notes"] or "").strip():
           group = "no locations, label or notes"
       else:
           group = "no locations, nothing else"
       near = [c["Locations"][0]["ID"] for c in kept]
       for p in partners:  # a linked half: where its partner is
           near += [l["ID"] for l in get_all(f"Structures({p})/Locations", **{"$select": "ID,Z", "$orderby": "Z", "$top": 1})]
       if s["Parent"] and s["Parent"]["Locations"]:
           near.append(s["Parent"]["Locations"][0]["ID"])
       go = near[0] if near else ""  # a child's, else a partner's, else the parent's first location
       row(group, s, children=" ".join(str(c["ID"]) for c in s["Children"]),
           partners=" ".join(map(str, partners)), notes=len((s["Notes"] or "").strip()), location=go)

   # 2. Locations on sections the volume does not have
   per_z = {g["Z"]: g["N"] for g in get_all("Locations", **{"$apply": "groupby((Z),aggregate($count as N))"})}
   missing = sorted(z for z in per_z if z not in present)
   print(f"sections with locations but not in the volume: {', '.join(map(str, missing)) or 'none'}")
   for z in missing:
       by_structure = Counter()
       for l in get_all("Locations", **{"$filter": f"Z eq {z}", "$select": "ParentID"}):
           by_structure[l["ParentID"]] += 1
       for sid, n in by_structure.items():
           s = requests.get(f"{odata}/Structures({sid})", timeout=60,
                            params={"$select": "ID,TypeID,ParentID",
                                    "$expand": "Locations($select=ID,Z)"}).json()
           elsewhere = [l for l in s["Locations"] if l["Z"] in present]
           row("all locations on missing sections" if not elsewhere else "some locations on a missing section", s,
               section=z, on_missing=n, elsewhere=len(elsewhere),
               location=min(elsewhere, key=lambda l: abs(l["Z"] - z))["ID"] if elsewhere else "")

   # 3. Print each group, and write the work list
   order = ["no locations, children with locations", "no locations, linked", "no locations, only empty children",
            "no locations, label or notes", "no locations, nothing else",
            "all locations on missing sections", "some locations on a missing section"]
   for g in order:
       group = [r for r in rows if r["group"] == g]
       print(f"\n{g}: {len(group)}")
       for r in group[:show]:
           print(f"  {r['type']} {r['structure']}" + (f" on {r['parent']}" if r["parent"] else "")
                 + "".join(f"; {k.replace('_', ' ')} {r[k]}" for k in
                           ("children", "partners", "notes", "section", "on_missing", "elsewhere", "location")
                           if r.get(k) not in (None, "") and not (k == "notes" and r[k] == 0)))
       if len(group) > show:
           print(f"  ... {len(group) - show} more in empty-structures.csv")
   fields = ["group", "structure", "type", "parent", "children", "partners", "notes", "section", "on_missing",
             "elsewhere", "location", "outcome"]
   with open("empty-structures.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=fields, restval="")
       w.writeheader()
       w.writerows(rows)
   print("\nwork list: empty-structures.csv")
   ```

It takes a few seconds on RC1.

Example on RC1, checked 2026-12-07:

```text
sections in the volume: 346
sections with locations but not in the volume: none

no locations, children with locations: 6
  Cell 60358; children 60359; location 789452
  Cell 81985; children 81986; location 945101
  Cell 103661; children 103662; location 1119886
  Cell 164016; children 164018; location 1409011
  Cell 170233; children 170234 170235 170236; location 1442481
  Cell 197945; children 197946; location 1571022

no locations, linked: 5
  Postsynapse 159503 on 5394; partners 18998; location 1371941
  Postsynapse 163014 on 12897; partners 163013; location 1400961
  Postsynapse 167768 on 121524; partners 98309; location 1081400
  BC Conventional Synapse 168475 on 6156; partners 168385; location 1427205
  Glial Adjacency 187157 on 187156; partners 28666; location 437868

no locations, only empty children: 1
  Cell 163219; children 163220

no locations, label or notes: 5
  Cell 5577
  Cell 163212
  Cell 166228
  Cell 187334
  Cell 187408

no locations, nothing else: 27
  Postsynapse 6006 on 171; location 6754
  Postsynapse 27262 on 5502; location 76871
  Postsynapse 27263 on 5502; location 76871
  Cell 59560
  Cell 79160
  Cell 80153
  Cell 80738
  Cell 101740
  Cell 101944
  Cell 163076
  ... 17 more in empty-structures.csv

all locations on missing sections: 0

some locations on a missing section: 0

work list: empty-structures.csv
```

RC1 has no locations on a missing section on that day. Your volume prints its own.

% check: odata Structures(60358)
```json
{"ID": 60358, "TypeID": 1, "ParentID": null}
```

### Read the output

| Group | What it is | Why it matters |
| --- | --- | --- |
| `no locations, children with locations` | A structure, usually a cell, with no locations, whose child structures have some. | The children show in Viking, but their cell has no shape: their synapses connect to a cell nobody can see or trace. |
| `no locations, linked` | A child structure, usually a synapse half, with no locations but a link to a partner. | The connection is in the network export with no position. |
| `no locations, only empty children` | A structure whose children have no locations either. | Nothing to see; it still counts. |
| `no locations, label or notes` | A structure with nothing but a label or a note. | Someone wrote something about it; read that before deleting it. |
| `no locations, nothing else` | No locations, children, links, label or notes. | Inflates counts by type; nothing else. |
| `all locations on missing sections` | Every location of the structure is on a section number the volume does not list. | Viking can't show it at all. |
| `some locations on a missing section` | A structure with locations both on and off the volume's sections. | Viking shows the rest; exports and lengths include the hidden ones. |

The columns: `on 5394` is the parent; `children` and `partners` are structure numbers; `notes 12` is the length of
the notes (the script never prints them); `section` is the missing section; `location` is where to look in Viking
(below). Every line is in `empty-structures.csv`, with an empty `outcome` column.

## 2. Settle each one

Open a structure that has no locations from its type's list: in the **Structure Types** tab, right-click the type
(**Cell** for a cell), **Properties**, tab **Structures**, and click the **Name** header to sort by number
([List the structures of a type](list-structures-by-type.md)). For a child structure, use its parent's **Child
Structures** tab instead. Right-click the row for **Properties** (its label and notes) or **Delete**.

| Group | What to do |
| --- | --- |
| `no locations, children with locations` | Press **F12**, type the `location` (a child's location) and press **Enter**. Find the process the child sits on. If that process is a traced cell, move the child to it with **Change Parent...** ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Move a half to another cell"). If it is not traced, start the cell there and then move the child ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)). When no children are left, delete the empty structure. |
| `no locations, linked` | The `location` is the partner's. Go there with **F12**. If the contact is real, place a new half on the parent cell (the number after `on`), link it to the partner ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse"), then delete the empty half. If there is no contact, delete the empty half and check the partner, which is now unlinked. |
| `no locations, only empty children` | Delete each child from the structure's **Child Structures** tab, then the structure. |
| `no locations, label or notes` | Read the label and notes. If they point to another structure (a number, "merged into", "same as"), copy what is worth keeping into that structure's notes. Then delete. |
| `no locations, nothing else` | Delete. |
| `all locations on missing sections` | Don't delete. Write the structure and section numbers in the parent cell's notes, and report the section ([Report a bad section or registration](report-a-bad-section.md)). Whoever runs the volume decides whether the section comes back or the annotations move. |
| `some locations on a missing section` | Don't delete. Report it as above. Trace the cell on the sections that exist as usual; across the missing number, Viking links the neighbouring sections directly. |

**Delete** asks `Delete {type} #{number} and its 0 locations?`. Check the number and click **Yes**. A delete can't be
undone; it removes the structure's links too. A structure that still has child structures can't be deleted: move or
delete its children first.

Deleting a structure that someone else last edited needs Review rights; without them Viking shows
`Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` Then write in the parent cell's notes
which structure to delete and why, and ask a reviewer
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

After the jump with **F12** or **Ctrl+G**, **Enter** places nothing until you click a location: the jump clears the
location Viking continues from. **Backspace** returns to the location you placed last.

## 3. Check the volume

Run the script again. A deleted structure is gone from the list. A cell whose children you moved moves from
`children with locations` to `nothing else`, ready to delete.

## Limits

- **Only the volume's section list is checked.** A section that is listed but damaged or blank is on
  [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).
- **No record says how a structure lost its locations.** Deleting a structure's last location in Viking deletes the
  structure too, unless it still has child structures: then the structure stays, with no locations.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Go to Structure**: `Structure {id} has no locations to go to.` | The structure has no locations. | Find it in this list and settle it (step 2). |
| The delete fails for a cell listed with children | A structure with child structures can't be deleted. | Move or delete the children first. |
| **Delete structure**: `... Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | Someone else last edited the structure. | Ask a reviewer (step 2). |
| `sections with locations but not in the volume` lists every section | `volume_xml` is another volume's, or did not load. | Set it to the address under **Selected URL:** for this volume. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| A structure you deleted is still listed | The delete did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
