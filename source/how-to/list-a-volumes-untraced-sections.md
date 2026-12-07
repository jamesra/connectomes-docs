---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's data appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (StepNSections, SectionExistsInVolume: Viking steps over section numbers the volume does not have)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/VolumeControls/SectionList.cs (the Sections tab lists the sections the volume has)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListDamagedSections, MarkSectionsDamaged: the damaged list is kept in the volume's build, NonStosSectionNumbers)"
  - "connectomes-docs:source/how-to/recognise-damaged-and-missing-sections-while-tracing.md (what folds, tears and missing image look like; linked, not repeated)"
  - "connectomes-docs:source/how-to/find-gaps-inside-a-structures-run-of-sections.md (gaps per structure; linked)"
  - "connectomes-docs:source/how-to/handle-damaged-and-missing-sections.md (operators mark damaged sections; linked)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list; Tileset GridDimX and GridDimY: section 72's image is smaller than 71's and 73's; no damaged-section list in the published file)"
  - "RC1 tiles:https://storage2.connectomes.pitt.edu/RC1_Crush/ (downsample-128 overviews of sections 4 to 7, 71 to 73, 107 to 109, 123 to 125, 221 to 227, 252 to 254)"
  - "RC1 volume owner via Docs RC, 2026-12-07 (5, 6 and 226 are damaged sections; 124 has good images and registration and few traces; the damaged list is not in the published VikingXML)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations grouped by Z with count; Locations filtered on one Z and grouped by ParentID; script run 2026-12-07)"
---

# List a volume's untraced sections

A read-only script that lists the sections of a volume with no locations, almost none, or far fewer than the
sections beside them, and how a reviewer tells a section nobody can trace from one nobody has traced yet.

Every cell is traced on each section it passes through
([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). A section with no or few
{term}`location`s is one of two things, and they need opposite answers:

- **Unusable** (a {term}`damaged section`, or a section imaged only in part): skipping it is right. Cells are
  carried across it, and every cell skips it.
- **Untraced**: the images are good, but nobody traced on it yet. Every cell that passes through misses a piece
  there: a branch, a synapse or a gap junction on that section is never seen, and lengths and 3D views are wrong
  across it.

The annotations alone can't tell the two apart, because both look like a section everyone stepped over. The images
can. This page gives the list; you decide each section by looking at it once.

The operators keep a list of damaged sections in the volume's build
([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)). Viking does not show that list,
and the volume file Viking opens does not contain it, so you can't read it from the volume. Ask the volume's
operator for it, or judge from the images as in step 2.

[Find gaps inside a structure's run of sections](find-gaps-inside-a-structures-run-of-sections.md) lists the gaps
of each structure. This page looks at whole sections.

## 1. List the sections

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking,
and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import csv
   import re
   import statistics
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   k = 3         # sections on each side to compare with
   low = 0.6     # list a section with fewer than this share of its neighbours' locations
   almost = 0.1  # below this share it counts as "almost none"

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=600).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   count = {int(g["Z"]): g["N"] for g in get_all("Locations", **{"$apply": "groupby((Z),aggregate($count as N))"})}
   n = [count.get(z, 0) for z in present]

   # 1. Each section's locations against the k sections below and the k above (the lower of the two medians)
   rows = []
   for i, z in enumerate(present):
       sides = [statistics.median(s) for s in (n[max(0, i - k):i], n[i + 1:i + 1 + k]) if s]
       ref = min(sides)
       if ref == 0 or n[i] >= low * ref:
           continue
       group = "none" if n[i] == 0 else "almost none" if n[i] < almost * ref else "fewer"
       rows.append({"section": z, "group": group, "locations": n[i], "neighbours": round(ref),
                    "share": round(n[i] / ref, 2)})
   listed = {r["section"] for r in rows}

   # 2. Where tracing thins out for good: a lasting drop or rise between two sections that are not listed above
   steps = []
   for i in range(k, len(present) - k):
       a, b = present[i - 1], present[i]
       if a in listed or b in listed or min(n[i - 1], n[i]) == 0:
           continue
       before, after = statistics.median(n[i - k:i]), statistics.median(n[i:i + k])
       if max(before, after) > 2 * min(before, after) and max(n[i - 1], n[i]) > 2 * min(n[i - 1], n[i]):
           steps.append(f"{a} ({n[i - 1]}) to {b} ({n[i]})")

   # 3. For each listed section: the structures on the nearest good section below and above, and how many skip it
   def on(z):
       return {g["ParentID"] for g in get_all("Locations", **{"$apply": f"filter(Z eq {z})/groupby((ParentID))"})}

   good = [z for z in present if z not in listed]
   for r in rows:
       z = r["section"]
       below = [g for g in good if g < z][-1:]
       above = [g for g in good if g > z][:1]
       if not below or not above:
           r["passing"], r["skipping"], r["note"] = "", "", "end of the volume"
           continue
       passing = on(below[0]) & on(above[0])
       r["passing"], r["skipping"] = len(passing), len(passing - on(z))
       r["note"] = f"between {below[0]} and {above[0]}"

   print(f"sections in the volume: {len(present)}, from {present[0]} to {present[-1]}")
   print("tracing thins out or starts between:", "; ".join(steps) or "nowhere")
   for r in rows:
       skip = (f"{r['skipping']} of {r['passing']} structures on both neighbours skip it" if r["passing"] != ""
               else r["note"])
       print(f"  section {r['section']}: {r['group']}, {r['locations']} location{'' if r['locations'] == 1 else 's'} "
             f"(neighbours about {r['neighbours']}); {skip}")
   with open("untraced-sections.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=["section", "group", "locations", "neighbours", "share", "passing",
                                           "skipping", "note", "outcome"])
       w.writeheader()
       w.writerows({**r, "outcome": ""} for r in rows)
   print("work list: untraced-sections.csv")
   ```

It takes about 15 seconds on RC1.

Example on RC1, checked 2026-12-07:

```text
sections in the volume: 346, from 0 to 371
tracing thins out or starts between: 305 (2296) to 306 (549)
  section 0: almost none, 11 locations (neighbours about 1140); end of the volume
  section 5: none, 0 locations (neighbours about 1032); 1094 of 1094 structures on both neighbours skip it
  section 6: none, 0 locations (neighbours about 1130); 1094 of 1094 structures on both neighbours skip it
  section 72: fewer, 1161 locations (neighbours about 2069); 719 of 1357 structures on both neighbours skip it
  section 108: fewer, 776 locations (neighbours about 2033); 501 of 1196 structures on both neighbours skip it
  section 124: almost none, 1 location (neighbours about 2378); 1393 of 1394 structures on both neighbours skip it
  section 222: fewer, 4396 locations (neighbours about 8765); 1016 of 2370 structures on both neighbours skip it
  section 226: none, 0 locations (neighbours about 8765); 2738 of 2738 structures on both neighbours skip it
  section 253: fewer, 5917 locations (neighbours about 10672); 1053 of 2913 structures on both neighbours skip it
work list: untraced-sections.csv
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `sections in the volume` | The sections the volume has. Section numbers it does not have are never listed: Viking steps over them. |
| `tracing thins out or starts between` | A lasting change in the number of locations, not one section: the edge of the part of the volume people have traced. Sections beyond it are sparse because few cells were traced that far, not because of the images. |
| `none`, `almost none`, `fewer` | No locations; under a tenth of the neighbours'; under `low` (six tenths) of the neighbours'. The neighbours' number is the lower of the medians of the `k` sections below and the `k` above. |
| `1393 of 1394 structures on both neighbours skip it` | Structures with locations on the nearest good section below and the nearest above. Nearly all skipping it: the whole section was stepped over. About half: part of the section was. |
| `end of the volume` | The first or last section, with no good section on one side. |

`untraced-sections.csv` has every listed section with an empty `outcome` column for your notes.

## 2. Tell an unusable section from an untraced one

For each listed section:

1. In Viking, open the **Sections** tab in the panel on the left and go to the section, or step to it with **+** and
   **-**.
2. Zoom out until you see the whole section, then step to the sections either side and back.
3. Find the row that matches:

| What you see | What the section is | What to do |
| --- | --- | --- |
| Folds, tears or black areas over most of the section | Unusable | Nothing. Cells are carried across it ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section"). Write `damaged` in `outcome`. |
| A fold, a tear or a hole over part of the section, or an image that covers less of the tissue than its neighbours | Partly unusable | Structures under the damage skip it rightly; the rest should be traced there. |
| Good tissue, and the cells line up with the sections either side | Untraced | Trace it: [Find gaps inside a structure's run of sections](find-gaps-inside-a-structures-run-of-sections.md) lists each structure that skips it. Tell the people who trace in the volume. |
| Good tissue, but the whole section is shifted or turned against its neighbours | A registration fault | [Report a bad section or registration](report-a-bad-section.md); don't trace on it until it is fixed. |
| Grey or black everywhere for some seconds | Tiles still loading | Wait, then look again. |

The signs of each kind of damage, with RC1 examples, are in
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).
When you judge a section unusable, tell the volume's operator
([Report a bad section or registration](report-a-bad-section.md)), so they can mark it damaged if it is not on their
list ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)).

### The RC1 example

- **5, 6 and 226: unusable.** Sections 5 and 6 are torn diagonally across the whole section; 226 is crossed by
  heavy folds. No locations there is expected.
- **124: untraced.** Its images and registration are good; it just has few traces. Every cell that passes through
  it misses a piece there.
- **72, 108, 222 and 253: partly unusable.** The image of 72 covers a smaller area than its neighbours'; 108 and
  253 have a fold across part of the section; 222 has a large hole. The structures that skip them should be checked
  one by one with the gaps page.
- **Above 305**: fewer cells were traced that far. The drop lasts for every section after it, so it comes from
  less tracing, not from one bad section.

<!-- media wanted: downsample-128 overviews of RC1 sections 225, 226 and 227 side by side (heavy folds on 226), next
to 123, 124 and 125 (124 looks like its neighbours), so a reviewer sees an unusable and an untraced section in the
same list. -->

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| Many sections listed one after another | The edge of the traced part of the volume, or a damaged run | Look at the first and last; if the images are good, it is tracing that stops there. |
| `tracing thins out or starts between: nowhere` | The counts change gradually | Nothing; the listed sections are the ones to look at. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata` | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public | Open the volume in Viking and copy the address under **Selected URL:**. |
