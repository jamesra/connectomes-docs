---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's types appear only as examples; annotation examples use polygons; boundary markers known only by StructureTypeID)"
  - "Viking-Net4.8:AnnotationInterfaces/LocationType.cs (TypeCode 0 point, 1 circle, 3 polyline, 4 polygon, 5 open curve, 6 curve polygon, 7 closed curve)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (StepNSections, SectionExistsInVolume: Viking steps over section numbers the volume does not have)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Ctrl+I and Ctrl+Shift+I: RC1's boundary marker types 224 and 235)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/SectionStructureLinksAnnotationsViewModel.cs (a link line is drawn only between locations on the section shown)"
  - "connectomes-docs:source/how-to/recognise-damaged-and-missing-sections-while-tracing.md (missing and damaged sections; judging a jump; RC1 fold on 253; linked, not repeated)"
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (3 and 4. Pieces and jumps between sections: how to fill a jump; linked)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (alternating sections and Hopscotch in older circle-traced cells; linked)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; Structures ID, TypeID, ParentID; Locations grouped by Z with count, and by ParentID and Z with min ID, min and max VolumeX and VolumeY, max Radius and max TypeCode; Locations(197750), (197748); script run 2026-12-07)"
---

# Find gaps inside a structure's run of sections

A read-only script that lists the places where a cell, or a synapse or gap junction half, has locations on two
sections but none on a good section between them, and how to tell a real gap from a damaged section.

Each structure is traced on every section it passes through
([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). A gap on a good section leaves out a piece
of the cell: a branch or a synapse there is never seen, and lengths, volumes and 3D views are wrong across it. A gap in
a synapse half makes the contact look smaller or split. A gap across a section that is torn, folded or blank is
expected, and should stay.

[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)
checks one cell's long links while you trace. This page checks a whole volume, or all your cells, and every kind of
structure, and uses the gaps themselves to point at damaged sections.

## What the script counts as a gap

For each structure it takes the sections where it has locations, in order, and looks between each pair of
neighbours:

| Group | What it is | What to do |
| --- | --- | --- |
| `gap` | Sections of the volume between the two, and the structure's locations on both sides overlap seen from above: the shape suggests it runs straight through. | Look at each one (step 2). |
| `one section between circles` | One section skipped, and both sides drawn with circles or points. | Older circle-traced cells were drawn on alternating sections ([Annotation conventions](../explanation/annotation-conventions.md)); not an error in itself. Fill them when you redraw the cell with outlines. |
| `jumps sideways` | The two sides do not overlap seen from above. | A branch, a process that runs along the section, or a trace that left its cell: [Find where a trace left its cell](find-where-a-trace-left-its-cell.md). |
| `across damaged or untraced sections only` | Every section between is in your `damaged` list, or holds no location of any structure. | Nothing, once you have looked at those sections. |

Section numbers the volume does not have are never counted: Viking steps over them, and a link from 100 to 103 on
RC1 skips nothing.

Two kinds of structure are not traced on every section on purpose:

- **Boundary markers** ({term}`boundary marker`) are points placed on chosen sections to mark a layer border. Put
  their type numbers in `skip_types` (RC1's are 224 and 235; [Boundary markers](../explanation/boundary-markers.md)
  says how to find your volume's).
- **Cells with a location only every ten sections** (placed while stepping with **Shift+Plus**, which moves ten
  sections) show as long gaps. They are unfinished, not damaged: trace them, or ask whoever placed them.

Note: in older circle-traced cells you will also meet Hopscotch, circles stepping back and forth between two
neighbouring sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). The script lists those as gaps or sideways
jumps; redrawing the process with one outline per section removes them.

## 1. List the gaps

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking,
and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, `volume_xml` to the address under **Selected URL:** when you open the volume, and `skip_types` to its
   boundary marker types. Put your cell numbers in `cells` to check only them and their child structures.

   % check: run
   ```python
   import csv
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = []               # your cell numbers, e.g. [476, 410]; [] for the whole volume
   damaged = []             # sections you have looked at and found unusable, e.g. [253]
   skip_types = [224, 235]  # boundary marker types: placed on chosen sections only (RC1's; use your volume's)
   show = 10                # lines to print; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   structures = {s["ID"]: s for s in get_all("Structures", **{"$select": "ID,TypeID,ParentID"})}

   def top(i):
       """The cell a structure belongs to: its parent's parent ..., or itself."""
       seen = [i]
       while structures.get(seen[-1], {}).get("ParentID") is not None and structures[seen[-1]]["ParentID"] not in seen:
           seen.append(structures[seen[-1]]["ParentID"])
       return seen[-1]

   # 1. Sections of the volume where nobody placed anything: unusable, or never traced
   count = {int(g["Z"]): g["N"] for g in get_all("Locations", **{"$apply": "groupby((Z),aggregate($count as N))"})}
   untraced = [z for z in present if z not in count]
   print("sections with no locations at all:", ", ".join(map(str, untraced)) or "none")

   # 2. For each structure and section: one location, the box round its locations' centres, the largest radius,
   #    and the largest shape code (0 point, 1 circle; higher are lines and outlines)
   per = {}
   for g in get_all("Locations", **{"$apply": "groupby((ParentID,Z),aggregate(ID with min as Loc,"
                                              "VolumeX with min as X0,VolumeX with max as X1,VolumeY with min as Y0,"
                                              "VolumeY with max as Y1,Radius with max as R,TypeCode with max as T))"}):
       per.setdefault(g["ParentID"], {})[int(g["Z"])] = g

   def overlap(a, b):
       """Do the two sections' footprints overlap seen from above? Circles as drawn, points (radius 0) as points,
       outlines and lines by their bounding circle."""
       return (a["X0"] - a["R"] <= b["X1"] + b["R"] and b["X0"] - b["R"] <= a["X1"] + a["R"] and
               a["Y0"] - a["R"] <= b["Y1"] + b["R"] and b["Y0"] - b["R"] <= a["Y1"] + a["R"])

   # 3. Every pair of neighbouring sections of a structure with sections of the volume between them
   rows = []
   for sid, by_z in per.items():
       s = structures.get(sid)
       if s is None or s["TypeID"] in skip_types or (cells and top(sid) not in cells):
           continue
       zs = sorted(by_z)
       for a, c in zip(zs, zs[1:]):
           between = [z for z in present if a < z < c]
           if not between:
               continue  # only missing section numbers between: nothing skipped
           good = [z for z in between if z not in damaged and z not in untraced]
           la, lc = by_z[a], by_z[c]
           circles = la["T"] <= 1 and lc["T"] <= 1
           if not good:
               group = "across damaged or untraced sections only"
           elif not overlap(la, lc):
               group = "jumps sideways"
           elif len(good) == 1 and circles:
               group = "one section between circles"
           else:
               group = "gap"
           rows.append({"group": group, "structure": sid, "type": name.get(s["TypeID"], s["TypeID"]),
                        "cell": top(sid), "from_section": a, "to_section": c, "skipped": " ".join(map(str, good)),
                        "n_skipped": len(good), "drawn_as": "circles" if circles else "outlines or lines",
                        "location": la["Loc"], "next_location": lc["Loc"], "outcome": ""})

   # 4. Counts, the sections with the most gaps, and the first gaps
   groups = ["gap", "one section between circles", "jumps sideways", "across damaged or untraced sections only"]
   for gname in groups:
       print(f"{gname}: {sum(r['group'] == gname for r in rows)}")
   on = {}
   for r in rows:
       if r["group"] == "gap":
           for z in r["skipped"].split():
               on[int(z)] = on.get(int(z), 0) + 1
   print("sections with the most gaps (structures skipping each):",
         ", ".join(f"{z}: {n}" for z, n in sorted(on.items(), key=lambda x: -x[1])[:10]) or "none")
   gaps = sorted((r for r in rows if r["group"] == "gap"), key=lambda r: (-r["n_skipped"], r["cell"]))
   for r in gaps[:show]:
       on_cell = "" if r["cell"] == r["structure"] else f" on cell {r['cell']}"
       print(f"  {r['type']} {r['structure']}{on_cell}: sections {r['from_section']} to {r['to_section']},"
             f" none on {r['skipped']}; location {r['location']}, next {r['next_location']}")
   if len(gaps) > show:
       print(f"  ... {len(gaps) - show} more in section-gaps.csv")
   with open("section-gaps.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["group"])
       w.writeheader()
       w.writerows(sorted(rows, key=lambda r: (groups.index(r["group"]), -r["n_skipped"], r["cell"])))
   print("work list: section-gaps.csv")
   ```

It takes about a minute and a half for all of RC1.

Example on RC1 with `cells = [410]`, checked 2026-12-07 (shortened):

```text
sections with no locations at all: 5, 6, 226
gap: 19
one section between circles: 0
jumps sideways: 5
across damaged or untraced sections only: 10
sections with the most gaps (structures skipping each): 253: 7, 124: 4, 66: 2, 108: 1, 248: 1, 237: 1, 238: 1, 135: 1, 194: 1, 185: 1
  Postsynapse 18343 on cell 410: sections 236 to 239, none on 237 238; location 1423708, next 322519
  Cell 410: sections 65 to 67, none on 66; location 197750, next 197748
  Cell 410: sections 107 to 109, none on 108; location 197800, next 197801
  Cell 410: sections 123 to 125, none on 124; location 197821, next 54680
  Cell 410: sections 252 to 254, none on 253; location 175978, next 175979
  ...
work list: section-gaps.csv
```

For the whole of RC1 on the same day, the sections skipped by the most structures were 253, 124, 222 and 243. The
type names are RC1's; your volume prints its own.

% check: odata Locations(197748)?$select=ID,ParentID,Z,TypeCode
```json
{"ID": 197748, "ParentID": 410, "Z": 67, "TypeCode": 6}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `sections with no locations at all` | Sections of the volume where nobody has placed anything. Usually unusable; look at one once. Gaps across only these go in the last group. |
| `sections with the most gaps` | For each section, how many structures skip it. A section skipped by many structures is probably damaged: look at it first. |
| `sections 65 to 67, none on 66` | The structure has locations on 65 and 67, none on 66, and 66 is a good section as far as the script knows. |
| `location`, `next` | A location of the structure on each side, for **F12**. |

`section-gaps.csv` has every line of every group, with `drawn_as` (circles, or outlines and lines) and an empty
`outcome` column for your notes.

## 2. Tell a real gap from a damaged section

Start with the sections at the top of `sections with the most gaps`, then go through the rest.

1. Press **F12**, enter `location`, and press **+** (or **-**) to the skipped section.
2. Look where the structure should be, and compare with the sections either side
   ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md),
   "See a damaged section"):

   | What you see on the skipped section | What it is | What to do |
   | --- | --- | --- |
   | A fold, tear or black area over the whole section, or over most of it | A damaged section | Add it to `damaged` and run the script again; its gaps move to the last group. |
   | Damage over the structure, but not the whole section | A justified gap | Leave it; say in the cell's notes which section you skipped and why ([Label, tag and add notes](label-tag-and-note-a-structure.md)). |
   | The structure, clearly | A real gap | Fill it (step 3). |
   | The structure, and it branches or touches a partner there | A real gap that hides a branch or a contact | Fill it, then trace the branch or mark the contact. |
   | Another cell where yours should be | Possibly a trace into a neighbour | [Find where a trace left its cell](find-where-a-trace-left-its-cell.md). |
   | A synapse half's density on the skipped section | The half was not carried onto it | Continue the half ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)). |

On RC1, 253 is the fold shown on the damaged-sections page. Cell 410 also skips 66, which few other structures skip:
that one is worth a look first.

Write what you decided in the `outcome` column if you share the list.

## 3. Fill a real gap

Draw an outline round the profile on each skipped section and link it to the locations on either side. The steps,
including removing the long link first, are in [Review a finished cell](review-a-finished-cell.md), "Pieces and jumps
between sections". The long link shows as a line only on a section where both of its locations are drawn, so start
from one of the two ends.

Cells another annotator traced are theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

Run the script again. A filled gap is gone; a gap across a section you added to `damaged` moves to the last group.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| Hundreds of gaps on one section | The section is damaged, or nobody has traced on it yet | Look at it once (step 2); if it is unusable, add it to `damaged`. |
| Many `one section between circles` lines on one cell | The cell was traced on alternating sections with circles | Not an error; fill them when the cell is redrawn with outlines. |
| Long gaps every ten sections on one cell | The cell was placed while stepping ten sections at a time (**Shift+Plus**) | Trace it, or ask whoever placed it. |
| A boundary marker type fills the list | Its type number is not in `skip_types` | Add it. |
| A gap you filled is still listed | The change did not save, or the script read the volume first | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public | Open the volume in Viking and copy the address under **Selected URL:**. |
| A gap's two sides look far apart in Viking although it is listed as `gap` | Stored volume positions are stale, or an outline's bounding circle reaches past the other side | Judge from the tissue; on RC1 see {ref}`RC1 volume positions <rc1-volume-positions-stale>`. |

<!-- media wanted: RC1 cell 410 on sections 65, 66 and 67 side by side (location 197750 to 197748), outlines drawn on
65 and 67 and the bare profile on 66, so the reader sees what a real gap looks like next to the fold on 253. -->
