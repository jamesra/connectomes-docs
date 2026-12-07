---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's types appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (a child's parent must be of its type's parent type or of a type above it; a type with no parent type accepts any parent; never itself or a descendant)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Change Parent... on a structure that has a parent or whose type needs one; it picks another parent and cannot remove one)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Select New Parent; Cannot be the parent; Parent refused; Parent not changed)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (ParentID is nullable and not checked against the type tree)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (child structures and which parent; linked, not repeated)"
  - "connectomes-docs:source/how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md (Change Parent, replace, delete; linked)"
  - "connectomes-docs:source/how-to/find-child-structures-on-the-wrong-cell.md (children placed away from their cell; linked)"
  - "connectomes-docs:source/how-to/find-structures-with-no-locations-or-with-locations-on-a-missing-section.md (structures with no locations; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes ID, Name, ParentID; Structures grouped by TypeID and Parent/TypeID, and with ParentID eq null by TypeID; Structures with Parent, Locations, SourceOfLinks and TargetOfLinks expanded; Locations near each child; Structures(129467); script run 2026-12-07)"
---

# Find child structures whose type doesn't fit their parent

A read-only script that checks every {term}`structure` of a volume against the volume's own type tree, and lists
those whose parent doesn't fit their type; then how to fix each one in Viking.

Each {term}`structure type` on a volume has a parent type (or none), and that tree says what a structure of the type
belongs to ([Child structures](../explanation/annotation-conventions.md#child-structures)). The script finds three
kinds of misfit:

| Kind | Example | Why it matters |
| --- | --- | --- |
| `needs a parent, has none` | A synapse half with no cell | It is in no cell's **Child Structures** tab, so per-cell counts and the network export have no cell at that end of the contact. |
| `under a type it may not sit under` | A glial contact placed under a synapse half instead of under a cell | It is counted for the synapse, not for a cell; a query for the cell's children misses it. |
| `no parent type, but under a structure` | A cell placed under another cell | The volume's tree says the type stands alone; here it is stored as a child of the other cell, and shows in that cell's **Child Structures** tab. |

Viking refuses a parent that doesn't fit when you place a child or use **Change Parent...**, but the database does
not check, so a volume can hold misfits. [Find child structures on the wrong
cell](find-child-structures-on-the-wrong-cell.md) is the other check: children whose parent type is right but whose
locations sit away from their cell.

The rule the script applies is Viking's: a child may sit under a structure of its type's parent type, or of any type
above that in the tree. Which types your volume has, and where it puts each, is the volume's own convention
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)); the script
reads the tree from the volume. RC1's types below are examples.

## 1. List them

The script reads the volume's public {term}`OData` service and changes nothing. It needs no account and no Viking.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`.

   % check: run
   ```python
   import csv
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   show = 5       # lines to print in each group; every line goes to the file
   reach = 10.0   # µm: look this far from the child for a structure that may be its parent

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   types = {t["ID"]: (t["Name"].strip(), t["ParentID"])
            for t in get_all("StructureTypes", **{"$select": "ID,Name,ParentID"})}
   name = lambda t: types.get(t, (f"type {t}", None))[0]
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per volume pixel

   def allowed(t):
       """The types a structure of type t may sit under: its parent type and that type's own parent types."""
       chain, up = [], types.get(t, ("", None))[1]
       while up is not None and up not in chain:
           chain.append(up)
           up = types.get(up, ("", None))[1]
       return chain

   # 1. Count structures by their type and their parent's type, and those with no parent by type
   groups = []
   for g in get_all("Structures", **{
           "$apply": "filter(ParentID ne null)/groupby((TypeID,Parent/TypeID),aggregate($count as N))"}):
       t, p = g["TypeID"], g["Parent"]["TypeID"]
       if not allowed(t):
           groups.append(("no parent type, but under a structure", t, p, g["N"]))
       elif p not in allowed(t):
           groups.append(("under a type it may not sit under", t, p, g["N"]))
   for g in get_all("Structures", **{"$apply": "filter(ParentID eq null)/groupby((TypeID),aggregate($count as N))"}):
       if allowed(g["TypeID"]):
           groups.append(("needs a parent, has none", g["TypeID"], None, g["N"]))

   # 2. Each structure in those groups: its sections, links, and the nearest structure it may sit under
   rows = []
   for problem, t, p, n in groups:
       where = f"TypeID eq {t} and " + ("ParentID eq null" if p is None else f"Parent/TypeID eq {p}")
       for s in get_all("Structures", **{
               "$filter": where, "$select": "ID,TypeID,ParentID",
               "$expand": "Parent($select=ID,TypeID,ParentID),"
                          "Locations($select=ID,Z,VolumeX,VolumeY,Radius;$orderby=Z),"
                          "SourceOfLinks($select=TargetID),TargetOfLinks($select=SourceID)"}):
           locs = s["Locations"]
           first = locs[0] if locs else None
           best = None
           if first and allowed(t):
               r = reach / um + (first["Radius"] or 0)  # centres this far away, in volume pixels
               kinds = " or ".join(f"Parent/TypeID eq {a}" for a in allowed(t))
               for l in get_all("Locations", **{
                       "$filter": f"Z eq {first['Z']} and ParentID ne {s['ID']} and ({kinds})"
                                  f" and VolumeX gt {first['VolumeX'] - r:.0f} and VolumeX lt {first['VolumeX'] + r:.0f}"
                                  f" and VolumeY gt {first['VolumeY'] - r:.0f} and VolumeY lt {first['VolumeY'] + r:.0f}",
                       "$select": "ParentID,VolumeX,VolumeY,Radius"}):
                   # edge to edge: circles as drawn, points with radius 0, outlines and lines by their bounding circle
                   d = ((l["VolumeX"] - first["VolumeX"]) ** 2 + (l["VolumeY"] - first["VolumeY"]) ** 2) ** 0.5
                   d = max(0.0, d - (l["Radius"] or 0) - (first["Radius"] or 0)) * um
                   if best is None or d < best[1]:
                       best = (l["ParentID"], d)
           zs = sorted({l["Z"] for l in locs})
           parent = s["Parent"] or {}
           rows.append({"problem": problem, "structure": s["ID"], "type": name(t),
                        "parent": parent.get("ID", ""), "parent_type": name(p) if p is not None else "",
                        "parent_of_parent": parent.get("ParentID") or "",
                        "sections": "none" if not zs else f"{zs[0]:g}" if zs[0] == zs[-1] else f"{zs[0]:g}-{zs[-1]:g}",
                        "links": len(s["SourceOfLinks"]) + len(s["TargetOfLinks"]),
                        "location": first["ID"] if first else "",
                        "may_sit_under": " or ".join(name(a) for a in allowed(t)) or "anything",
                        "nearest": best[0] if best else "", "nearest_um": f"{best[1]:.1f}" if best else "",
                        "outcome": ""})

   # 3. Print each group, and write the work list
   print(f"structure types: {len(types)}; groups that don't fit: {len(groups)}")
   for problem, t, p, n in sorted(groups, key=lambda g: (g[0], name(g[1]))):
       mine = [r for r in rows if r["problem"] == problem and r["type"] == name(t)
               and r["parent_type"] == (name(p) if p is not None else "")]
       print(f"\n{problem}: {name(t)}" + (f" under {name(p)}" if p is not None else "") + f": {n}"
             + f" (may sit under: {mine[0]['may_sit_under'] if mine else '?'})")
       for r in mine[:show]:
           print(f"  {r['type']} {r['structure']}"
                 + (f" under {r['parent_type']} {r['parent']}" if r["parent"] else "")
                 + (f" (which is under {r['parent_of_parent']})" if r["parent_of_parent"] else "")
                 + f"; sections {r['sections']}; links {r['links']}; location {r['location']}"
                 + (f"; nearest {r['may_sit_under']}: {r['nearest']}, {r['nearest_um']} µm" if r["nearest"] != "" else ""))
       if len(mine) > show:
           print(f"  ... {len(mine) - show} more in misplaced-children.csv")
   if not groups:
       print("every structure fits the type tree")
   with open("misplaced-children.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["problem"])
       w.writeheader()
       w.writerows(rows)
   print("\nwork list: misplaced-children.csv")
   ```

It takes about 20 seconds on RC1.

Example on RC1, checked 2026-12-07 (shortened):

```text
structure types: 57; groups that don't fit: 10

needs a parent, has none: Adherens: 1 (may sit under: Cell)
  Adherens 166573; sections 237-238; links 0; location 1420287; nearest Cell: 179, 0.3 µm

needs a parent, has none: Postsynapse: 1 (may sit under: Cell)
  Postsynapse 116931; sections 0; links 0; location 1197415

under a type it may not sit under: Conventional under Postsynapse: 1 (may sit under: Cell)
  Conventional 129467 under Postsynapse 129466 (which is under 129465); sections 209; links 1; location 1288139; nearest Cell: 129465, 0.1 µm

under a type it may not sit under: Glial Adjacency under Conventional: 7 (may sit under: Cell)
  Glial Adjacency 197700 under Conventional 30514 (which is under 30513); sections 197-199; links 0; location 1568221; nearest Cell: 197698, 0.0 µm
  Glial Adjacency 197712 under Conventional 32036 (which is under 32035); sections 209; links 0; location 1568309; nearest Cell: 32035, 0.0 µm
  ...

under a type it may not sit under: Postsynapse under Ribbon Synapse: 1 (may sit under: Cell)
  Postsynapse 163480 under Ribbon Synapse 163403 (which is under 5572); sections none; links 0; location

work list: misplaced-children.csv
```

RC1 had no `no parent type, but under a structure` group that day. Your volume prints its own types.

% check: odata Structures(129467)
```json
{"ID": 129467, "TypeID": 34, "ParentID": 129466}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| The group line | The kind of misfit, the type (and its parent's type), how many structures, and the types the volume's tree allows as parent. |
| `under Postsynapse 129466 (which is under 129465)` | The structure's current parent, and that parent's own parent: often the cell the child was meant for, but not always. |
| `sections`, `links` | The sections the child covers (`none`: it has no locations) and how many structure links it has. |
| `location` | Its first location, for **F12**. |
| `nearest Cell: 179, 0.3 µm` | The nearest structure of an allowed parent type on that section, and the gap between their edges. Circles and points are measured as drawn, outlines and lines by their bounding circle. Nothing is printed when none is within `reach`. |

The nearest structure is a hint, not the answer. A synapse half lies on a membrane between two cells, so the nearest
cell may be the partner. In the example, Conventional 129467 sits under its own partner, Postsynapse 129466, and the
nearest cell, 129465, is that partner's cell: the presynaptic half belongs to the cell on the other side of the cleft.

Every structure, with these columns and an empty `outcome` column, is in `misplaced-children.csv`.

## 2. Fix each one in Viking

1. Press **F12**, type the location number and press **Enter**. Viking centres on the child.
2. Step one section up and down with **+** and **-**, and decide from the tissue what the child is and which cell it
   belongs to ([Recognise structures in the tissue](../explanation/recognise-structures.md)). To see the tissue under
   a line, point at it and press **Del**: that hides it for a while and deletes nothing; **Insert** over the spot
   brings it back.
3. Fix it:

   | What you find | Fix |
   | --- | --- |
   | The type is right; it needs a cell (`needs a parent, has none`) | Right double-click its line, choose **Change Parent...**, and click the cell it lies on ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Move a half to another cell"). |
   | The type is right; it sits under a structure it may not (`under a type it may not sit under`) | The same: **Change Parent...**, then the cell whose membrane or cytoplasm holds it. |
   | The type is wrong too, for example a postsynaptic half that is really the presynaptic side | Viking cannot change a type. Place a new structure of the right type on the right cell, link it, and delete the old one ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Replace a half of the wrong type"). |
   | `sections none` | It has no place in the tissue: [Find structures with no locations or with locations on a missing section](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md). |
   | A piece of a cell placed under another cell (`no parent type, but under a structure`), and it is part of that cell | Merge it into the cell: [Merge a fragment into its cell](merge-a-fragment-into-its-cell.md). |
   | The same, and it is a different cell | **Change Parent...** picks another parent but cannot remove one. Tag the structure **Needs Work** and write in its notes that it should have no parent; ask whoever leads the annotation of the volume. |
   | Nothing in the tissue matches the child | Delete it from its parent's **Child Structures** tab ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Delete the old half"). |
   | You can't tell | Leave it. Tag the location **Questionable** (**Shift+Q**) and write your doubt in a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. If the child is a synapse half with `links 0`, link it to its partner half once its parent is right
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse").
5. Write the outcome in the `outcome` column if you share the list.

**Change Parent...** saves at once, and **Ctrl+Z** does not undo it; use it again to go back. It keeps the child's
locations, links, tags and notes. Viking refuses a parent of a type the child may not sit under, with
`Cannot be the parent: {reason}` beside the pointer. A child another annotator made is theirs to move unless you are
sure ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

When the type tree itself looks wrong for how your project uses a type (many structures of one type listed under the
same parent type), don't move them: ask whoever leads the annotation of the volume whether the tree or the
structures should change.

## 3. Check the volume

Run the script again. A child you moved is gone from the list.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `every structure fits the type tree` | Nothing to fix. | Nothing. |
| No **Change Parent...** on the menu | You right double-clicked a structure whose type has no parent type and that has no parent (a cell). | Right double-click the child's line. |
| **Parent refused**: `That structure cannot be the parent: {reason}.` | The structure you clicked is not of an allowed parent type, or it is the child itself or one of its children. | Click the cell, not another synapse half. |
| **Parent not changed**: `The server did not confirm the new parent of structure {number}, so it was probably not changed (it was #{old}).` | The connection failed, or you have no write rights on the volume. | Check your connection and sign-in, then try again. |
| **F12** shows nothing at the location | The child's type is hidden, or the location is on a section the volume does not have. | [Hide and show structure types](hide-and-show-structure-types.md); for a missing section see [Find structures with no locations or with locations on a missing section](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| A child you fixed is still listed | The change did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |

<!-- media wanted: RC1 location 1568221 (Glial Adjacency 197700 under a Conventional synapse), the "Select New Parent"
line, and the glial cell it should sit under; annotated and plain. -->
