---
page-kind: how-to
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_update trigger sets LastModified on every update, position refreshes included)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear LastEditedAnnotationID, Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (Go To Location form: X, Y, Z)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/update-volume-positions.md (volume positions are a copy; Viking draws from mosaic positions; Review rights)"
  - "connectomes-docs:source/how-to/report-a-bad-section.md (the report; linked, not repeated)"
  - "connectomes-docs:source/how-to/find-where-a-trace-left-its-cell.md (sections with many jumps on one cell; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); LocationLinks filtered by LocationA/Z and LocationB/Z with LocationA and LocationB expanded; Locations LastModified on sections 248 to 251; script run 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
  - "Nornir session, 2026-12-07: RC1 249 to 250 registers in line with its neighbours; volume positions refreshed on sections up to 249 only"
---

# What to do when many traces jump between two sections

What to check, and what to report, when many cells' traces jump sideways at the same two sections, all the same
way. You move no annotations; the fix is made on the volume.

One cell that jumps is usually a tracing mistake ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md)).
Many cells that jump at the same two sections, by the same distance in the same direction, point at the volume, not
at the tracers. There are two causes:

- **Out-of-date volume positions.** Each {term}`location` is stored in its section's {term}`mosaic space`. The
  volume position that queries, exports and scripts read (`VolumeX`, `VolumeY`) is a copy, refreshed after the
  registration changes ([Update volume positions](update-volume-positions.md)). If the refresh covered one section
  and not the next, every link between them seems to jump. Viking draws from the mosaic positions, so in Viking the
  traces look right.
- **A registration error.** One section is shifted, turned or bent against its neighbour in the volume. Viking shows
  the tissue jump too.

Both change the data that analyses read: skeleton lengths, distances along the cable, and positions in the layers
are measured from volume positions, and a misregistration can lead a tracer into the wrong cell. In both, the
annotations are where they should be on their own sections. Moving them would put them off the tissue once the
volume is fixed.

## Measure the jump

The script compares every {term}`location link` between the section you name and the section below it with the
links between the sections on either side, and over the section in squares. It also prints, for each section, the
day most of its locations were last saved. It reads the volume's public {term}`OData` service and the volume's
section list. It needs no account and no Viking, and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `section` to the upper of the two sections. For another volume, change
   `RC1` in `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import math
   import re
   import statistics
   import requests
   from collections import Counter

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   section = 250     # the section the traces jump onto; it is compared with the section below it
   part_um = 50      # also compare the two sections in squares this many µm across
   min_links = 20    # leave out squares with fewer links than this
   show = 5          # print this many squares, the largest steps first

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per volume pixel
   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   END = "($select=ID,Z,VolumeX,VolumeY)"

   def links(low, high):
       """Every location link between two sections: the step from the low end to the high end in µm, and both ends."""
       rows = get_all("LocationLinks", **{
           "$filter": f"(LocationA/Z eq {low} and LocationB/Z eq {high}) or (LocationA/Z eq {high} and LocationB/Z eq {low})",
           "$select": "A,B", "$expand": f"LocationA{END},LocationB{END}"})
       out = []
       for r in rows:
           lo, hi = sorted((r["LocationA"], r["LocationB"]), key=lambda l: l["Z"])
           out.append(((hi["VolumeX"] - lo["VolumeX"]) * um, (hi["VolumeY"] - lo["VolumeY"]) * um, lo, hi))
       return out

   def summary(rows):
       """The median step, and the share of links that step within 1 µm of it."""
       dx = statistics.median(r[0] for r in rows)
       dy = statistics.median(r[1] for r in rows)
       same = sum(1 for r in rows if math.dist(r[:2], (dx, dy)) < 1)
       return math.hypot(dx, dy), (f"{len(rows):5d} links, median step {math.hypot(dx, dy):3.1f} µm "
                                   f"(x {dx:+.1f}, y {dy:+.1f}), {same / len(rows):4.0%} within 1 µm of it")

   def last_saved(z):
       """The day on which most of a section's locations were last saved, and the share saved that day."""
       days = Counter(l["LastModified"][:10] for l in get_all("Locations", **{"$filter": f"Z eq {z}", "$select": "LastModified"}))
       day, n = days.most_common(1)[0]
       return f"{day} ({n / sum(days.values()):.0%})"

   i = present.index(section)
   pairs = list(zip(present[max(i - 2, 0):i + 2], present[max(i - 1, 1):i + 3]))
   print("Links between neighbouring sections:")
   for low, high in pairs:
       rows = links(low, high)
       print(f"  {low} to {high}: " + (summary(rows)[1] if rows else "no links")
             + ("  <- the section you named" if high == section else ""))
       if high == section and rows:
           parts = {}
           for r in rows:
               parts.setdefault((r[2]["VolumeX"] * um // part_um, r[2]["VolumeY"] * um // part_um), []).append(r)
           squares = sorted(((summary(p), k, p) for k, p in parts.items() if len(p) >= min_links), key=lambda s: -s[0][0])
           for (size, text), (px, py), part in squares[:show]:
               lo, hi = min(part, key=lambda r: abs(math.hypot(r[0], r[1]) - size))[2:]
               print(f"      square around X {(px + 0.5) * part_um / um:.0f}, Y {(py + 0.5) * part_um / um:.0f}: {text};"
                     f" e.g. locations {lo['ID']} to {hi['ID']}")
   print("Day most locations were last saved:")
   for z in present[max(i - 2, 0):i + 2]:
       print(f"  section {z}: {last_saved(z)}")
   ```

It takes a few seconds on RC1, where each section has about 10,000 links.

Example on RC1 with `section = 250`, checked 2026-12-07:

```text
Links between neighbouring sections:
  248 to 249:  9906 links, median step 0.0 µm (x -0.0, y +0.0),  97% within 1 µm of it
  249 to 250:  9964 links, median step 0.3 µm (x -0.1, y -0.2),  68% within 1 µm of it  <- the section you named
      square around X 103401, Y 11489:    65 links, median step 6.8 µm (x -0.6, y +6.8),  40% within 1 µm of it; e.g. locations 1313286 to 1313287
      square around X 34467, Y 103401:    72 links, median step 6.0 µm (x -1.4, y -5.8),  15% within 1 µm of it; e.g. locations 477392 to 477393
      square around X 11489, Y 80423:   149 links, median step 5.1 µm (x +1.3, y -5.0),  19% within 1 µm of it; e.g. locations 517838 to 517839
      square around X 57445, Y 103401:   241 links, median step 4.6 µm (x -2.3, y -3.9),  37% within 1 µm of it; e.g. locations 1142090 to 1142088
      square around X 80423, Y 11489:   214 links, median step 3.2 µm (x +0.5, y +3.1),  37% within 1 µm of it; e.g. locations 1289738 to 1289739
  250 to 251: 10003 links, median step 0.0 µm (x -0.0, y +0.0),  97% within 1 µm of it
  251 to 252: 10117 links, median step 0.0 µm (x +0.0, y -0.0),  96% within 1 µm of it
Day most locations were last saved:
  section 248: 2026-11-17 (100%)
  section 249: 2026-11-17 (100%)
  section 250: 2018-07-23 (51%)
  section 251: 2018-07-23 (80%)
```

### Read the output

- **One line per pair of neighbouring sections**: how many links join them, their median sideways step, and the
  share of links that step within 1 µm of that median. Between good neighbours nearly every link steps less than
  1 µm. A pair where that share drops, between pairs where it doesn't, is the place to look.
- **Squares**: the parts of the section with the largest median step, centred on the X and Y given, with one link
  of that size as an example. A step that grows toward one side or the edge of the section, all one way within a
  square, is the volume, not the tracing.
- **Day most locations were last saved**: every volume position refresh saves each location it changes, so a
  refreshed section shows one recent day for nearly all of its locations. If the sections on one side of the jump
  share that day and the sections on the other side don't, the refresh stopped there.

The example is the first cause. Sections 248 and 249 were last saved on one day, by a position refresh that ended
at 249; 250 and 251 were not. The links step by up to several µm toward the edges of the section between 249 and
250 only. The registration of that pair is in line with its neighbours.

## Look in Viking

1. Press **F12**, type the first location number of a square's example and press **Enter**. Or press **Ctrl+G** and
   type the square's X and Y and the lower section.
2. Step between the two sections with **+** and **-**, and watch the tissue, not the annotations.
3. Step across the pairs on either side as well, at the same place.
4. Note the **Corrections:** item in the status bar, and the transform ticked under **Volume → Transform**.

## Decide and report

| What you see | Cause | What to do |
| --- | --- | --- |
| In Viking the tissue and the traces line up across the two sections; the script shows a step, and the last-saved days change at the jump | Volume positions out of date on one side | Ask a reviewer or the volume's operator to run **Update Volume Positions** over the sections the last refresh missed ([Update volume positions](update-volume-positions.md); needs Review rights). Send the script's output. |
| In Viking the whole field, or one part of it, jumps or turns between the two sections, and not between the pairs on either side | Registration error | [Report a bad section or registration](report-a-bad-section.md), as a registration error, with the script's output and one square's position on both sections. |
| The jump is there only with **Corrections: On** | The section correction moves it | Report both views, as in [Report a bad section or registration](report-a-bad-section.md). |
| One of the two sections is torn or folded at the spot | Damage | Carry the cells across it ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)). |
| The script shows no step for the pair, and only one cell jumps there | The trace, not the volume | [Find where a trace left its cell](find-where-a-trace-left-its-cell.md). |

Add this to the report's message, below the lines [Report a bad section or registration](report-a-bad-section.md)
lists:

```text
Many traces jump between sections 249 and 250 (not between 248-249 or 250-251).
Script output: (paste it)
In Viking: the tissue lines up / the tissue jumps (say which)
```

The section numbers show the format; use your own.

## While you wait

- Don't move, relink or delete the locations on either side. Each is right on its own section. Deleting a location
  also removes its links, and Viking does not link its neighbours to each other.
- Trace on as usual where Viking shows the tissue in line. Across a registration error, don't link a cell until the
  operator answers ([Report a bad section or registration](report-a-bad-section.md)).
- Don't use volume positions across the jump in an analysis (lengths, depths, distances) until the fix.

After the fix, run the script again: the pair should look like its neighbours. Then check your cells as in
[Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md).

On the volume's side, operators find and fix misregistered pairs as in [Find bad section pairs](find-bad-section-pairs.md)
and [Correct a registration in Pyre](correct-a-registration-in-pyre.md), then refresh the volume positions once,
after the last fix.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `ValueError: ... is not in list` | `section` is a number the volume does not have (a missing section). | Use the section number shown in Viking; missing numbers are red in the number column. |
| `no links` for a pair | No one traced across those two sections, or one of them is missing or damaged and traces skip it. | Name the section on the other side of the gap. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name. | Open the `odata` URL with `/Scale()` in a browser and read the error. |
| The squares print steps of 1 to 2 µm on many sections | Processes that run along the section step far on every pair. | Compare with the pairs on either side; only a step that stands out from them counts. |
| The last-saved day is the same on both sides, and Viking shows no jump | The positions were refreshed but the registration changed again later, or another edit pass saved both sides. | Report it with the script's output; the operator checks the registration and the last refresh. |
