---
page-kind: tutorial
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and conventions appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, Unmarked process terminals)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (IsUnverifiedTerminal: one link or none and no end mark or end tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Shift+X Terminal, Shift+U Untraceable, Shift+Q Questionable)"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs (a section is shown with its transform marked UseForVolume)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SectionExistsInVolume: + and - step over missing section numbers)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py (ParseGridTransform: tile grid points in mosaic space)"
  - "connectomes-docs:source/how-to/mark-the-ends-of-a-cell.md, choose-off-edge-or-untraceable.md, recognise-damaged-and-missing-sections-while-tracing.md, hand-a-half-traced-cell-to-another-annotator.md, find-off-edge-marks-placed-away-from-the-volumes-edge.md, find-cells-whose-end-marks-contradict-children-beyond-them.md, estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md, draw-outlines-pen-and-segmentation.md (steps and rules; linked, not repeated)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (section numbers; Grid.mosaic per section)"
  - "RC1 mosaics:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/TEM/Grid.mosaic (sections 1, 89, 97 and 100; 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(260) Label, Tags, Children; Locations of 260 with links; Locations(72830); script run 2026-12-07)"
---

# Settle one cell's unmarked ends: cell 260 in RC1

In this lesson you take one traced cell, find every branch end that has no end mark, gather the evidence for each from
the tissue, and decide: trace on, mark **Terminal**, mark **Off Edge**, or flag it for someone else.

The cell is 260 in RC1, labelled CBa (a bipolar cell of class a): a soma at the top of the volume and an axon that
branches near section 86. On 2026-12-07 it had four ends with no mark, each of a different kind. You do the deciding
and the marking in Viking; nothing in this lesson writes to the volume for you.

Why it matters: an {term}`end mark` tells every analysis whether the cell stops there. An unmarked end reads as "not
finished": the cell's length, branching and synapse counts may be short, and reviewers can't tell a real end from
a forgotten one ([Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md)). A wrong mark is worse: a cell
marked **Off Edge** inside the tissue is counted as cut by the volume.

## Before you start

You need:

- Viking, signed in with an account that may annotate RC1 ([Connect to a volume](../how-to/connect-to-a-volume.md)).
  The anonymous login can look but not mark.
- Python 3, for one read-only check.
- To have done [Your first Viking session](first-viking-session.md), or to know how to step between sections and go
  to a location number (**F12**).

Settling ends changes a cell someone else traced. Check that nobody is working on 260, and claim it
([Pick a cell to trace and hand it on](../how-to/pick-a-cell-and-hand-it-on.md)). If someone has settled its ends
already, step 2 prints `open ends: 0`; use one of your own cells instead and follow the same steps.

## 1. See the open ends in Viking

1. Press **F12**, type `6835` and press **Enter**. Viking goes to a location of cell 260's soma on section 1.
2. Right double-click the soma and point at **Unmarked process terminals**. The submenu lists the cell's ends that
   have no **Terminal** or **Off Edge** mark, by section.
3. Click each entry in turn and look: the location's number is drawn in **orange** while the end is open.

The same list, and how it differs from the **IsUnverifiedTerminal** column of the **Locations** tab, is in
{ref}`Find the unfinished branches of a cell <find-unfinished-branches>`.

## 2. Gather the evidence for each end

The menu tells you where the ends are. To decide, you also need to know which way each end points, whether the next
section exists, and how close the edge of the imaged tissue is. A short script reads that from RC1's public
{term}`OData` service and the section {term}`mosaic`s. It changes nothing.

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` in an empty folder and paste the script:

   % check: run
   ```python
   import xml.etree.ElementTree as ET
   from pathlib import Path

   import requests
   from shapely.geometry import MultiPoint, Point, Polygon
   from shapely.ops import unary_union

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 260

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def tag_names(xml):
       try:
           return {a.get("Name") for a in ET.fromstring(xml).iter("Attrib")} if xml else set()
       except ET.ParseError:  # a few old records hold a bare ";" instead of XML
           return set()

   # The volume's sections and the mosaic Viking shows each one with
   root = ET.fromstring(requests.get(volume_xml, timeout=120).content)
   mosaic_url = {}
   for s in root.iter("Section"):
       for t in s.iter("Transform"):
           if int(s.get("Number")) not in mosaic_url or t.get("UseForVolume") == "true":
               mosaic_url[int(s.get("Number"))] = f"{root.get('path')}/{s.get('Path')}/{t.get('Path')}"
   present = sorted(mosaic_url)
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel

   def edge_um(z, x, y, r):
       """Distance from a location's rim to the edge of its section's imaged area (the union of its tiles), in µm."""
       file = Path("mosaics") / f"{z}.mosaic"
       if not file.exists():
           file.parent.mkdir(exist_ok=True)
           file.write_bytes(requests.get(mosaic_url[z], timeout=300).content)
       tiles = []
       for line in file.read_text().splitlines():
           if line.startswith("GridTransform_double_2_2"):
               vp = [float(v) for v in line.split(" fp ")[0].split()[3:]]
               tiles.append(MultiPoint(list(zip(vp[0::2], vp[1::2]))).convex_hull)
       area = unary_union(tiles)
       outline = unary_union([Polygon(p.exterior) for p in getattr(area, "geoms", [area])])
       return (outline.boundary.distance(Point(x, y)) - r) * um

   # The cell's open ends: one link or none, no Terminal or Off Edge, no Untraceable or Varicosity Cap tag
   locations = get_all("Locations", **{
       "$filter": f"ParentID eq {cell}",
       "$select": "ID,Z,X,Y,VolumeX,VolumeY,Radius,Terminal,OffEdge,Tags",
       "$expand": "LocationLinksA($select=B;$expand=LocationB($select=Z)),LocationLinksB($select=A;$expand=LocationA($select=Z))"})
   children = get_all("Locations", **{"$filter": f"Parent/ParentID eq {cell}", "$select": "ParentID,Z,VolumeX,VolumeY"})
   ends = [l for l in locations
           if len(l["LocationLinksA"]) + len(l["LocationLinksB"]) < 2
           and not (l["Terminal"] or l["OffEdge"])
           and not tag_names(l["Tags"]) & {"Untraceable", "Varicosity Cap"}]
   print(f"cell {cell}: {len(locations)} locations on sections {min(l['Z'] for l in locations):g} to"
         f" {max(l['Z'] for l in locations):g}; open ends: {len(ends)}")

   for e in sorted(ends, key=lambda l: l["Z"]):
       z = int(e["Z"])
       linked = [k["LocationB"]["Z"] for k in e["LocationLinksA"]] + [k["LocationA"]["Z"] for k in e["LocationLinksB"]]
       step = +1 if linked and all(n < z for n in linked) else -1 if linked else 0  # the way the end points
       i = present.index(z)
       beyond = present[i + step] if step and 0 <= i + step < len(present) else None
       if step == 0:
           towards = "no links: look both ways"
       elif beyond is None:
           towards = f"{'up' if step > 0 else 'down'}, out of the volume: section {z} is its {'last' if step > 0 else 'first'}"
       else:
           skipped = abs(beyond - z) - 1
           towards = f"{'up' if step > 0 else 'down'}; next section {beyond}" + (f" ({skipped} missing between)" if skipped else "")
       kids = {c["ParentID"] for c in children if step and 0 < (c["Z"] - z) * step <= 10
               and ((c["VolumeX"] - e["VolumeX"]) ** 2 + (c["VolumeY"] - e["VolumeY"]) ** 2) ** 0.5 * um <= 5}
       print(f"  location {e['ID']}, section {z}, radius {e['Radius'] * um:.2f} µm: {towards};"
             f" {edge_um(z, e['X'], e['Y'], e['Radius']):.1f} µm from the edge of the imaged area;"
             f" child structures past it: {len(kids)}")
   ```

3. On 2026-12-07 it printed:

   ```text
   cell 260: 98 locations on sections 1 to 100; open ends: 4
     location 6835, section 1, radius 3.60 µm: down, out of the volume: section 1 is its first; 15.9 µm from the edge of the imaged area; child structures past it: 0
     location 130970, section 89, radius 0.27 µm: up; next section 90; 9.8 µm from the edge of the imaged area; child structures past it: 0
     location 149500, section 97, radius 0.15 µm: up; next section 98; 7.5 µm from the edge of the imaged area; child structures past it: 0
     location 204867, section 100, radius 0.04 µm: up; next section 103 (2 missing between); 8.6 µm from the edge of the imaged area; child structures past it: 0
   ```

The open-end rule is the one Viking's **IsUnverifiedTerminal** column uses, so the tagged ends that the menu in step 1
still lists are left out here. What each part of a line tells you:

| Part | What it tells you |
| --- | --- |
| `down`, `up` | The end points away from the location it is linked to: `up` means towards higher section numbers. |
| `out of the volume` | The end is on the volume's first or last section and points out of it. |
| `next section 103 (2 missing between)` | The volume has no sections 101 and 102; **+** steps straight from 100 to 103. |
| `µm from the edge of the imaged area` | How far the location's rim is from the edge of the section's tiles, in its own mosaic. Close to the edge, the process may leave the volume sideways; far inside, it can't. |
| `child structures past it` | Synapse or gap junction halves of the cell within 10 sections past the end and 5 µm to the side: the process probably goes on to them ([Find cells whose end marks contradict children beyond them](../how-to/find-cells-whose-end-marks-contradict-children-beyond-them.md)). |

The type of the cell and how RC1 records each case are examples; your volume's conventions decide
([Read a volume's structure types before you start](../how-to/read-a-volumes-structure-types-before-you-start.md)).

## 3. The end on the first section: location 6835

The soma is still large (radius 3.6 µm) on section 1, the first section of the volume, and the end points out of it.
The soma, and the dendrites above it, go on outside the volume.

Decide by your volume's convention for its first and last sections
([Choose Off Edge or Untraceable](../how-to/choose-off-edge-or-untraceable.md)). Where it marks them, right
double-click the soma's location and click **Off Edge**; a frown slides down and fades. Where it doesn't, leave the
end open and say so in the cell's notes, for example "soma cut by section 1".

RC1 as an example: a few cells carry **Off Edge** on section 1, as location 72830 of cell 5294 does, and most cut cells
carry none ([Estimate how much of a cell lies outside the volume](../how-to/estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)).

% check: odata Locations(72830)?$select=ID,ParentID
```json
{"ID": 72830, "ParentID": 5294}
```

## 4. The two ends near the side: locations 130970 and 149500

Both are thin axon branches, within 10 µm of the edge of their section's tiles, pointing up. Near the edge a process
can leave the volume sideways, so **Off Edge** is possible; it is right only if you see it leave.

1. Press **F12**, type `130970`, **Enter**. Zoom out (**PgDn**) until you see the black area beyond the tiles, then
   back in.
2. Press **+** to step to section 90, and on to the next two or three sections. Follow the branch towards the edge.
3. Decide:

   | What you see | What to do |
   | --- | --- |
   | The branch runs into the black area beyond the tiles, and doesn't come back on the sections after | Go back (**F12**, `130970`), right double-click the location, **Off Edge**. |
   | The branch tapers and stops in the tissue, and nothing of it is on the next sections | **Terminal**: mouse on the location, **Shift+X**. Confetti confirms it. |
   | The branch goes on in good tissue | Trace on. Draw an outline round it on the next section with a pen loop that crosses the end's arrow circle, and click **Linked location** ([Draw outlines](../how-to/draw-outlines-pen-and-segmentation.md)). Continue to its real end and mark that. |
   | A fold, a tear or missing tiles hide it, and no section further on lets you pick it up | **Untraceable**: mouse on the location, **Shift+U**, and a note naming the location and the damage. |
   | You can't tell which profile on the next section it is | Leave the end open, tag the location **Questionable** (**Shift+Q**) and say in the cell's notes what you saw ([Unknown, Questionable or a note](../how-to/use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Do the same for `149500` on section 97.

The edge of the tiles is not always the edge of the tissue: the outermost tiles can hold folded or empty resin. Judge by
the tissue, not by the number. The checks before an **Off Edge** mark are in
[Choose Off Edge or Untraceable](../how-to/choose-off-edge-or-untraceable.md), "Decide".

## 5. The end before the missing sections: location 204867

The thinnest branch (radius 0.04 µm) stops on section 100, and the volume
has no sections 101 and 102. A missing section is not a reason to stop
([Recognise damaged and missing sections while tracing](../how-to/recognise-damaged-and-missing-sections-while-tracing.md)).

1. Press **F12**, type `204867`, **Enter**. Press **+**: Viking goes to section 103. The arrow circle of the end
   shows there, because Viking shows the nearest section that exists as the adjacent one.
2. Look for the branch near the arrow circle. Two sections were lost, so it can have moved a little or branched.
3. Decide:
   - **You find it:** draw an outline round it with a pen loop that crosses the arrow circle, **Linked location**.
     Trace on and settle its new end the same way. Say in the cell's notes that you crossed sections 101 and 102.
   - **You can't tell it from its neighbours:** **Untraceable** (**Shift+U**), with a note: "lost across the missing
     sections 101 and 102".

## 6. Check the list

1. Run the script from step 2 again. Every end you marked or tagged drops out; an end you traced on is replaced by the
   new end of that branch, if you left it open.
2. Right double-click the cell, **Unmarked process terminals**: the ends you marked **Terminal** or **Off Edge** are
   gone. Ends tagged **Untraceable** stay in this menu ({ref}`why <find-unfinished-branches>`).
3. Read the cell's notes once more: each end you left open or flagged has a line that says why.
4. Release the cell, or tag it for review
   ([Check your own cell before you tag it Done](../how-to/check-your-own-cell-before-you-tag-it-done.md)).

```{note}
In older cells drawn with circles you may meet Hopscotch: circles stepping back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). Its last circle can show as an open end although
the process goes on sideways on the same section. Trace it on with an outline round the whole profile.
```

## What you did

- Found every end of one cell without a mark, in Viking and with a read-only script.
- For each end, read the evidence that decides it: the way it points, the volume's first and last sections, the
  edge of the imaged tissue, missing sections, and the cell's children past it.
- Chose one of trace on, **Terminal**, **Off Edge**, or a flag (**Untraceable**, **Questionable**, a note), from the
  tissue.

Next:

- [Find Off Edge marks placed away from the volume's edge](../how-to/find-off-edge-marks-placed-away-from-the-volumes-edge.md):
  the opposite check, for marks already set.
- [Find cells whose end marks contradict children beyond them](../how-to/find-cells-whose-end-marks-contradict-children-beyond-them.md):
  marks that synapse halves past them call into question.
- [Hand a half-traced cell to another annotator](../how-to/hand-a-half-traced-cell-to-another-annotator.md): the
  ends you leave open on purpose, and the note that goes with them.
