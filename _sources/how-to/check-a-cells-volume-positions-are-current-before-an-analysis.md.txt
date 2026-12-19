---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/VolumePositionUpdateJob.cs (writes VolumeShape through the default transform; saves only locations whose volume shape moved more than half a pixel, or whose type was repaired; a cancelled section is not saved)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username kept when only the volume shape changes)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_update trigger sets LastModified on every update, refreshes included)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs and UI/UpdateVolumePositionsForm.cs (Update Volume Positions, Review rights, the Sections box)"
  - "connectomes-docs:media/scripts/volume_frame_check.py (the exact check, run here on the cell's sections)"
  - "connectomes-docs:source/how-to/resume-your-own-cell-after-weeks-away.md (finding a volume's refresh windows; linked)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (SliceToVolume1 files published unzipped next to the zip; Last-Modified 2026-12-03 on every .stos checked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations by LastModified per day 2026-11-15 to 2026-12-07: refresh on 2026-11-17 and 2026-11-18 only; cell 114564 and its child structures, 17 sections, all 13 to 193 px from the current SliceToVolume1 mapping; script run 2026-12-07)"
---

# Check a cell's volume positions are current before an analysis

A read-only check, per cell, that the volume positions an analysis will read were written through the volume's
current {term}`registration`, and what to ask a reviewer when they were not.

Why it matters: Viking stores each location in its section's {term}`mosaic space` and keeps a copy in
{term}`volume space` ({ref}`mosaic-space-and-volume-space`). Viking draws from the mosaic copy, so the cell always
looks right in Viking. OData, the exports, skeletons and every analysis script read the volume copy. When a section
is re-registered, its copies stay where the old registration put them until someone refreshes them
([Update volume positions](update-volume-positions.md)). A cell with stale sections jogs sideways where they meet:
its lengths, branch angles, synapse depths and distances to other cells come out wrong, and nothing in the exported
numbers shows it.

For the whole volume, use [Check that an annotated volume's positions are all in one frame](check-that-an-annotated-volumes-positions-are-in-one-frame.md).
This page does the same for one cell and its child structures, which is quicker and is what you need before
measuring that cell.

## What the dates can and can't tell you

Each location's `LastModified` is the last time it was saved, by a person or by a position refresh. A refresh
rewrites it but keeps **Last Editor**
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), "When a position refresh hides
your last edit").

- A location saved after its section's registration file (`.stos`) last changed was written through that
  registration: current.
- A refresh saves only the locations it had to move (more than half a pixel). If a refresh ran on the section after
  the `.stos` changed, the locations it left alone were already current.
- Otherwise the dates can't decide. A `.stos` file's date also changes when the file is copied or published again
  without a new registration. The exact check in step 3 decides by mapping every location again.

## 1. Find the volume's last position refresh

Find the refresh windows as in
{ref}`Find a volume's refresh windows <find-refresh-windows>`: days with tens of thousands of changes or more. On
RC1 they are 2026-11-17 (about 07:07 to 09:28 UTC) and 2026-11-18 (about 01:06 to 01:08 UTC).

## 2. Compare each section's dates

The script lists, for each section the cell or one of its child structures (synapses, gap junctions) has a location
on, the newest save, the date of the section's `.stos` file in the volume's default group, and whether the dates show
the positions are current. It reads the public {term}`OData` service and the VikingXML that Viking opens. It needs no
account and changes nothing.

1. Make a folder, open a terminal in it, and install the packages:

   % check: run
   ```console
   python -m pip install requests numpy
   ```

2. Download {download}`volume_frame_check.py <../../media/scripts/volume_frame_check.py>` into the folder (step 3
   uses it).

3. Start `python` in the folder and paste the script. Set `cell` to the cell's number and `refreshes` to the
   windows from step 1. For another volume, change `RC1` in `odata` and set `vikingxml` to the address Viking opens.

   % check: run
   ```python
   import requests
   import xml.etree.ElementTree as ET
   from email.utils import parsedate_to_datetime

   odata = "https://websvc.codepharm.net/RC1/OData"
   vikingxml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   cell = 114564
   refreshes = [("2026-11-17T07:00:00Z", "2026-11-17T09:30:00Z"),
                ("2026-11-18T01:00:00Z", "2026-11-18T01:10:00Z")]

   def get_all(path):
       url, rows = f"{odata}/{path}", []
       while url:
           page = requests.get(url, timeout=300).json()
           rows += page["value"]
           url = page.get("@odata.nextLink")
       return rows

   # The cell's locations and those of its child structures
   locs = get_all(f"Locations?$filter=ParentID eq {cell} or Parent/ParentID eq {cell}"
                  "&$select=ID,Z,LastModified")
   by_section = {}
   for l in locs:
       by_section.setdefault(int(l["Z"]), []).append(l)

   # Each section's .stos in the default group (DefaultStosGroup, else the first group)
   root = ET.fromstring(requests.get(vikingxml, timeout=120).content)
   base = (root.get("path") or vikingxml.rsplit("/", 1)[0]).rstrip("/")
   groups = list(root.iter("StosGroup"))
   default = next((g for g in groups if g.get("Name") == root.get("DefaultStosGroup")), groups[0])
   folder = base + "/" + default.get("zip", "")[:-4]  # the group's files, published next to its zip
   stos = {int(s.get("mappedSection")): s.get("path") for s in default.iter("stos")}

   def stos_date(z):
       r = requests.head(f"{folder}/{stos[z]}", timeout=60)
       if not r.ok or "Last-Modified" not in r.headers:
           return None
       return parsedate_to_datetime(r.headers["Last-Modified"]).strftime("%Y-%m-%dT%H:%M:%SZ")

   def refreshed_after(z, when):
       """True when a refresh that started after `when` saved locations on section z."""
       for start, end in refreshes:
           if start >= when:
               n = requests.get(f"{odata}/Locations?$filter=Z eq {z} and LastModified ge {start}"
                                f" and LastModified lt {end}&$count=true&$top=0",
                                timeout=300).json()["@odata.count"]
               if n:
                   return True
       return False

   def as_ranges(numbers):
       """1,2,3,5 -> '1-3, 5', the form Viking's Sections box takes."""
       out, run = [], []
       for n in sorted(numbers):
           if run and n != run[-1] + 1:
               out.append(f"{run[0]}-{run[-1]}" if len(run) > 1 else f"{run[0]}")
               run = []
           run.append(n)
       if run:
           out.append(f"{run[0]}-{run[-1]}" if len(run) > 1 else f"{run[0]}")
       return ", ".join(out)

   print(f"cell {cell}: {len(locs)} locations on {len(by_section)} sections; "
         f"default group {default.get('Name')}\n")
   print("section  locations  newest save  .stos date   state")
   to_check = []
   for z, rows in sorted(by_section.items()):
       oldest = min(l["LastModified"] for l in rows)
       newest = max(l["LastModified"] for l in rows)
       if z not in stos:
           date, state = "none", "reference section, no .stos"
       else:
           date = stos_date(z)
           if date is None:
               state = "CHECK: .stos date unknown"
           elif oldest >= date:
               state = "saved after the .stos"
           elif refreshed_after(z, date):
               state = "refreshed after the .stos"
           else:
               state = "CHECK: saved before the .stos"
           date = (date or "?")[:10]
       if state.startswith("CHECK"):
           to_check.append(z)
       print(f"{z:>7}  {len(rows):>9}  {newest[:10]}   {date:<10}   {state}")

   print(f"\nsections to check: {as_ranges(to_check) or 'none'}")
   ```

It prints one row per section, for example (RC1, 2026-12-07):

```text
cell 114564: 25 locations on 17 sections; default group SliceToVolume1

section  locations  newest save  .stos date   state
    245          1  2026-11-17   2026-12-03   CHECK: saved before the .stos
    250          2  2021-03-09   2026-12-03   CHECK: saved before the .stos
...
sections to check: 245-252, 254-259, 261-263
```

| State | Means |
| --- | --- |
| `saved after the .stos` | Every location of the cell on the section was saved after its registration file: current. |
| `refreshed after the .stos` | A position refresh wrote this section after the file changed: current. |
| `reference section, no .stos` | The section every other one is registered to; it has no transform to go stale. |
| `CHECK: saved before the .stos` | Some locations are older than the registration file, and no refresh ran since. Stale, or the file was only republished. Step 3 decides. |
| `CHECK: .stos date unknown` | The server gave no date for the file (the volume publishes only the zip, for example). Step 3 decides. |

If it prints `sections to check: none`, the cell's positions are current, and you can skip to step 5.

## 3. Map the listed sections again

Paste this after the script above. It runs `volume_frame_check.py` on the sections step 2 listed, which maps every
location there from its mosaic position through the current registration and compares it with the stored copy,
then keeps the rows for this cell. It takes a few seconds per section.

% check: run
```python
import csv, os
import volume_frame_check

if os.path.exists("frames.csv"):
    os.remove("frames.csv")
if to_check:
    volume_frame_check.main(["--odata", odata + "/", "--vikingxml", vikingxml,
                             "--sections", ",".join(map(str, to_check)), "--out", "frames.csv"])
ids = {l["ID"] for l in locs}
stale = []
if os.path.exists("frames.csv"):
    with open("frames.csv", newline="", encoding="utf-8") as f:
        stale = [r for r in csv.DictReader(f) if int(r["ID"]) in ids]

print(f"\ncell {cell}: {len(stale)} of {len(locs)} locations not in {default.get('Name')}")
for r in stale:
    px = r.get("px_to_" + default.get("Name")) or "?"
    print(f"  location {r['ID']} on section {r['Z']}: {px} px from its current position")
print(f"sections to refresh: {as_ranges({int(r['Z']) for r in stale}) or 'none'}")
```

`volume_frame_check.py` first prints its own table for every location on those sections, other cells' included
([how to read it](check-that-an-annotated-volumes-positions-are-in-one-frame.md)). The last lines are this cell's:

```text
cell 114564: 25 of 25 locations not in SliceToVolume1
  location 1183243 on section 245: 192.8 px from its current position
  location 1183238 on section 250: 20.8 px from its current position
...
sections to refresh: 245-252, 254-259, 261-263
```

A location within 2 pixels of its current position is not listed. A pixel is the volume's pixel size
(`Scale()` in OData: 2.176 nm on RC1).

## 4. Ask a reviewer to refresh the sections

Refreshing volume positions needs Review rights ([Update volume positions](update-volume-positions.md)). Don't
measure the cell until it is done. Send the volume's reviewer or operator:

- the volume and the cell number;
- `sections to refresh` from step 3, ready for the **Sections** box;
- the largest distance step 3 printed, and the date of the `.stos` files from step 2.

Example: "RC1, cell 114564: positions on sections 245-252, 254-259, 261-263 are up to 193 px from the current
registration (`.stos` files dated 2026-12-03, last refresh 2026-11-17). Could you run Update Volume Positions on
them?"

If many sections are listed, the whole volume is probably behind its registration: say so, and let them decide
whether to refresh all sections. The refresh rewrites **Modified (UTC)** on every location it moves, keeps
**Last Editor**, and doesn't change anything you see in Viking.

When they report it done, run steps 2 and 3 again. Every section should read `refreshed after the .stos` or
`saved after the .stos`, and step 3 should list no locations.

## 5. Record it with your analysis

Write down the date you ran the check and the volume's last refresh, with the other facts that make an analysis
repeatable ([Make an analysis reproducible](make-an-analysis-reproducible.md)). A later re-registration makes
positions stale again; run the check again before you rerun the analysis.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `cell ...: 0 locations on 0 sections` | Wrong cell number, or the structure is a child (a synapse), not a cell. | Check the number with **F11** ([Find a cell](find-a-cell.md)). |
| The script stops with `KeyError: 'value'` or `'@odata.count'` | The OData service answered with an error (a wrong volume name or date format). | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error; write times as `2026-11-17T07:00:00Z`. |
| `ParseError` or `IndexError` from the VikingXML lines | `vikingxml` is not a VikingXML address, or the file lists no `StosGroup`. | Copy the address Viking opens for the volume. |
| Every section reads `CHECK: .stos date unknown` | The volume publishes its `.stos` files only inside the zip. | Run step 3 anyway; it reads the zip. |
| Step 2 lists sections, step 3 lists no locations of the cell | The `.stos` files were republished without a new registration. | Nothing to fix. |
| Step 3 prints `no group has a transform for this section` | The section is in no group of the VikingXML (damaged or missing). | None: Viking cannot place it either ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)). |
| Positions still off after the reviewer's refresh | The refresh skipped those sections, was cancelled, or ran from a Viking opened before the new registration was published. | Send them the new step 3 output; reopening the volume before the refresh loads the current registration. |
