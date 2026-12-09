---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (IsUnverifiedTerminal: fewer than two links and no Terminal, Off Edge, Varicosity Cap or Untraceable)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SectionExistsInVolume: + and - step over missing section numbers)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace: Enter links a new location to the one placed last, on any section)"
  - "connectomes-docs:source/reference/annotation-records.md (VolumeX, VolumeY; LocationLinks A, B; Tags)"
  - "connectomes-docs:source/how-to/recognise-damaged-and-missing-sections-while-tracing.md, list-a-volumes-untraced-sections.md, find-gaps-inside-a-structures-run-of-sections.md, find-unlinked-location-islands-inside-a-cell.md, choose-off-edge-or-untraceable.md, trace-across-a-branch-point-and-a-tangential-process.md (linked, not repeated)"
  - "connectomes-docs:source/tutorials/settle-one-cells-unmarked-ends.md (one cell's ends, including one before missing sections; linked)"
  - "connectomes-docs:source/explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md (FinalStosMap is a chain; Grid32.VikingXML lists its pairs; linked)"
  - "RC1 chain VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/Grid32.VikingXML (stos controlSection, mappedSection: 223 onto 219, 222 onto 221, nothing onto 222; 2026-12-07)"
  - "RC1 StosMap entry 223 -> 219, operator's note via Dispatcher, 2026-12-07 (a huge hole in 222; 221 introduces warp)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (section numbers)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations of top-level structures with fewer than two links on sections 219 to 223, and their structures' locations across; script run 2026-12-07, and with spans = None on the whole volume)"
---

# Find open ends next to a missing or damaged section

A read-only list of the open ends of cells where the registration chain steps over sections, so someone can carry
each one across.

A missing or damaged section is not a reason to stop tracing
([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).
Yet that is where tracing often stops: the next section is not there, or is hard to read, and the annotator moves
on. Each such end leaves the cell short, with its branches and synapses beyond it uncounted. The list finds these
ends in one pass, groups them by what is needed, and you carry them across in Viking.

## Where the chain steps over a section

Nornir registers each section onto a neighbour on the side of the {term}`center section`. The pairs form a chain,
kept in the volume's {term}`StosMap` and published as a {term}`VikingXML`
([How StosMaps pick the pairs each VikingXML lists](../explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md)).
Most sections are registered onto the next number. The chain steps over a number in two cases:

- **The number is missing**: the volume has no section with it.
- **The section is a leaf of the chain**: it is registered onto one neighbour, but no section is registered onto it.
  The next section is registered past it instead, so a poor match on this section is not carried on to every section
  beyond it ([Edit a StosMap](edit-a-stosmap.md)). Reasons include damage, a hole in the section, and warp.

Damage comes in degrees. A small tear or fold leaves the section in the chain; a large hole, or a section that would
bend its neighbours' registration, can make it a leaf. So a leaf is not always unreadable, and a section in the chain
can still be damaged in places. The step in Viking decides what can be traced.

An example from RC1: the chain registers section 223 onto 219. The operator's note on that entry says 222 has a huge
hole and 221 introduces warp. Section 222 is registered onto 221, and nothing is registered onto 222: it is a leaf.

Traces across such a stretch may need more care: the tissue on the sections in between can be torn, folded, warped
or missing, and a process can move further between the span's two end sections than between neighbours. What to look for:

- [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)
  (carrying a cell over a section you skip, and judging a link that jumps sections);
- [Trace a cell across a fold](trace-a-cell-across-a-fold.md) and
  [Tell a fold's crease from a membrane](tell-a-folds-crease-from-a-membrane.md);
- [Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md);
- [Tell a knife mark or chatter from a membrane](tell-a-knife-mark-or-chatter-from-a-membrane.md);
- [Trace a cell across a tile seam](trace-a-cell-across-a-tile-seam.md).

## What the script finds

- **A span** is a run of sections from one section to the section the chain registers past the step, for example
  219 to 223. Overlapping steps are merged into one span. You give the spans to check, or the script reads them from
  the chain VikingXML.
- **An open end** is a location with fewer than two links and no **Terminal** or **Off Edge** mark, the rule Viking's
  **IsUnverifiedTerminal** column uses. {term}`Varicosity Cap` ends are left out; {term}`Untraceable` ends are listed in a
  group of their own.
- **Pointing into the span**: the end lies on a section of the span, and its one link goes away from the span's far
  end, or it has none. Its `carry_to` is the far end.
- Only **top-level structures** (cells and others with no parent) are read. Synapse and gap junction halves often
  have a single location and would fill the list.

Each end is put in one group, from the location of the same structure nearest to it (in volume position) on the
sections between it and `carry_to`:

| Group | Means | Usually |
| --- | --- | --- |
| `carry across` | No location of the structure within `near_um` on those sections. | Trace across. |
| `link to the location across` | A location of the structure lies within `near_um`, and it is an open end too. Both ends are listed. | Link the two. |
| `crossed beside it` | A location of the structure lies within `near_um`, and it is already linked back towards this side: the structure crosses there, through another location. | This end is a second profile on its section: a branch to carry across, or a duplicate to delete. |
| `no link` | A single location with no link at all. | A stray location ([Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md)). |
| `tagged Untraceable` | Someone tagged the end **Untraceable**. | Look again: was it lost at the span or in the tissue? |

`near_um` is 5 µm by default.

## 1. List the ends

The script reads the volume's public {term}`OData` service and its {term}`VikingXML`. It needs no account and no
Viking, and it changes nothing.

1. Install the package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. Set `spans` to the stretches you
   want checked, as `(first section, last section)`; the example checks RC1's 219 to 223. Set `spans = None` to check
   every place the chain steps over sections: the script then reads the pairs from `chain_xml` and merges them.
   For another volume, change `RC1` in `odata`, `volume_xml` to the address under **Selected URL:** when you open the
   volume, and `chain_xml` to the chain VikingXML in the same folder (ask the volume's operators which one it is).

   % check: run
   ```python
   import csv
   import re

   import requests
   import xml.etree.ElementTree as ET

   odata = "https://websvc.codepharm.net/RC1/OData"
   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   chain_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/Grid32.VikingXML"  # the registration chain
   spans = [(219, 223)]  # sections to check, as (first, last); None: every place the chain steps over sections
   near_um = 5  # a location of the same structure this close across the span probably only needs a link

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           r = requests.get(url, params=params, timeout=600)
           page = r.json() if r.headers.get("Content-Type", "").startswith("application/json") else {}
           if "value" not in page:
               raise RuntimeError(f"OData answered {r.status_code} {r.reason} for {path}: "
                                  f"{page.get('error', {}).get('message', '')}")
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def batches(ids):  # the service refuses lists longer than 100 numbers
       ids = sorted(ids)
       for i in range(0, len(ids), 100):
           yield ",".join(map(str, ids[i:i + 100]))

   def tag_names(xml):
       try:
           return {a.get("Name") for a in ET.fromstring(xml).iter("Attrib")} if xml else set()
       except ET.ParseError:  # a few old records hold a bare ";" instead of XML
           return set()

   # 1. The spans: where the chain registers a section onto one more than one number away, overlapping steps merged
   present = sorted(int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text))
   if spans is None:
       pairs = re.findall(r'<stos controlSection="(\d+)" mappedSection="(\d+)"', requests.get(chain_xml, timeout=120).text)
       steps = sorted((min(int(c), int(m)), max(int(c), int(m))) for c, m in pairs if abs(int(c) - int(m)) > 1)
       spans = []
       for a, b in steps:
           if spans and a < spans[-1][1]:
               spans[-1] = (spans[-1][0], max(b, spans[-1][1]))
           else:
               spans.append((a, b))

   type_name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per mosaic pixel

   # 2. On each span's sections: locations of top-level structures (cells, not their synapses) with fewer than two
   #    links and no Terminal or Off Edge mark, that point into the span
   ends = []
   for a, b in spans:
       zs = ",".join(str(z) for z in range(a, b + 1) if z in present)
       for loc in get_all("Locations", **{
               "$filter": f"Z in ({zs}) and Parent/ParentID eq null and Terminal eq false and OffEdge eq false"
                          " and LocationLinksA/$count add LocationLinksB/$count lt 2",
               "$select": "ID,ParentID,Z,VolumeX,VolumeY,Radius,Tags",
               "$expand": "Parent($select=TypeID),LocationLinksA($select=B;$expand=LocationB($select=Z)),"
                          "LocationLinksB($select=A;$expand=LocationA($select=Z))"}):
           z = int(loc["Z"])
           linked = [k["LocationB"]["Z"] for k in loc["LocationLinksA"]] + [k["LocationA"]["Z"] for k in loc["LocationLinksB"]]
           tags = tag_names(loc["Tags"])
           if "Varicosity Cap" in tags:  # an end mark of its own
               continue
           if z < b and all(n < z for n in linked):    # points up, into the span (or has no link)
               loc["across"] = b
           elif z > a and all(n > z for n in linked):  # points down, into the span
               loc["across"] = a
           else:
               continue
           loc["linked"] = "none" if not linked else "below" if linked[0] < z else "above"
           loc["untraceable"] = "Untraceable" in tags
           loc["span"] = (a, b)
           ends.append(loc)

   # 3. The locations of the same structures on the sections between each end and its carry_to, and whether each is linked back
   #    towards the end's side (then the structure already crosses the span there)
   targets = {}
   for e in ends:
       z, c = int(e["Z"]), e["across"]
       e["ahead"] = [n for n in range(min(z, c), max(z, c) + 1) if n != z and n in present]
       for n in e["ahead"]:
           targets.setdefault(n, set()).add(e["ParentID"])

   beyond = {}
   for z, parents in targets.items():
       for ids in batches(parents):
           for loc in get_all("Locations", **{
                   "$filter": f"Z eq {z} and ParentID in ({ids})", "$select": "ID,ParentID,Z,VolumeX,VolumeY",
                   "$expand": "LocationLinksA($select=B;$expand=LocationB($select=Z)),"
                              "LocationLinksB($select=A;$expand=LocationA($select=Z))"}):
               loc["back"] = [k["LocationB"]["Z"] for k in loc["LocationLinksA"]] + [k["LocationA"]["Z"] for k in loc["LocationLinksB"]]
               beyond.setdefault((z, loc["ParentID"]), []).append(loc)

   rows = []
   for e in ends:
       a, b = e["span"]
       there = [l for n in e["ahead"] for l in beyond.get((n, e["ParentID"]), [])]
       dist = [(((l["VolumeX"] - e["VolumeX"]) ** 2 + (l["VolumeY"] - e["VolumeY"]) ** 2) ** 0.5 * um, i)
               for i, l in enumerate(there)]
       d, i = min(dist, default=(None, None))
       near = there[i] if d is not None and d <= near_um else None
       crossed = near is not None and any((n - near["Z"]) * (e["Z"] - near["Z"]) > 0 for n in near["back"])
       rows.append({"location": e["ID"], "structure": e["ParentID"],
                    "type": type_name.get(e["Parent"]["TypeID"], e["Parent"]["TypeID"]),
                    "section": int(e["Z"]), "carry_to": e["across"], "span": f"{a} to {b}",
                    "linked": e["linked"], "untraceable": e["untraceable"],
                    "nearest_um": "" if d is None else round(d, 1), "nearest": "" if near is None else near["ID"],
                    "nearest_section": "" if near is None else int(near["Z"]),
                    "crossed": crossed, "outcome": ""})

   def group(r):
       if r["untraceable"]:
           return "tagged Untraceable"
       if r["linked"] == "none":
           return "no link"
       if r["crossed"]:
           return "crossed beside it"
       return "link to the location across" if r["nearest"] else "carry across"

   order = ["carry across", "link to the location across", "crossed beside it", "no link", "tagged Untraceable"]
   for r in rows:
       r["group"] = group(r)

   rows.sort(key=lambda r: (order.index(r["group"]), r["section"], r["structure"], r["location"]))
   print(f"open ends: {len(rows)}; " + ", ".join(f"{g}: {sum(r['group'] == g for r in rows)}" for g in order))
   for g in order[:3]:
       for r in [r for r in rows if r["group"] == g][:2]:
           print(f"  location {r['location']} ({r['type']} {r['structure']}), section {r['section']}: {g};"
                 f" carry to {r['carry_to']}"
                 + (f"; location {r['nearest']} on {r['nearest_section']} is {r['nearest_um']} µm away" if r["nearest"] else ""))

   with open("open-ends.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["location"])
       w.writeheader()
       w.writerows(rows)

   print("work list: open-ends.csv")
   ```

One span takes under a minute on RC1; `spans = None` takes several minutes.

Example on RC1, sections 219 to 223, checked 2026-12-07:

```text
open ends: 2747; carry across: 1284, link to the location across: 81, crossed beside it: 1320, no link: 61, tagged Untraceable: 1
  location 478077 (Cell 341), section 219: carry across; carry to 223
  location 323443 (Cell 573), section 219: carry across; carry to 223
  location 1241506 (Cell 309), section 219: link to the location across; carry to 223; location 1241441 on 220 is 1.3 µm away
  location 121029 (Cell 483), section 219: link to the location across; carry to 223; location 121035 on 221 is 0.1 µm away
  location 508219 (Cell 142), section 219: crossed beside it; carry to 223; location 1269973 on 221 is 1.9 µm away
  location 1182908 (Cell 142), section 219: crossed beside it; carry to 223; location 142387 on 220 is 4.0 µm away
work list: open-ends.csv
```

The type names (`Cell`) are RC1's; your volume prints its own. Many of these ends lie on sections inside the span
that can be traced, and some are ordinary open ends that have nothing to do with the step: the list is where to look,
and the step in Viking decides. The fourth end above, for example, is cell 483's location 121029 on section 219, with
another of its locations 0.1 µm away on 221:

% check: odata Locations(121029)?$select=ID,ParentID
```json
{"ID": 121029, "ParentID": 483}
```

Each row of `open-ends.csv` also holds `carry_to` (the far end of the span), `span`, `linked` (which side the end's
one link goes to), `nearest`, `nearest_section` and `nearest_um` (the nearest location of the structure between the
end and `carry_to`, if within `near_um`), and an empty `outcome` for you to fill.

To share the work, sort the file by `structure` and give each annotator their own cells, or split it by span.

## 2. Carry each end across

Changing an end changes another annotator's cell: check who is working on it first
([Work alongside other annotators](work-alongside-other-annotators.md)).

1. Press **F12**, type the `location` number and press **Enter**.
2. Do what the group needs:

   | Group | What to do |
   | --- | --- |
   | `carry across` | Press **=** or **-** towards `carry_to`. Across missing numbers, Viking steps straight over them. On each section the volume has, the end's arrow circle shows where to look: if the process can be seen there, continue onto it as on any section ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Continue onto the next section"), and so on to `carry_to`. Trace on to the branch's real end and mark it. |
   | `link to the location across` | Go to `nearest` (**F12**) and check it is the same process. If it is, link the two ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"). |
   | `crossed beside it` | Look at both locations on this section. Two profiles of one branching process: carry this one across as a branch ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)). The same profile drawn twice: delete this location. |
   | `no link` | Settle it as an island ([Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md)). |
   | `tagged Untraceable` | Look across once more. If you find the process, remove the tag (**Shift+U**) and carry it across. |

   Viking draws arrow circles only from the section next to the one you view, and missing numbers don't count. So
   across a section where nothing can be placed, neither the arrow nor a link drag reaches the far side; see
   [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md),
   "Troubleshooting".

3. When you can't pick the process up across the span with confidence, tag the end **Untraceable** (**Shift+U**) with
   a note naming the sections, for example "lost between sections 219 and 223"
   ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).
4. Say in the cell's notes which sections you crossed
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)), and write what you did in `outcome`.
5. Run the script again. An end you carried across, linked, marked or tagged drops out, or moves to `tagged
   Untraceable`.

When many ends stop at a section and it looks bad, tell the operators
([Report a bad section or registration](report-a-bad-section.md)).

```{note}
In older cells drawn with circles you may meet Hopscotch: circles stepping back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). In a span its turning circles can show up
as open ends or as `crossed beside it`. Redraw such a stretch with an outline round the whole profile
([Draw outlines](draw-outlines-pen-and-segmentation.md)).
```

## Limits

- **Volume positions.** "Nearest" is measured in volume positions (`VolumeX`, `VolumeY`), a cache that can be out of
  date after a registration change ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
  On stale positions the groups are less reliable; the step in Viking decides.
- **The chain shows only the steps.** A section damaged in part but still in the chain is not a span to the script,
  and an end stopped at such a tear is an ordinary open end
  ([Settle one cell's unmarked ends](../tutorials/settle-one-cells-unmarked-ends.md)). Give such sections as a span
  of your own.
- **The first and last sections** are not spans. Ends there are in
  [Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `RuntimeError: OData answered 404 Not Found for StructureTypes` | A wrong volume name in `odata`. | Use the volume's name as Viking shows it under **Selected URL:**. |
| `RuntimeError: OData answered 400 Bad Request for Locations: ...` | The service refused the query; the message after the colon says why. | Check you pasted the whole script unchanged. |
| `open ends: 0` with `spans = None` | `chain_xml` lists no pair more than one section apart: the chain has no steps, or it is not the chain VikingXML. | Ask the volume's operators for the chain VikingXML's address. |