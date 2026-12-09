---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's types appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link; a structure and one of its ancestors may not, both parent chains walked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs and UI/ParentStructureRule.cs (Change Parent checks the parent's type and that it is not a descendant; it does not look at the half's links)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql (the database refuses only a link to itself and a reciprocal pair; it does not check parents)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/SectionStructureLinksAnnotationsViewModel.cs (a link line is drawn only between locations on the section shown)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Delete on a link line removes only the link)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (an edge from each link's source parent to its target parent)"
  - "connectomes-docs:source/how-to/audit-same-cell-chemical-synapses-autapse-or-merged-cells.md, audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md, find-fragments-that-carry-both-halves-of-one-synapse.md, find-child-structures-whose-type-doesnt-fit-their-parent.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; Structures ID, TypeID, ParentID; StructureLinks; Locations filtered on ParentID in a list of 100, grouped by ParentID with min ID, min and max Z and count; Locations(873248), (1432498); script run 2026-12-07)"
---

# Find synapse halves linked to their own cell

A read-only script that lists every {term}`structure link` of a volume whose two halves both belong to one cell,
through their parents, and tells you which page decides each one.

A synapse or gap junction is two {term}`child structure`s, one on each cell, joined by a link. Network exports draw an
edge from the parent of one half to the parent of the other
([Annotation conventions](../explanation/annotation-conventions.md#links)). When both halves lead up to the same cell,
the cell is connected to itself, and the partner across the cleft loses the connection. Sometimes that is real
(an {term}`autapse`, a {term}`keyhole`); usually one half is on the wrong parent, or the cell carries a neighbour's
branch.

The script follows each half's parent, the parent's parent and so on to the top, so it finds three shapes:

| Shape | Example | Can Viking make it? |
| --- | --- | --- |
| `same parent` | A presynaptic half and a postsynaptic half, both children of one cell | Yes: Viking always lets two children of one parent link. |
| `parents in one chain` | A half on the cell, linked to a half that sits under another of the cell's child structures | No: Viking refuses a link to anything in a half's own {term}`parent chain`. |
| `linked to its own parent` | A half linked to the cell it sits under, or to the structure it sits under | No, for the same reason. |

The last two still reach the database: **Change Parent...** checks the new parent's type, not the half's links, and
the database does not check parents. A half moved under its own partner, or under another child of the same cell,
leaves such a link behind.

Other pages go deeper on one kind each, and this page does not repeat them:
[Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md),
[Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md) and
[Find fragments that carry both halves of one synapse](find-fragments-that-carry-both-halves-of-one-synapse.md).
Use this page for one list over every link kind and every depth, then go to the page the table below names.

## 1. List the links

The script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`. Put your cell numbers in `cells`, or leave it empty for the whole volume.

   % check: run
   ```python
   import csv
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = []  # your cell numbers, e.g. [476, 410]; leave empty for the whole volume
   show = 10   # lines to print; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   structures = {s["ID"]: s for s in get_all("Structures", **{"$select": "ID,TypeID,ParentID"})}

   def chain(i):
       """The structure, its parent, the parent's parent, ... up to the top (the cell)."""
       up = [i]
       while structures.get(up[-1], {}).get("ParentID") is not None and structures[up[-1]]["ParentID"] not in up:
           up.append(structures[up[-1]]["ParentID"])
       return up

   # 1. Links whose two ends lead up to the same top structure
   found = []
   for k in get_all("StructureLinks", **{"$select": "SourceID,TargetID,Bidirectional"}):
       a, b = chain(k["SourceID"]), chain(k["TargetID"])
       if a[-1] != b[-1]:
           continue
       if k["TargetID"] in a or k["SourceID"] in b:
           shape = "linked to its own parent"
       elif a[1:2] == b[1:2]:
           shape = "same parent"
       else:
           shape = "parents in one chain"
       if not cells or a[-1] in cells:
           found.append((a[-1], shape, k))

   # 2. Sections and one location of each half, and each cell's size
   #    (100 numbers per request: the service refuses longer lists)
   def per_structure(ids):
       out, ids = {}, sorted(ids)
       for i in range(0, len(ids), 100):
           for g in get_all("Locations", **{
                   "$apply": f"filter(ParentID in ({','.join(map(str, ids[i:i + 100]))}))"
                             "/groupby((ParentID),aggregate(ID with min as Loc,Z with min as Lo,"
                             "Z with max as Hi,$count as N))"}):
               out[g["ParentID"]] = g
       return out

   where = per_structure({k[e] for _, _, k in found for e in ("SourceID", "TargetID")} | {c for c, _, _ in found})
   per_cell = {}
   for cell, _, _ in found:
       per_cell[cell] = per_cell.get(cell, 0) + 1

   rng = lambda g: "none" if g is None else (f"{g['Lo']}" if g["Lo"] == g["Hi"] else f"{g['Lo']}-{g['Hi']}")
   rows = []
   for cell, shape, k in found:
       s, t = structures[k["SourceID"]], structures[k["TargetID"]]
       ws, wt = where.get(s["ID"]), where.get(t["ID"])
       rows.append({"cell": cell, "cell_locations": where.get(cell, {}).get("N", 0),
                    "same_cell_links": per_cell[cell], "shape": shape,
                    "link": "two-way" if k["Bidirectional"] else "one-way",
                    "source": s["ID"], "source_type": name.get(s["TypeID"], s["TypeID"]),
                    "source_parent": s["ParentID"], "source_sections": rng(ws),
                    "target": t["ID"], "target_type": name.get(t["TypeID"], t["TypeID"]),
                    "target_parent": t["ParentID"], "target_sections": rng(wt),
                    "location": (ws or wt or {}).get("Loc", ""), "outcome": ""})

   # 3. A summary, the first lines, and the work list
   rows.sort(key=lambda r: (r["link"], -r["same_cell_links"], r["cell"]))
   summary = {}
   for r in rows:
       key = (r["shape"], r["link"], r["source_type"], r["target_type"])
       summary[key] = summary.get(key, 0) + 1
   print(f"links whose two halves sit under one cell: {len(rows)} on {len(per_cell)} cells")
   for (shape, link, st, tt), n in sorted(summary.items(), key=lambda x: -x[1]):
       print(f"  {n:5d}  {link:7s} {st} -> {tt} ({shape})")
   print()
   for r in rows[:show]:
       print(f"cell {r['cell']} ({r['cell_locations']} locations, {r['same_cell_links']} such links): {r['link']} "
             f"{r['source_type']} {r['source']} (sections {r['source_sections']}) -> {r['target_type']} "
             f"{r['target']} (sections {r['target_sections']}), {r['shape']}; go to location {r['location']}")
   if len(rows) > show:
       print(f"... {len(rows) - show} more in own-cell-links.csv")
   with open("own-cell-links.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print("work list: own-cell-links.csv")
   ```

It takes about 30 seconds on RC1.

Example on RC1, checked 2026-12-07 (shortened):

```text
links whose two halves sit under one cell: 324 on 179 cells
    172  two-way Gap Junction -> Gap Junction (same parent)
     81  two-way Adherens -> Adherens (same parent)
     30  one-way Conventional -> Postsynapse (same parent)
     18  two-way Unknown -> Unknown (same parent)
      8  one-way Ribbon Synapse -> Postsynapse (same parent)
  ...

cell 476 (3161 locations, 4 such links): one-way Conventional 169284 (sections 267-268) -> Postsynapse 16481 (sections 267-268), same parent; go to location 1432498
cell 180 (1518 locations, 2 such links): one-way BC Conventional Synapse 94888 (sections 240-244) -> Postsynapse 65966 (sections 242-244), same parent; go to location 1060602
...
work list: own-cell-links.csv
```

The type names are RC1's; your volume prints its own. On that day RC1 had no link of the other two shapes; the
script still looks for them.

% check: odata Locations(1432498)?$select=ID,ParentID
```json
{"ID": 1432498, "ParentID": 169284}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| The summary lines | How many links of each kind, direction and shape. One-way links come first in the list below it. |
| `3161 locations` | The size of the cell. A few locations means a {term}`fragment`. |
| `4 such links` | How many of this cell's links lead back to itself. Several near the same sections suggest two cells traced as one. |
| `sections 267-268` | The first and last section of each half. Halves with no section in common show no link line in Viking: it draws a line only between locations on the section shown. |
| `go to location` | A location of the first half, for **F12**. |

`own-cell-links.csv` has every line, with each half's parent and an empty `outcome` column for your notes.

## 2. Decide what each one means

Look at each link in Viking: press **F12**, enter the location, and step one section at a time (**=**, **-**) across
both halves' sections and two or three past them. Then find the row that matches:

| What you find | What it usually means | Where to decide and fix it |
| --- | --- | --- |
| `parents in one chain` or `linked to its own parent` | A half was moved under the wrong structure after it was linked, or under its own partner | Give the half its cell as parent: **Change Parent...** ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)); then [Find child structures whose type doesn't fit their parent](find-child-structures-whose-type-doesnt-fit-their-parent.md) for others like it. |
| A one-way link on a cell of a few locations | Both halves of one synapse were put on a fragment | [Find fragments that carry both halves of one synapse](find-fragments-that-carry-both-halves-of-one-synapse.md) |
| A one-way link on a large cell | A half on the wrong cell, a trace into a neighbour, or a real autapse | [Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md) |
| A two-way link (a gap junction or another contact without direction) | A keyhole or sister branches, or the same errors | [Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md) |
| Several such links near the same sections, of any kind | Two cells traced as one | [Find cells merged from two cells](find-cells-merged-from-two-cells.md) |

Write what you decided in the `outcome` column if you share the list.

## 3. Fix

The pages in the table give each fix in full. The three you need most:

- **A half on the wrong parent:** right double-click the half, choose **Change Parent...**, and click the cell it
  belongs to. The link stays and now joins two cells.
- **A link between the wrong halves:** go to a section where both halves have a location, right double-click the link
  line and choose **Delete**. That removes the link only; link each half to its real partner. If the halves share no
  section there is no line to click: see "Remove a wrong link" in
  [Check that linked halves sit on sections near each other](check-that-linked-halves-sit-on-sections-near-each-other.md).
- **A real self contact:** keep it, and write `autapse`, `keyhole` or `sister branches` and the location number in the
  cell's notes ([Label, tag and add notes](label-tag-and-note-a-structure.md)), so the next check knows it was looked at.

Halves and cells another annotator made are theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

Run the script again afterwards. A link you fixed is gone from the list; one you kept stays, with your note.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `links whose two halves sit under one cell: 0` for a cell you know has one | A number in `cells` is a child structure, not the cell | Use the cell's number (**F11**, [Find a cell](find-a-cell.md)). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| Viking refuses the link with `... is a parent of the other structure, and a structure cannot be linked to its parents` | The half is still under the structure you are linking it to | **Change Parent...** first, then link. |
| `sections none` for a half | The half has no locations | [Find structures with no locations or with locations on a missing section](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md) |
| A link you fixed is still listed | The change did not save, or the script read the volume first | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
