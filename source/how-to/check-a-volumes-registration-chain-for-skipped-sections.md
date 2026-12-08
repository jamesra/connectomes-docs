---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/blocknode.py (NonStosSectionNumbers: the sections never used as a control; MarkSectionsAsDamaged)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosmapnode.py (StosMap Mapping rows: Control, Mapped as a comma list; CenterSection)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping: controls are the sections not in NonStosSectionNumbers, damaged sections added as non-control leaves (leaf sections); ClearBannedControlMappings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListDamagedSections, ListStosMap, ListBlockStosMaps)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (PrintSectionsDamaged)"
  - "https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/VolumeData.xml, read 2026-12-07"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.39), CPU, MQTT off (NORNIR_MQTT_ENABLE=0), on copies under a scratch folder: nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 691, 693-697 (692 not captured); TEMImport, TEMBuild, TEMAlign (center 694); the script and ListDamagedSections/ListStosMap; then on a copy MarkSectionsDamaged -Sections 695 and a full TEMAlign; then RemoveFromStosMap 696->697, AddToStosMap 694->697 and 695->696 (exit 0) and the script again. RC1's file read with the script the same day"
---

# Check a volume's registration chain for skipped sections

Read a volume's `VolumeData.xml`, without changing anything, to list which sections are controls, which sections are
registered past a neighbour, and which section numbers are missing.

Every {term}`section` is placed in the volume through a chain of pairs that ends at the {term}`center section`
([Which section registers to which](../explanation/nornir-tem-pipeline.md#nornir-registration-chain)). Where the chain
steps over a missing or {term}`leaf section`, the pair on either side matches tissue that is two or more sections
apart: on RC1 (70 nm sections) a pair that steps over five sections matches tissue about 420 nm apart. Processes
change shape and position over that distance, and a branch or a contact inside the gap is never imaged. These are the
places to check first when you review the registration or trace across the volume.

This page only reads. To change the chain, see [Handle damaged and missing sections](handle-damaged-and-missing-sections.md)
and [Edit a StosMap](edit-a-stosmap.md); for a chain that splits in two, see
[Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md).

## Before you start

- Python 3. The script uses only its standard library; it needs no Nornir, no account and no {term}`build host`.
- The block's `VolumeData.xml`:
  - **A published volume:** the address Viking shows under **Selected URL:** when you open the volume, then
    `/TEM/VolumeData.xml`. For RC1:
    `https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/VolumeData.xml`.
  - **A volume on a build host:** `$VOL/TEM/VolumeData.xml`, read from a shell in the {term}`build appliance`
    ([Build a volume](build-a-volume.md)). Reading it while a pipeline runs is safe, but you may see the chain half
    written; read it again when the run ends.

## 1. List the chain

Set `volume_data` to the address or path, and run:

% check: run
```python
import urllib.request
import xml.etree.ElementTree as ET

volume_data = "https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/VolumeData.xml"
chain_name = None  # None: FinalStosMap, then StosMap, then the map that places the sections SliceToVolume places


def numbers(text):
    return [int(n) for n in text.split(',') if n.strip()] if text else []


def ranges(values):
    """1, 2, 3, 5 -> '1-3, 5'."""
    out, values = [], sorted(values)
    for i, n in enumerate(values):
        if i and n == values[i - 1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ', '.join(f"{a}-{b}" if b > a else str(a) for a, b in out) or 'none'


def pairs(stos_map):
    """Each (control, mapped) pair of a StosMap."""
    return [(int(m.get('Control')), n) for m in stos_map.iter('Mapping') for n in numbers(m.get('Mapped'))]


if volume_data.startswith(('http://', 'https://')):
    with urllib.request.urlopen(volume_data) as response:
        block = ET.fromstring(response.read())
else:
    block = ET.parse(volume_data).getroot()

sections = sorted(int(s.get('Number')) for s in block.iter('Section_Link'))
leaf = set(numbers(block.findtext('NonStosSectionNumbers')))
maps = {m.get('Name'): m for m in block.iter('StosMap')}

name = chain_name
if name is None:
    name = next((k for k in ('FinalStosMap', 'StosMap') if k in maps), None)
if name is None and 'SliceToVolume' in maps:
    placed = {n for _, n in pairs(maps['SliceToVolume'])}
    name = next((k for k in sorted(maps) if k not in ('SliceToVolume', 'PotentialRegistrationChain')
                 and {n for _, n in pairs(maps[k])} == placed), None)
if name not in maps:
    raise SystemExit(f"No chain found; set chain_name to one of these StosMaps: {', '.join(sorted(maps))}")

links = pairs(maps[name])
center = int(maps[name].get('CenterSection'))
controls = {c for c, _ in links}
mapped = [n for _, n in links]
present = set(sections)

print(f"StosMap {name}, center section {center}, sections {sections[0]} to {sections[-1]}")
print(f"Missing: {ranges(n for n in range(sections[0], sections[-1] + 1) if n not in present)}")
print(f"Leaf list: {ranges(leaf)}")
print(f"Controls: {ranges(controls)}")
print("Registered past a neighbour (section -> control: the sections between):")
for control, section in sorted(links, key=lambda p: p[1]):
    between = range(min(control, section) + 1, max(control, section))
    if between and section not in leaf:
        print(f"  {section} -> {control}: " + ', '.join(
            f"{n} {'missing' if n not in present else 'leaf' if n in leaf else 'NOT ON THE LEAF LIST'}"
            for n in between))
print(f"Leaf sections used as controls: {ranges(leaf & controls)}")
print(f"Sections with more than one control: {ranges(n for n in set(mapped) if mapped.count(n) > 1)}")
print(f"Not in the chain: {ranges(n for n in sections if n != center and n not in mapped)}")
```

For a volume on a build host, save the block as `check_chain.py` with `volume_data = "/data/volume/TEM/VolumeData.xml"`
(your volume's path) and run `python3 check_chain.py` in the appliance.

## 2. Read the output

RC1 on 2026-12-07, shortened (`...` marks left-out lines):

```text
StosMap StosMap, center section 1, sections 0 to 371
Missing: 26, 31, 36, 55, 84, 87, 93, 101-102, 113, 116, 119, 162, 183, 187, 206, 260, 264, 273, 276, 283, 290, 309-311, 316
Leaf list: 5-6, 8, 19, 21, 24, 29, 51-52, 54, 56, 60, 66, 72, 75, 81-82, 86, 88, 90-91, 94-96, ...
Controls: 1-4, 7, 9-18, 20, 22-23, 25, 27-28, 30, 32-35, 37-50, 53, 57-59, ...
Registered past a neighbour (section -> control: the sections between):
  7 -> 4: 5 leaf, 6 leaf
  9 -> 7: 8 leaf
  ...
  27 -> 25: 26 missing
  ...
  121 -> 115: 116 missing, 117 leaf, 118 leaf, 119 missing, 120 leaf
  ...
  223 -> 219: 220 leaf, 221 NOT ON THE LEAF LIST, 222 leaf
  ...
  312 -> 308: 309 missing, 310 missing, 311 missing
  ...
Leaf sections used as controls: none
Sections with more than one control: none
Not in the chain: 0
```

| Line | What it says |
|---|---|
| `StosMap` | The chain the script read, and the center section. A volume built with {term}`TEMAlign` has {term}`FinalStosMap`. RC1 has none: its `SliceToVolume` step reads the map named `StosMap` (a choice made for RC1, not a `TEMAlign` default), so the script takes that one next. With neither, it takes the map that places the same sections as the `SliceToVolume` map, never `PotentialRegistrationChain`. |
| `Missing` | Section numbers between the first and the last that the block does not have: never captured, or lost. Viking draws them red in the section number column and steps over them. |
| `Leaf list` | The block's `NonStosSectionNumbers`: the {term}`leaf sections <leaf section>`, which Nornir never uses as a control. Damage, holes or warp are the usual reasons; most damaged sections are not on it. Each is still placed onto a neighbour, so it opens registered in Viking, but no other section's place depends on it. |
| `Controls` | Sections that other sections are registered onto. Every section of the block should be here except the leaf sections, the missing ones and the ends of the chain. |
| `Registered past a neighbour` | Each pair that matches tissue more than one section apart, with what lies between. The longer the list after the colon, the farther apart the two tissues are. |
| `Leaf sections used as controls`, `Sections with more than one control` | Faults: should be `none` (step 3). |
| `Not in the chain` | Sections that no pair places: they open unregistered, at their mosaic position. On RC1, section 0 holds only light-microscopy (CMP) channels, by design; Viking shows its stains on section 1 ([Build CMP channels](build-cmp-channels-and-register-them-into-a-tem-volume.md)). |

Leaf sections themselves are not listed under "Registered past a neighbour": each is placed onto the nearest section
off the list on the center's side, which may be two sections away when two leaf sections lie next to each other
(RC1's 6 is placed onto 4).

Read the chain from the build host too, with Nornir, to check the script against it:

```bash
nornir-build ListDamagedSections "$VOL"
nornir-build ListStosMap "$VOL" -Name FinalStosMap
```

On a test volume of sections 691 to 697 (692 never captured, 695 a leaf section, center 694), the script printed:

```text
StosMap FinalStosMap, center section 694, sections 691 to 697
Missing: 692
Leaf list: 695
Controls: 693-694, 696
Registered past a neighbour (section -> control: the sections between):
  691 -> 693: 692 missing
  696 -> 694: 695 leaf
Leaf sections used as controls: none
Sections with more than one control: none
Not in the chain: none
```

and `ListDamagedSections` printed `695`. After a hand edit that registered 697 onto 694 and 696 onto 695, it printed
`697 -> 694: 695 leaf, 696 NOT ON THE LEAF LIST`, `Leaf sections used as controls: 695` and
`Sections with more than one control: 696`. `AddToStosMap` accepts a leaf section as a control (exit 0, with a
warning); the next
full `TEMAlign` removes such rows.

## 3. Act on what you found

| You see | It means | Do this |
|---|---|---|
| `NOT ON THE LEAF LIST` after a section | A section with good images was stepped over: `-NumAdjacentSections 2` chose the farther neighbour, or the map was edited by hand. On RC1, 223 -> 219 steps over 221 on purpose: the hole in 222 is large and 221 adds warp. | If the skipped section is good, check the pair ([Register across a damaged section with -NumAdjacentSections 2](register-across-a-damaged-section-with-numadjacentsections-2.md), [Edit a StosMap](edit-a-stosmap.md)). |
| A long run of sections after the colon (RC1's `121 -> 115`) | The two tissues are far apart; the pair is harder to match and the hardest to trace across. | Look at that pair first ([Find bad section pairs](find-bad-section-pairs.md)); a hand fix is on [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| A number on `Leaf sections used as controls` | A section on the leaf list still has sections registered onto it, from a hand edit. | Remove the mapping or the section from the list ([Edit a StosMap](edit-a-stosmap.md), [Handle damaged and missing sections](handle-damaged-and-missing-sections.md)). |
| A number on `Sections with more than one control` | Viking keeps only one of the pairs, whichever loads first. | Remove one pair ([Edit a StosMap](edit-a-stosmap.md)). |
| A TEM section on `Not in the chain` | It opens unregistered; annotations on it are in the wrong place. | [Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md). |
| A section on the leaf list or missing that the capture notes call good | It was left out by mistake. | [Handle damaged and missing sections](handle-damaged-and-missing-sections.md). |

Whether a section should be on the leaf list is the operator's call; this check shows only what the list says.

## What a skipped section means for tracing

- **Missing section:** there are no images. A cell is continued from the section before to the section after; a
  branch, synapse or gap junction inside the gap is never seen.
- **Leaf section:** it is in the volume and placed in register with its neighbour, so trace on it where the
  tissue can be read. Its placement does not move any other section.
- **The section after a skip:** it is placed by matching it to tissue two or more sections away, so its fit to the
  section before it is looser than between neighbours. Check a cell's profile on both sides before linking.

How a tracer sees and crosses these sections in Viking is on
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).
To list cells' open ends where the chain steps over sections, see
[Find open ends next to a missing or damaged section](find-open-ends-next-to-a-missing-or-damaged-section.md).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `No chain found; set chain_name to one of these StosMaps: ...` | The block has no `FinalStosMap` and no `StosMap`, and no map other than `PotentialRegistrationChain` places exactly the sections of the `SliceToVolume` map. | Set `chain_name` to the map the volume was registered with. Not `PotentialRegistrationChain`: it lists every candidate pair, so most sections show more than one control. |
| `urllib.error.HTTPError: HTTP Error 404: Not Found` | The address is not a block's `VolumeData.xml`. | Use the **Selected URL:** address and add `/TEM/VolumeData.xml`. |
| `urllib.error.HTTPError: HTTP Error 403: Forbidden` | The address is a folder (for example the **Selected URL:** address alone). | Add `/TEM/VolumeData.xml`. |
| `Missing` lists numbers that are on the capture's disk | They were not imported. | [Add newly captured sections to a volume](add-newly-captured-sections-to-a-volume.md). |
| `No stos map named <name> in block TEM (maps: ...)`, exit 1, from `ListStosMap` | The map name differs. | `nornir-build ListBlockStosMaps "$VOL"` lists the names. |
