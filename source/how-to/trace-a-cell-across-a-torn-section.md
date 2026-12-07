---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "nornir:.cursor/skills/rescue-damaged-section/SKILL.md (a torn-off piece is moved as one block of tiles; a tear with no shared tissue is placed by hand or from the adjacent sections; placement-only moves on the Translated layout)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (annotations follow their tiles; a repaired tear gives one shift cluster per piece; shapes over the overlap of two pieces are listed for the annotators)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Section menu: Colorize Tiles)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace: Enter links to the location placed last, on any section; OnToggleLocationTag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag, Shift+Q; Untraceable, Shift+U)"
  - "connectomes-docs:media/scripts/damaged_section_figures.py (the tear on RC1 section 257, between 256 and 258; tissue beside it fits no single map to 258)"
  - "connectomes-docs:source/how-to/recognise-damaged-and-missing-sections-while-tracing.md, check-your-cells-after-a-section-was-rebuilt-or-remapped.md, use-unknown-structure-the-questionable-tag-or-a-note.md, tell-a-crossing-or-touching-process-from-a-branch.md, draw-outlines-pen-and-segmentation.md, report-a-bad-section.md (linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (section numbers)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); locations of cells on section 257 linked once to 256 and once to 258, with VolumeX, VolumeY; script run on sections 257, 255 and 250, 2026-12-07)"
---

# Trace a cell across a torn section

How to recognise a tear in Viking, follow a process across it, tell it from a cell boundary, and decide when to tag a
location **Questionable**, including after the operators have rebuilt the section's {term}`mosaic` and moved a torn
piece.

Why it matters: a tear moves tissue sideways on one {term}`section` only. A trace that follows the moved tissue
jumps sideways and back; a trace that ignores it lands on a neighbouring process. Either way the cell can pick up a
wrong branch or lose a real one, and every skeleton, contact and synapse count built from it inherits the error.

How a tear, a fold and missing tiles look side by side, and how to carry a cell over a section you skip, are in
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).
This page is about the tissue on either side of the tear.

## What a tear does to the section

A section can tear while it is cut or picked up. The two sides pull apart, and the gap between them holds no tissue:
the beam passes through it freely, so it is white in Viking. Three things follow:

- **The tissue beside the gap has moved.** Each side is pushed away from the gap, so a process close to the tear sits
  aside, on this section only, from where it is on the sections above and below. The two sides move in opposite
  directions.
- **The gap hides a strip of tissue.** A process that crossed the line of the tear has no profile on this section
  there. It reappears on the next sections.
- **The two edges don't fit together.** The tissue was stretched as it tore, so the edges are ragged and don't match
  like the pieces of a cut.

The registration bends each section smoothly onto its neighbours. It does not close the gap, and a shift of about a
micrometre beside it often stays in Viking (the RC1 example below).

## What a mosaic rebuild changes

Sometimes a tear also breaks the mosaic: a torn-off piece is placed in the wrong spot, overlaps the rest, or sits
apart with a straight edge along {term}`tile` borders. **Section → Colorize Tiles** shows whether an edge follows tile
borders. That is a mosaic error: report it ([Report a bad section or registration](report-a-bad-section.md)).

The operators can rebuild the section and move the piece as one block of tiles, so it sits as close as the tissue
allows to the rest of the section and to the sections beside it. Your outlines on the piece move with its tiles
([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).
After a rebuild:

- the white gap is still there: no rebuild can image tissue that is not on the grid;
- the small sideways shift beside the gap stays: it is in the tissue, not in the mosaic;
- a shape you drew across the old overlap of two pieces may now sit on the wrong piece; the operators list these
  for you.

## Follow a process across the tear

Work with outlines ([Draw outlines](draw-outlines-pen-and-segmentation.md)). Before you place anything on the torn
section, step to it and back (**-**, **+**) a few times and find the tear: a white band, often crossing the whole
section, with tissue on both sides.

1. On the last section before the tear, place the cell's outline as usual.
2. Step onto the torn section. Find your process by its neighbours, not by position: the same group of processes
   (a large dendrite, a cluster of small profiles, a soma edge) is there, shifted together by the same amount.
3. Decide where your process is:

   | Where the process is on the torn section | What to do |
   | --- | --- |
   | Clear of the gap, shifted with its neighbours | Outline it where it is now. The link will jump sideways by about the shift; that is right. |
   | Cut by the gap: part on one side, or none at all | Place nothing on this section. Step on to the next good section and press **Enter** to link across ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section"). |
   | On both sides of the gap, two parts of one profile | Place nothing on this section, as above. Two outlines of one process on one section would read as a branch. |

4. Never draw into the white gap. An outline over empty resin adds area and volume the cell doesn't have.
5. Say in the cell's notes which section was torn and which sections you linked across
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## Tell a tear from a cell boundary

Inside a process, a tear can look like a boundary that splits one profile into two. Check:

| Sign | Tear | Cell boundary |
| --- | --- | --- |
| What lies between the two sides | White, empty: no membrane | Two dark membranes with a thin space between them |
| Edges | Ragged, the same along every process the tear crosses | Smooth, following each cell's shape |
| Length | Runs straight on through many processes, often across the section | Goes round one profile |
| Sections above and below | No line there: the process is one profile | The same boundary, moved a little |
| Contents on the two sides | The same: vesicles, microtubules, mitochondria continue | Often different |

If it is a tear, the two parts are one process: don't start a second cell or a branch for one of them. If it is a
boundary, the parts are two processes: follow yours as in
[Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md).

## When to tag Questionable

Tag the location you doubt **Questionable** (**Shift+Q**) and write a note
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)) when:

- several processes of the same size come out on the far side of the tear and you can't tell which is yours;
- the process you linked to on the far side doesn't match yours in size or contents, but nothing else fits;
- the tear runs along your process for several sections, so you can't see where it goes.

The note says which section is torn, what you compared, and the candidates (paste their positions, **Ctrl+C**). If
you can't pick up the process on any section past the tear, tag its last location **Untraceable** (**Shift+U**)
instead ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

Don't tag a link Questionable only because it jumps sideways beside a tear: that jump is the tear.

## Find the locations a tear pushed aside

This read-only script lists the locations on a torn section that sit aside from their linked neighbours above and
below, where those neighbours agree with each other. Near a tear they come in two groups that point in opposite
directions, one on each side. Use it to find where a tear moved your cells, or, after a rebuild and re-registration,
to see whether a moved piece now lines up. It reads the volume's public {term}`OData` service, needs no account, and
changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `section` to the torn section. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import csv
   import math
   import re

   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   section = 257    # the torn section
   shift_um = 0.5   # list a location this far or more aside from its neighbours
   agree_um = 0.25  # ... when its neighbours above and below are this close to each other
   show = 10        # lines to print; every location goes to the file

   present = sorted(int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text))
   i = present.index(section)
   if not 0 < i < len(present) - 1:
       raise SystemExit(f"section {section} needs a section on each side")
   below, above = present[i - 1], present[i + 1]
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   near = "$select=Z,VolumeX,VolumeY"
   locs = get_all("Locations", **{
       "$filter": f"Z eq {section} and Parent/ParentID eq null",
       "$select": "ID,ParentID,VolumeX,VolumeY,Radius,TypeCode",
       "$expand": f"LocationLinksA($select=B;$expand=LocationB({near})),"
                  f"LocationLinksB($select=A;$expand=LocationA({near}))"})

   rows = []
   for l in locs:
       linked = [k["LocationB"] for k in l["LocationLinksA"]] + [k["LocationA"] for k in l["LocationLinksB"]]
       lo = [n for n in linked if n["Z"] == below]
       hi = [n for n in linked if n["Z"] == above]
       if len(lo) != 1 or len(hi) != 1:
           continue
       (d,), (u,) = lo, hi
       agree = math.dist((d["VolumeX"], d["VolumeY"]), (u["VolumeX"], u["VolumeY"])) * um
       dx = l["VolumeX"] - (d["VolumeX"] + u["VolumeX"]) / 2
       dy = l["VolumeY"] - (d["VolumeY"] + u["VolumeY"]) / 2
       aside = math.hypot(dx, dy) * um
       if aside >= shift_um and agree <= agree_um:
           # a point has radius 0; an outline has the radius of a circle of the same area
           size = "point" if not l["Radius"] else f"{l['Radius'] * um:.2f} µm"
           rows.append({"cell": l["ParentID"], "location": l["ID"], "aside_um": round(aside, 2),
                        "towards_deg": round(math.degrees(math.atan2(dy, dx))),
                        "neighbours_um": round(agree, 2), "radius": size, "outcome": ""})

   rows.sort(key=lambda r: -r["aside_um"])
   print(f"section {section} (between {below} and {above}): {len(rows)} locations sit {shift_um} µm or more aside")
   for r in rows[:show]:
       print(f"  cell {r['cell']}: location {r['location']}, {r['aside_um']} µm towards {r['towards_deg']}°,"
             f" neighbours {r['neighbours_um']} µm apart, radius {r['radius']}")
   with open(f"aside-on-{section}.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print(f"work list: aside-on-{section}.csv")
   ```

**towards** is the direction of the shift in the volume (0° is +X, 90° is +Y). It uses the volume positions the
server stores; after a rebuild they are current only once the operators have re-registered the section and refreshed
the positions ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md),
"Expect two later steps").

### Example: RC1 section 257

RC1 section 257 has a tear 2 to 3 µm wide that crosses the whole section; the middle picture in
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md),
"See a damaged section", shows it. Checked 2026-12-07:

```text
section 257 (between 256 and 258): 10 locations sit 0.5 µm or more aside
  cell 591: location 218662, 1.07 µm towards -11°, neighbours 0.18 µm apart, radius 0.19 µm
  cell 37286: location 1445037, 0.96 µm towards 169°, neighbours 0.18 µm apart, radius 0.47 µm
  cell 10872: location 230912, 0.93 µm towards 165°, neighbours 0.18 µm apart, radius 0.48 µm
  ...
```

The first two sit near each other, one on each side of the tear: on 256 and 258 each has two locations within 0.2 µm of
each other, but on 257 one is about 1 µm towards -11° and the other about 1 µm towards 169°. The tear pushed the two sides
apart, and the tracers followed the tissue. Run on sections 255 and 250, which are not torn, the same script lists
3 locations each, in no common direction. Press **F12** and enter `218662` to see the first one.

% check: odata Locations(218662)?$select=ID,ParentID
```json
{"ID": 218662, "ParentID": 591}
```

```{note}
Older cells drawn with circles may show Hopscotch: circles that step back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). Near a tear such a run can look like a
sideways jump. Redraw it with outlines rather than reading the jump as the tear.
```

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A white band crosses many processes on one section only | A tear | Trace as above. |
| A block of tissue sits far from where its neighbours are, with a straight edge along tile borders | A torn piece placed wrongly in the mosaic | Report it with a position ([Report a bad section or registration](report-a-bad-section.md)); trace across the section meanwhile. |
| After a rebuild, outlines on a torn piece sit off the tissue | Your Viking was open during the install, or a shape was over the old overlap of two pieces | [Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md). |
| After a rebuild, the whole piece and its outlines are shifted against the sections above and below | The section is not re-registered yet | Expected until the operators re-register it; reopen the volume afterwards. |
| **Enter** places nothing after you step over the torn section | You went to a location by a jump, or placed nothing yet | Place the location on the last good section first, then step on. |
| The script prints `0 locations` on a torn section | The tear is narrow, or nobody traced near it | Lower `shift_um`; look in Viking. |
| `ValueError: <n> is not in list` | `section` is not a section of the volume | Check the number in the **Sections** tab. |
| `section <n> needs a section on each side` | `section` is the first or last section of the volume | Use a section with one on each side. |
| `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
