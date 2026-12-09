---
page-kind: how-to
sources:
  - "Viking-Net4.8:AnnotationInterfaces/ILocationReadOnly.cs (LocationType: circle 1, polygon 4, closed curve 6; circles are CURVEPOLYGON (CIRCULARSTRING ...) in the shape text, outlines POLYGON)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link, Split structure)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "connectomes-docs:source/how-to/split-or-merge-a-cell.md, find-where-a-trace-left-its-cell.md, find-two-cells-traced-through-one-profile.md, audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md, audit-same-cell-chemical-synapses-autapse-or-merged-cells.md, check-a-cell-after-someone-else-merged-or-split-it.md, render-a-cell-in-3d.md, measure-a-cells-stratification-profile.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(476) and (410) Locations with Radius and MosaicShape, Structures(n)/LocationLinks, same-cell StructureLinks; script run on cells 476, 410 and 64939, 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162: AII amacrine cells couple strongly to other AII cells and form no keyholes)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Find cells merged from two cells

How to check a cell for the signs that two cells were traced under one number (two somata, links from the cell to
itself, an abrupt change of calibre or depth), confirm it in Viking, and split the two apart.

Why it matters: a cell merged from two carries both cells' synapses and branches. Its partners, its length, its
field size and its depth profile are all wrong in every export, and a class average that includes it is pulled
towards the other cell's class. Two cells of one class that touch, or that are coupled by gap junctions, are the
easiest to merge by accident: a trace that crosses a junction lands in a profile that looks the same.

Other pages find where a merge happened from other signs; this page doesn't repeat them:

- [Find where a trace left its cell](find-where-a-trace-left-its-cell.md): links whose two locations lie far apart
  sideways.
- [Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md): two cells on the same
  area of one section.
- [Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md) and
  [Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md): each link from
  the cell to itself.

The steps are general; RC1 appears only as an example.

(merged-cell-signs)=
## The signs

| Sign | Why it points to a merge | Not a merge when |
| --- | --- | --- |
| Two somata | A neuron has one soma | One soma is a large outline of a process lying along the section, or a swelling; look at each for a nucleus ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md)) |
| Gap junctions from the cell to itself, in a class that couples to cells of its own class | The trace crossed a junction into a neighbour of the same class | The two branches can be followed, along membrane, back to the cell: sister branches or a keyhole ([Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md)) |
| A chemical synapse from the cell onto itself, often with a gap junction or adherens nearby | The trace crossed a contact between two cells | A confirmed autapse ([Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md)) |
| An abrupt change of calibre that stays: thin on one side of a link, several times wider for the next several sections | Processes of different cells often differ in calibre | A varicosity, a swelling at a synapse, or the step from soma to process; these come back to the old calibre |
| A branch that runs at a depth the rest of the arbor never reaches, or the arbor's depth changes abruptly | Many classes stratify at a narrow depth; two cells of different classes, or two neighbours, differ | A class that stratifies at more than one depth; your volume's papers say which do |

One sign is a reason to look; two at the same place make a merge likely. Which classes couple to their own class,
and at which depths classes stratify, depends on the tissue and the species. In the mammalian retina, for example,
AII amacrine cells couple strongly to other AII cells (Marc et al. 2013). Your volume's papers and notes decide what
to expect.

## 1. Run the check on a cell

The script reads only. It lists, for one cell:

- the groups of soma-sized locations along the sections, and every section with two soma-sized locations apart;
- the calibre jumps on unbranched stretches, steepest first, with the locations on either side;
- every link from the cell to itself.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Change `cell`; for another volume, change `RC1` in `odata`. Set `soma_um` to
   the smallest soma radius of the cells you trace, in micrometres.

   % check: run
   ```python
   import math
   import re
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 476
   soma_um = 2.0  # a location this radius (um) or larger counts as soma-sized; set it for your cells
   gap = 5        # soma-sized locations more than this many sections apart are two groups
   ratio = 3      # a calibre jump: one side of a link this many times wider than the other
   run = 5        # ... measured as the median of this many locations on each side

   def get(path, **params):  # follows the service's paging
       url, rows = f"{odata}/{path}", []
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           if "value" not in page:
               return page
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   nm = get("Scale()")["X"]["Value"]  # nm per pixel
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes", **{"$select": "ID,Name"})}
   info = get(f"Structures({cell})", **{"$select": "Label"})
   locs = {l["ID"]: l for l in get("Locations", **{"$filter": f"ParentID eq {cell}",
                                                  "$select": "ID,Z,Radius,MosaicShape"})}

   def outline(location):  # the shape's points, in the section's own (mosaic) pixels
       wkt = location["MosaicShape"]["Geometry"]["WellKnownText"]
       ring = re.sub(r"[A-Za-z]+", " ", wkt).strip(" (").split(")")[0]  # the outer ring only
       return [tuple(map(float, p.split()[:2])) for p in ring.split(",")]

   def size(location):  # radius in nm: a circle's own, or that of a circle with an outline's area
       if not location["MosaicShape"]["Geometry"]["WellKnownText"].startswith("POLYGON"):
           return location["Radius"] * nm
       p = outline(location)
       area = abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2
       return math.sqrt(area / math.pi) * nm

   def centre(location):
       p = outline(location)
       return ((min(x for x, _ in p) + max(x for x, _ in p)) / 2, (min(y for _, y in p) + max(y for _, y in p)) / 2)

   print(f"cell {cell}, label {info['Label']!r}, {len(locs)} locations")

   # 1. Soma-sized locations: groups along the sections, and two apart on one section
   somas = sorted((l for l in locs.values() if size(l) >= soma_um * 1000), key=lambda l: l["Z"])
   groups = []
   for l in somas:
       if groups and l["Z"] - groups[-1][-1]["Z"] <= gap:
           groups[-1].append(l)
       else:
           groups.append([l])
   print(f"groups of soma-sized locations (radius {soma_um} um or more): {len(groups)}")
   for g in groups:
       top = max(g, key=size)
       print(f"    sections {g[0]['Z']}-{g[-1]['Z']}, largest radius {size(top) / 1000:.1f} um, go to location {top['ID']}")
   apart = {}
   for a in somas:
       for b in somas:
           d = math.dist(centre(a), centre(b)) * nm
           if a["ID"] < b["ID"] and a["Z"] == b["Z"] and d > size(a) + size(b) and d > apart.get(a["Z"], (0,))[0]:
               apart[a["Z"]] = (d, a["ID"], b["ID"])
   for z, (d, a, b) in sorted(apart.items()):
       print(f"    section {z}: two soma-sized locations {d / 1000:.1f} um apart, {a} and {b}")

   # 2. Calibre jumps: along an unbranched stretch, the median radius of `run` locations on each side of a link
   edges = [(e["A"], e["B"]) for e in get(f"Structures({cell})/LocationLinks", **{"$select": "A,B"})
            if e["A"] in locs and e["B"] in locs]
   nbrs = {i: [] for i in locs}
   for a, b in edges:
       nbrs[a].append(b)
       nbrs[b].append(a)

   def side(start, came):  # the `run` locations from start, away from came, if unbranched
       ids, prev, cur = [], came, start
       while cur is not None and len(ids) < run:
           ids.append(cur)
           ahead = [n for n in nbrs[cur] if n != prev]
           prev, cur = cur, (ahead[0] if len(nbrs[cur]) == 2 else None)
       return ids if len(ids) == run else None

   def median_radius(ids):
       return sorted(size(locs[i]) for i in ids)[run // 2]

   jumps = []
   for a, b in edges:
       if len(nbrs[a]) == 2 and len(nbrs[b]) == 2 and abs(locs[a]["Z"] - locs[b]["Z"]) <= 2:
           sa, sb = side(a, b), side(b, a)
           if sa and sb:
               ra, rb = median_radius(sa), median_radius(sb)
               if max(ra, rb) < soma_um * 1000 and max(ra, rb) >= ratio * min(ra, rb):
                   jumps.append((max(ra, rb) / min(ra, rb), locs[a], ra, locs[b], rb, set(sa + sb)))
   shown, seen = [], set()
   for jump in sorted(jumps, key=lambda j: -j[0]):  # one line per jump, at its steepest link
       if jump[1]["ID"] not in seen and jump[3]["ID"] not in seen:
           shown.append(jump)
       seen |= jump[5]
   print(f"calibre jumps of {ratio}x or more on unbranched stretches: {len(shown)}")
   for r, a, ra, b, rb, _ in shown[:10]:
       print(f"    {r:.1f}x: location {a['ID']} (section {a['Z']}, about {ra:.0f} nm)"
             f" - {b['ID']} (section {b['Z']}, about {rb:.0f} nm)")

   # 3. Links from the cell to itself
   same = get("StructureLinks", **{
       "$filter": f"Source/ParentID eq {cell} and Target/ParentID eq {cell}",
       "$expand": "Source($select=TypeID),Target($select=TypeID)"})
   for link in same:
       s, t = types[link["Source"]["TypeID"]], types[link["Target"]["TypeID"]]
       print(f"same-cell link: {s} {link['SourceID']} {'<->' if link['Bidirectional'] else '->'} {t} {link['TargetID']}")
   print("same-cell links:", len(same))
   ```

What the numbers are:

- **Radius** is measured on each section's own (mosaic) image, so it does not depend on the volume positions: a
  circle's radius, or for an outline the radius of a circle with the same area.
- **Groups** are soma-sized locations no more than `gap` sections apart. A soma spans many sections in one group;
  two groups, or two soma-sized locations apart on one section, are what to look at.
- **Calibre jumps** compare the median radius of `run` locations on each side of a link, along stretches with no
  branch, so a single large circle does not count. Varicosities and the step from soma to process still show; the
  check lists places to look, it does not decide.

## 2. Look at each sign in Viking

1. For a soma group or a calibre jump: press **F12**, enter the location number, and step one section at a time
   (**=**, **-**) across the sections the line gives. Never **Shift+=** here.
2. For two somata: look at each for a nucleus. Then follow the cell from one soma towards the other, one section at
   a time. Somewhere on the way the trace crosses from one cell to the other: a link whose two locations sit on
   different profiles, across a membrane, a gap junction or a synapse
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
3. For a calibre jump: check that the profiles on both sides of the link are one process. A thin process that
   continues past the wide one, on the sections either side, is the cell's own; the wide one is a neighbour.
4. For a change of depth: render the cell ([Render a cell in 3D](render-a-cell-in-3d.md)) and look for a branch
   that leaves the arbor's depth, or measure its profile
   ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)). Then follow that branch
   back to the cell in Viking as in step 2.
5. Read the cell's notes and history at those sections
   ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)). A merge or a note about another
   cell there is a strong hint.

The place to fix is the first link where the trace crosses into the other cell. Note the location numbers on either
side of it: right double-click a location; its menu shows **Copy Location ID: {ID}**.

## 3. Split the two cells

1. Split at that link ([Split or merge a cell](split-or-merge-a-cell.md#split-cell)). This needs Review rights;
   without them, write the location numbers and what should happen in the cell's notes, tag it **Needs Work** and
   ask a reviewer. If the two parts are joined at more than one place, delete the other links first (**Links**, the partner's
   row, **Delete Link**), as that page says.
2. The split-off part gets a new number and a copy of the cell's label, tags and notes. Correct its label, and
   remove what belongs to the other cell ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
3. Check each child structure is on the part whose membrane it lies on, and move the ones that are not
   ([Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md)).
   A link that was from the cell to itself now joins the two cells, which is what it should be.
4. If the split-off part is a cell that already has its own number, merge it into that one
   ([Split or merge a cell](split-or-merge-a-cell.md#merge-cells)).
5. Run the check again on both numbers: one soma group each (or none, if a soma lies outside the volume), and no
   same-cell link left that you have not explained.
6. Write in both cells' notes what you split, where and why.

Don't split another annotator's cell without asking: write it in the notes and tell its tracer or your lab lead
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

Keys you need while you fix:

- **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
  does not link its neighbours to each other; link the locations on either side by hand.
- **An annotation in the way:** point at it and press **Del**. It hides for a while; nothing is deleted. **Insert**
  over the spot brings it back early.
- After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do. **Enter** after **Shift+=** makes one link across all ten sections.

## RC1 example

Cells 476 and 410 (both `GAC Aii`, AII amacrine cells by RC1's label,
[Which labels to trust](../explanation/which-labels-to-trust.md)) each have a chemical synapse onto themselves, and
cell 476 two gap junctions with itself. AII cells couple to each other, so these are worth the check. Run the script
with `cell = 476` and `cell = 410` and compare: how many soma groups each shows, where the calibre jumps are, and
whether any of them sit at the sections of the same-cell links. A group or a jump is a place to look, not a verdict;
RC1's sections are cut parallel to the retina's layers, so a process running within a layer lies along a section,
and its outline can be as large as a soma's. These were the data on 2026-12-07.

% check: odata Structures(476)?$select=ID,Label
```json
{"ID": 476, "Label": "GAC Aii"}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `label None` and only a few locations, nothing found | `cell` is a child structure (a synapse half), not the cell | Use the cell's number (**F11**, [Find a cell](find-a-cell.md)). |
| `requests.exceptions.JSONDecodeError: Expecting value` | The volume name or the cell number is wrong, so the service answered with an error page | Check both. |
| No soma group on a cell you know has its soma in the volume | `soma_um` is larger than this cell's soma | Lower `soma_um` and run again. |
| Many soma groups | `soma_um` is smaller than this cell's thick processes | Raise `soma_um`, or look only at groups with a nucleus. |
| Many calibre jumps on one cell | Varicose processes, or circles and outlines mixed along a process | Raise `ratio`; look at the steepest first. |
| After the split, a synapse is on the wrong part | The split gives each child to the part nearest on one section | Move it with **Change Parent...** ([Fix a synapse half on the wrong cell](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
