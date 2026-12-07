---
page-kind: how-to
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge: set if the structure leaves the volume at this location; Radius: sqrt(area / pi) of a shape with an area, half the length of a line)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode 1 circle, 4 polygon, 6 smoothed outline: the shapes with an area)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus: Off Edge on the right double-click menu, toggled)"
  - "Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureCommand.cs (Measure Line)"
  - "connectomes-docs:media/scripts/z_truncation.py (volume_ends: first and last section with a TEM tileset; widest shape with an area as the soma; soma cut when the nearer end is closer than its radius)"
  - "connectomes-docs:source/how-to/choose-off-edge-or-untraceable.md, check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md, check-for-edge-effects-by-distance-from-the-volume-edge.md, trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md, bookmarks-and-measuring.md, measure-morphometrics-across-a-class.md, check-a-cells-volume-positions-are-current-before-an-analysis.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (electron-microscopy sections 1 to 371; checked 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations with OffEdge true: none above section 319, none on 371, three on section 1, e.g. Locations(72830) of cell 5294; Structures(5294) 'yAC' sections 1 to 305; Structures(5107) 'GC' sections 79 to 371, two locations on 371, none marked; checked 2026-12-07)"
---

# Estimate how much of a cell lies outside the volume before measuring it

How to find out, before you measure a cell, whether the volume cuts it, where, and roughly how much of it is missing:
from the volume's edges and end sections, the cell's **Off Edge** marks, and the gaps those marks leave.

Why it matters: a volume is a block of tissue, and most cells near its sides or ends go on outside it. Every measure
of a cut cell (soma size, field size, cable length, synapse and partner counts) is a lower bound. Read as a whole
cell, it makes the cell look smaller and less connected than it is, and a class with many cut cells looks smaller
than it is. Knowing how much is missing tells you whether to use the cell, report the measure as a lower bound, or
leave it out.

This page is for one cell, by eye and with a short read-only script. For a whole class there are scripts already:
[Check how truncation at the top and bottom of the volume biases per-cell measures](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md)
and [Check for edge effects by distance from the volume's lateral edge](check-for-edge-effects-by-distance-from-the-volume-edge.md).
The method is general; RC1 is the example.

## Where a volume ends

| Edge | Where it is | How you see it in Viking |
| --- | --- | --- |
| Sides (lateral edge) | Where the imaged tissue stops on each section | Zoom out (**PgDn**): beyond the edge the view is empty on this section and on the sections around it |
| First and last section | The lowest and highest section numbers imaged by electron microscopy | The **Sections** tab lists them; **+** and **-** stop there |
| Holes inside | Missing tiles or a damaged section | A black area with straight sides, or one bad section, with tissue again on the next: not an edge ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)) |

A volume may also hold sections imaged only by light microscopy (molecular channels). They don't count as an end for
tracing: on RC1, section 0 holds only molecular channels and the electron micrographs run from section 1 to 371
([View molecular channels](view-molecular-channels.md)).

## What Off Edge marks tell you, and what they miss

An **Off Edge** mark on a location says the process leaves the volume there
([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). It is the only record of a cut that an
annotator makes, and it has gaps:

- **It exists only where someone set it.** An unmarked end near an edge may be unfinished work, or a cut nobody
  marked.
- **A volume's convention may leave an end unmarked.** RC1 has no Off Edge mark on its last section, 371, and none
  above section 319, although many cells reach section 371; only a few marks are on section 1. On RC1, a cell cut
  at either end is found by its first and last sections, not by marks.
- **A soma is never marked.** A soma cut by an end section has no process end to mark.
- **A fragment has no mark for what is missing.** A process whose soma lies outside the volume can be traced inside
  it, with its marks on the process; nothing records that the soma and the rest of the cell are outside.

So read the marks as evidence of a cut, and their absence as nothing.

## 1. Look at the cell in Viking

1. Go to the cell (**F11** and its number, [Find a cell](find-a-cell.md)).
2. Go to its first and its last section. On each, ask: is the cell still going (the profile is as large as on the
   section before), or does it end? A soma or process that is still large on the volume's end section goes on beyond
   it.
3. Zoom out on the soma's section and on the sections where the field is widest. Does any part reach the side of the
   tissue? Look for **Off Edge** marks there: right double-click a location at the edge, and the menu shows whether
   **Off Edge** is ticked.
4. If the field reaches a side, measure from the soma's centre to the edge of the tissue on the soma's section with
   **Measurement → Measure Line** ([Bookmarks and measuring](bookmarks-and-measuring.md)). Viking measures on the
   section itself, so the distance doesn't depend on the volume's stored positions.

## 2. Check the record with a script (read-only)

The script reads the volume's end sections from its volume description and the cell's locations from the volume's
public OData service; no account, no Viking, and it changes nothing. For each cell it prints its first and last
section, how many of its locations lie on each end section and how many of those are marked Off Edge, its Off Edge
marks on inner sections (the sides), and whether its widest outline (usually the soma) is cut by an end.

1. Install the package:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Run this in Python, with your cell numbers in the last line:

   % check: run
   ```python
   import requests
   from xml.etree import ElementTree

   ODATA = "https://websvc.codepharm.net/RC1/OData"
   VIKINGXML = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   AREA_SHAPES = {1, 4, 6}  # circle, polygon, smoothed outline: the shapes with an area

   def get_all(path, params=None):
       rows, url = [], f"{ODATA}/{path}"
       while url:
           reply = requests.get(url, params=params, timeout=120)
           reply.raise_for_status()
           body = reply.json()
           rows += body.get("value", [body])
           url, params = body.get("@odata.nextLink"), None
       return rows

   xml = ElementTree.fromstring(requests.get(VIKINGXML, timeout=120).content)
   em = [int(s.get("Number")) for s in xml.iter("Section")
         if any((t.get("name") or "").startswith("TEM") for t in s.iter("Tileset"))]
   first, last = min(em), max(em)
   scale = get_all("Scale()")[0]
   dz = scale["Z"]["Value"] / 1000   # section thickness, um
   um = scale["X"]["Value"] / 1000   # um per pixel

   def sphere_outside(r, d):
       """Share of a sphere of radius r beyond a plane d from its centre."""
       return 0.0 if d >= r else (r - d) ** 2 * (2 * r + d) / (4 * r ** 3)

   def outside_check(cell):
       label = get_all(f"Structures({cell})", {"$select": "Label"})[0]["Label"]
       locs = get_all("Locations", {"$filter": f"ParentID eq {cell}",
                                    "$select": "ID,Z,Radius,TypeCode,OffEdge"})
       zs = [loc["Z"] for loc in locs]
       print(f"Cell {cell} ({label}): sections {min(zs)} to {max(zs)}"
             f" of {first} to {last}")
       for end in (first, last):
           on_end = [loc for loc in locs if loc["Z"] == end]
           marked = sum(loc["OffEdge"] for loc in on_end)
           print(f"  on section {end}: {len(on_end)} locations,"
                 f" {marked} marked Off Edge")
       sides = sorted((loc["Z"], loc["ID"]) for loc in locs
                      if loc["OffEdge"] and loc["Z"] not in (first, last))
       print(f"  Off Edge marks on inner sections (section, location): {sides}")
       areas = [loc for loc in locs if loc["TypeCode"] in AREA_SHAPES]
       if areas:
           widest = max(areas, key=lambda loc: loc["Radius"])
           r = widest["Radius"] * um
           d = min(widest["Z"] - first, last - widest["Z"]) * dz
           print(f"  widest outline: location {widest['ID']} on section {widest['Z']},"
                 f" radius {r:.1f} um, {d:.2f} um from the nearer end;"
                 f" about {sphere_outside(r, d):.0%} of a sphere that size lies beyond it")

   for cell in (5294, 5107):
       outside_check(cell)
   ```

On 2026-12-07 the two RC1 cells gave:

| Cell | Sections | On section 1 | On section 371 | Widest outline | Reading |
| --- | --- | --- | --- | --- | --- |
| 5294 (`yAC`) | 1 to 305 | 1 location, marked Off Edge | none | radius 3.9 µm, 2.87 µm from section 1: about 4% beyond | A process leaves through section 1 and is marked. The soma is nearly whole. |
| 5107 (`GC`) | 79 to 371 | none | 2 locations, not marked | radius 8.8 µm, 4.83 µm from section 371: about 13% beyond | Cut at the bottom with no mark: the RC1 gap above. Its soma and its axon go on below section 371 ([Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md)). |

The figures change as annotators trace. One of the marks, in the OData service:

% check: odata Locations(72830)?$select=ID,ParentID
```json
{"ID": 72830, "ParentID": 5294}
```

## 3. Estimate how much is missing

Two rough estimates cover most cases. Both assume a simple shape, so treat them as an order of magnitude, not a
correction.

| Part | Cut by | Estimate | Assumes |
| --- | --- | --- | --- |
| Soma | An end section, at distance *d* from its widest outline (radius *r*) | Share beyond: (*r* − *d*)² (2*r* + *d*) / (4*r*³); the script prints it | The soma is a sphere and the widest outline is its middle. If the widest outline is on the end section itself, the middle may be beyond it: at least half the soma may be missing, and its radius is a lower bound too. |
| Dendritic field | A side, at distance *d* from the soma (Measure Line, step 1), field radius *R* from whole cells of the class | Share beyond: (acos(*d*/*R*) − (*d*/*R*)√(1 − (*d*/*R*)²)) / π | The field is a disc centred on the soma. Wrong for an asymmetric field. |
| Field through the layers | An end section the arbor reaches | Compare the depth range the cell spans with whole cells of its class | The class stratifies alike |
| Partner and synapse counts | Any edge | Roughly the field share beyond, if synapses are spread evenly over the field | Even density; often not true near a soma |

Get *R* from cells of the same class that are not cut
([Measure morphometrics across a class](measure-morphometrics-across-a-class.md)). A soma beyond the side of the
volume can't be estimated this way: the traced part is a fragment, and only its class (if known) says how large the
rest is.

Don't compute *d* from the stored volume positions unless they are current
([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); measure on the
section in Viking instead.

## 4. Decide and record

| Estimate | What to do with the cell |
| --- | --- |
| Nothing reaches an edge | Use every measure as it is. |
| A small share beyond (a few percent), or only a process tip | Use it; report measures of the cut part as lower bounds. |
| A large share beyond, or the soma cut at its middle | Leave it out of size and count statistics for its class; it can still show which classes connect. |
| The soma is outside the volume | A fragment: use it only for the connections it shows. |

Then:

1. Write the estimate in the cell's notes, with the edge and the numbers, for example "soma cut by section 371,
   about 13% beyond (widest outline location 69851)"
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)). The next person to measure the cell starts from
   it.
2. If a process end at an edge has no mark and your volume marks such ends, mark it
   ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). Follow your volume's convention for end
   sections; on RC1 the end sections are not marked.
3. State in your analysis how cut cells were handled, so a reader can repeat it
   ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| The script prints `0 marked Off Edge` for an end section the cell reaches | The volume doesn't mark that end, or nobody marked it | Treat the cell as cut there anyway (step 1 shows how much). |
| The cell ends a few sections before the volume's end | Tracing stopped there, or the cell really ends | Look in Viking: a profile still large on its last traced section is unfinished, not whole. |
| The widest outline is far from the soma | A large outline of another part (a terminal, a varicosity), or the soma was traced as circles smaller than an outline elsewhere | Check the location in Viking (**F12** and its number); estimate the soma by eye. |
| `requests.exceptions.HTTPError: 404` | The cell number doesn't exist in the volume | Check the number ([Find a cell](find-a-cell.md)). |
| An Off Edge mark on an inner section lies inside the tissue | Set on a process lost at missing tiles, not at the edge | Report it to the cell's annotator; it should be **Untraceable** ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). Find them all: [Find Off Edge marks placed away from the volume's edge](find-off-edge-marks-placed-away-from-the-volumes-edge.md). |
