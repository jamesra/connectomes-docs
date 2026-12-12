---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (CreateVikingXML, ParseStos, _parse_stos_for_group: one StosGroup element per -StosGroup with Name and zip, one stos element per StosMap pair the group has, with controlSection, mappedSection, path, pixelspacing = the group's Downsample, type; 5fe970a, release 1.7.40: StosGroup StosMap=\"<map>\")"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/inputtransformhandler.py (SetTransform: InputTransformChecksum = the input transform's Checksum)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (BuildSliceToVolumeTransforms and SliceToVolumeFromRegistrationTreeNode: each slice-to-volume transform records the pair transform it was composed from with SetTransform; ScaleStosGroup records its input the same way)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (CreateVikingXML -StosGroup Grid32 -StosMap FinalStosMap -OutputFile Grid32; SliceToVolume -Downsample 16 -InputGroup Grid -OutputGroup SliceToVolume; ScaleVolumeTransforms to 1; LinearizeVolume; CreateVikingXML -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume)"
  - "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML, Grid32.VikingXML, TEM/VolumeData.xml and each TEM/<group>/VolumeData.xml, read with the script 2026-12-07"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.39), CPU, MQTT off, on a copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 693-697: TEMImport, TEMBuild, TEMAlign; the script on the volume's SliceToVolume.VikingXML and Grid32.VikingXML"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.40, CPU, MQTT off, a two-section MRC test volume after TEMAlign: StosGroup elements carry StosMap=SliceToVolume (SliceToVolume.VikingXML) and StosMap=FinalStosMap (Grid32.VikingXML); the script prints 'StosMap recorded in the file' for both; RC1's live SliceToVolume.VikingXML (dated 2026-12-07 23:57 GMT) has no StosMap attribute"
---

# Find which StosMap and StosGroup a published VikingXML was made from

Read a {term}`VikingXML` and its volume's `VolumeData.xml` files, without changing anything, to learn which
{term}`StosMap` and which {term}`StosGroup`s it was written from, and whether it still matches them.

A VikingXML is what Viking opens: for each StosGroup it lists one `.stos` per pair of sections, and those transforms
place every section's tissue in the volume. Each `StosGroup` element names the StosMap that chose its pairs
(`StosMap="FinalStosMap"`); some published files, RC1's among them, lack that attribute, and the script below then
finds the map from the pairs. No file records the group of section pairs a slice-to-volume group was composed from.
You need both to re-publish the file with the same
arguments ([Re-publish one StosGroup after hand edits](re-publish-one-stosgroup-after-hand-edits.md)), to know which
registration annotators traced on, and to tell whether a later edit to the map or the group has reached them. A
published file that lists other pairs than the map, or other `.stos` files than the group, shows annotators a
registration that is no longer the one on the {term}`build host`.

How `CreateVikingXML` uses the map and the group is on
[How StosMaps pick the pairs each VikingXML lists](../explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md).

## Before you start

- Python 3. The script uses only its standard library; it needs no Nornir and no account.
- The VikingXML:
  - **A published volume:** the address you open in Viking, for RC1
    `https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML`. The script then reads the
    volume's files from the address in the VikingXML's `path`.
  - **A volume on a build host:** `$VOL/SliceToVolume.VikingXML` (or `Grid32.VikingXML`, or a trial file), read from a
    shell in the {term}`build appliance` ([Build a volume](build-a-volume.md)). The script reads the volume's files from the
    VikingXML's folder. Read it when no pipeline runs on the volume.

## 1. Read the VikingXML and the volume

Set `viking_xml` to the address or path, and run:

% check: run
```python
import collections
import urllib.request
import xml.etree.ElementTree as ET

viking_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"


def read(address):
    """The root element of an XML file, from a web address or a path; and the file's Last-Modified date."""
    if address.startswith(('http://', 'https://')):
        with urllib.request.urlopen(address) as response:
            return ET.fromstring(response.read()), response.headers.get('Last-Modified') or 'unknown'
    return ET.parse(address).getroot(), None


def numbers(text):
    return [int(n) for n in text.split(',') if n.strip()] if text else []


def pair_text(pairs, limit=5):
    """(control, mapped) pairs as 'mapped -> control', at most limit of them."""
    pairs = sorted(pairs, key=lambda p: (p[1], p[0]))
    shown = ', '.join(f"{m} -> {c}" for c, m in pairs[:limit])
    return shown + (f" and {len(pairs) - limit} more" if len(pairs) > limit else '') if pairs else 'none'


def map_match(pairs, maps):
    """The StosMap whose pairs are these pairs, or the closest one, with the pairs each side lacks."""
    exact = [name for name, mp in maps.items() if mp == pairs]
    if exact:
        return f"StosMap {' and '.join(repr(e) for e in exact)}, every pair"
    name = min(maps, key=lambda k: len(maps[k] ^ pairs))
    return (f"no StosMap exactly; closest is '{name}': published but not in the map: {pair_text(pairs - maps[name])}; "
            f"in the map but not published: {pair_text(maps[name] - pairs)}")


def is_star(pairs):
    return len({c for c, _ in pairs}) == 1


vx, published = read(viking_xml)
# A published file names its volume's address; a file on a build host sits in its volume folder.
volume = (vx.get('path') if published and vx.get('path') else viking_xml.rsplit('/', 1)[0]).rstrip('/')
print(f"{viking_xml}\n  volume {volume}, file dated {published or 'not on the web'}")

blocks = {}
for out_group in vx.iter('StosGroup'):
    name = out_group.get('Name')
    block_dir = (out_group.get('zip') or 'TEM/').split('/')[0]
    if block_dir not in blocks:
        block, _ = read(f"{volume}/{block_dir}/VolumeData.xml")
        maps = {m.get('Name'): {(int(x.get('Control')), n) for x in m.iter('Mapping') for n in numbers(x.get('Mapped'))}
                for m in block.iter('StosMap')}
        groups = {}
        for link in block.iter('StosGroup_Link'):
            groups[link.get('Name')] = read(f"{volume}/{block_dir}/{link.get('Path')}/VolumeData.xml")[0]
        for inline in block.iter('StosGroup'):
            groups[inline.get('Name')] = inline
        by_checksum = collections.defaultdict(list)
        for group_name, group in groups.items():
            for t in group.iter('Transform'):
                if t.get('Checksum'):
                    by_checksum[t.get('Checksum')].append((group_name, t))
        blocks[block_dir] = maps, groups, by_checksum
    maps, groups, by_checksum = blocks[block_dir]

    stos = list(out_group.iter('stos'))
    stos_files = {(int(s.get('controlSection')), int(s.get('mappedSection'))): s.get('path') for s in stos}
    pairs = set(stos_files)
    spacing = sorted({s.get('pixelspacing') for s in stos})
    print(f"\nStosGroup {name}: {len(pairs)} pairs, pixel spacing {', '.join(spacing)}")
    recorded = out_group.get('StosMap')  # the -StosMap the file was written with; missing in some published files
    if recorded:
        print(f"  StosMap recorded in the file: {recorded}")
    print(f"  pairs: {map_match(pairs, {recorded: maps.get(recorded, set())} if recorded else maps)}")

    group = groups.get(name)
    if group is None:
        print(f"  NOT IN BLOCK {block_dir}: the group was removed or renamed after publishing")
        continue
    in_group = {(int(t.get('ControlSectionNumber')), int(t.get('MappedSectionNumber'))): t for t in group.iter('Transform')}
    gone = {p for p in pairs if p not in in_group}
    renamed = {p for p in pairs if p in in_group and in_group[p].get('Path') != stos_files[p]}
    print(f"  block group {name}: downsample {group.get('Downsample')}, {len(in_group)} transforms; "
          f"published pairs it no longer has: {pair_text(gone)}; with another file name: {pair_text(renamed)}")

    # Walk back through the groups each transform was made from (InputTransformChecksum), to the group of pairs.
    current, current_name, seen = [in_group[p] for p in pairs if p in in_group], name, {name}
    while current:
        found = collections.defaultdict(dict)  # source group -> {pair: transform}
        for t in current:
            for source_name, source in by_checksum.get(t.get('InputTransformChecksum') or None, []):
                if source_name not in seen:
                    found[source_name][(int(source.get('ControlSectionNumber')),
                                        int(source.get('MappedSectionNumber')))] = source
        if not found:
            print(f"  {current_name} records no input group: it is where the walk ends")
            break
        source_name = max(found, key=lambda k: len(found[k]))
        others = ', '.join(f"{k} ({len(v)})" for k, v in found.items() if k != source_name) or 'none'
        print(f"  {current_name} <- {source_name}: {len(found[source_name])} of {len(current)} transforms "
              f"made from it; same transform also in: {others}")
        if not is_star(set(found[source_name])):
            print(f"  {source_name} pairs used: {map_match(set(found[source_name]), maps)}")
            break
        current, current_name = list(found[source_name].values()), source_name
        seen.add(source_name)
```

For a volume on a build host, save the block as `vikingxml_source.py` with
`viking_xml = "/data/volume/SliceToVolume.VikingXML"` (your volume's path) and run `python3 vikingxml_source.py` in
the appliance. On RC1 the script reads about 3 MB and takes about 15 s.

## 2. Read the output

RC1's `SliceToVolume.VikingXML` on 2026-12-07:

```text
https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML
  volume https://storage2.connectomes.pitt.edu/RC1_Crush, file dated Thu, 03 Dec 2026 03:05:42 GMT

StosGroup SliceToVolume1: 344 pairs, pixel spacing 1
  pairs: StosMap 'SliceToVolume', every pair
  block group SliceToVolume1: downsample 1, 344 transforms; published pairs it no longer has: none; with another file name: none
  SliceToVolume1 <- SliceToVolume16: 344 of 344 transforms made from it; same transform also in: GridM16 (1), Grid16 (1)
  SliceToVolume16 <- GridM16: 344 of 344 transforms made from it; same transform also in: Grid16 (109)
  GridM16 pairs used: StosMap 'StosMap', every pair

StosGroup SliceToVolumeLinear1: 344 pairs, pixel spacing 1
  pairs: StosMap 'SliceToVolume', every pair
  block group SliceToVolumeLinear1: downsample 1, 344 transforms; published pairs it no longer has: none; with another file name: none
  SliceToVolumeLinear1 <- SliceToVolume1: 344 of 344 transforms made from it; same transform also in: none
  SliceToVolume1 <- SliceToVolume16: 344 of 344 transforms made from it; same transform also in: GridM16 (1), Grid16 (1)
  SliceToVolume16 <- GridM16: 344 of 344 transforms made from it; same transform also in: Grid16 (109)
  GridM16 pairs used: StosMap 'StosMap', every pair
```

| Line | What it says |
|---|---|
| `volume`, `file dated` | Where the script read the volume's files, and when the web server last saw the VikingXML change. |
| `StosGroup` | One group the VikingXML lists, the number of pairs it publishes, and their pixel spacing: the group's {term}`downsample`. |
| `StosMap recorded in the file` | The `-StosMap` the file was written with, from the `StosGroup` element. Missing when the file does not record it, as in RC1's files above. |
| `pairs:` | With a recorded map: whether that map still holds exactly the published pairs, or the pairs that differ (step 3). Without one: the StosMap whose pairs are exactly the published pairs, which is the `-StosMap` the file was written with; when none matches, the closest map and the pairs that differ. |
| `block group` | The same group in the volume now: its downsample, its number of transforms, published pairs it no longer has, and published pairs whose `.stos` file name changed (step 3). |
| `<-` | The group each transform was made from, read from each transform's recorded input (`InputTransformChecksum`), back to a group of section pairs. `same transform also in` names groups that hold byte-identical copies of some of those transforms; the group with the most is the source. |
| `pairs used:` | The StosMap whose pairs are the pairs the slice-to-volume transforms were composed along: the chain the volume was registered with. |
| Two maps on one line (`'FinalStosMap' and 'PotentialRegistrationChain'`) | Both maps hold the same pairs, as on a volume with no damaged section registered with `-NumAdjacentSections 1`. Either writes the same file; {term}`TEMAlign` uses {term}`FinalStosMap`. |

So RC1's `SliceToVolume.VikingXML` was written with `-StosMap SliceToVolume`; {term}`SliceToVolume1` was scaled from
`SliceToVolume16`, which was composed from `GridM16` along the pairs of the StosMap named `StosMap`. RC1 has no
`FinalStosMap`: its `SliceToVolume` step reads `StosMap`, a choice made for that volume when its mosaics were
repaired, not a `TEMAlign` default. On a volume built with `TEMAlign` the walk reads
`SliceToVolume1 <- SliceToVolume16 <- Grid16`, and the pairs used are `FinalStosMap`'s.

The command that writes the same file again takes the groups in the order listed and the map recorded in the file,
or else the one on the `pairs:` lines:

```bash
nornir-build CreateVikingXML "$VOL" -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume
```

## 3. Act on what you found

RC1's `Grid32.VikingXML` on the same day:

```text
https://storage2.connectomes.pitt.edu/RC1_Crush/Grid32.VikingXML
  volume https://storage2.connectomes.pitt.edu/RC1_Crush, file dated Tue, 10 Nov 2026 04:12:55 GMT

StosGroup Grid32: 340 pairs, pixel spacing 32
  pairs: no StosMap exactly; closest is 'StosMap': published but not in the map: 124 -> 122; in the map but not published: 5 -> 4, 6 -> 4, 123 -> 122, 124 -> 123, 226 -> 225
  block group Grid32: downsample 32, 346 transforms; published pairs it no longer has: none; with another file name: 2 -> 1, 3 -> 2, 4 -> 3, 7 -> 4, 8 -> 7 and 335 more
  Grid32 records no input group: it is where the walk ends
```

That day, RC1's `Grid32.VikingXML` did not match the volume: it lacked five pairs the map `StosMap` holds, listed
one the map no longer holds, and named `.stos` files the `Grid32` group no longer has (the published names end in
`Raw8`, the group's in `Quantized`). RC1's `Grid32` is a legacy export from an earlier import; its current pair
registrations are the masked `GridM16` group, and Viking places RC1's sections only through
`SliceToVolume.VikingXML`, which matched.

| You see | It means | Do this |
|---|---|---|
| `pairs: no StosMap exactly` | The map was edited after the file was written, or the group lacked some pairs when it was written (`CreateVikingXML` leaves out a pair the group does not have). The pairs after `in the map but not published` are not in register in this file: those sections open at their mosaic position, or placed through another pair. | Re-publish with the closest map ([Re-publish one StosGroup after hand edits](re-publish-one-stosgroup-after-hand-edits.md)). For a slice-to-volume group, run `SliceToVolume` again first: an edit to the chain reaches it only then. |
| `with another file name` | The group was rebuilt with other file names (for example another filter) after the file was written. Viking still loads the `.stos` files in the published zip, which are the older registration. | Re-publish the file, then check the zip ([Re-publish one StosGroup after hand edits](re-publish-one-stosgroup-after-hand-edits.md)). |
| `published pairs it no longer has` | Those `.stos` files were removed from the group. | Re-run the step that makes the group, or restore them ([Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md)), then re-publish. |
| `NOT IN BLOCK` | The group was removed or renamed. Annotators still see the registration in the published zip. | Find the group's new name with `nornir-build ListStosGroups "$VOL"`, and re-publish with it. |
| `pairs used:` names another map than the one you meant | The slice-to-volume transforms were composed along another chain. | Re-run `SliceToVolume` with the intended map ([Build a trial slice-to-volume and compare it in Viking](build-a-trial-slice-to-volume-and-compare-it-in-viking.md)). |
| `records no input group` straight after `block group` | The group's transforms record no input, for example a group copied in from another build. | Nothing to follow; the `pairs:` line still names the map. |

Re-publishing an annotated volume's default group changes where annotators' sections sit. Read
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `urllib.error.HTTPError: HTTP Error 404: Not Found` on the first read | The address is not a VikingXML. | Use the address you open in Viking. |
| `urllib.error.HTTPError: HTTP Error 404: Not Found` on a later read | The VikingXML's `path` is not the volume's folder on the server, or a group folder was removed. | Set `volume` by hand to the folder that holds `TEM/VolumeData.xml`. |
| `FileNotFoundError: ... VolumeData.xml` | The VikingXML is not in its volume's folder. | Run the script on the VikingXML in the volume folder. |
| `StosMap recorded in the file: <name>`, then `pairs: no StosMap exactly; closest is '<name>': ... in the map but not published: none` with every pair listed as published but not in the map | The block has no map of that name now: it was removed or renamed after the file was written. | `nornir-build ListBlockStosMaps "$VOL"`, and re-publish with the map you mean. |
| No `StosGroup` lines | The file lists no groups: `Mosaic.VikingXML` from {term}`TEMBuild`, which registers nothing. | Use `Grid32.VikingXML` or `SliceToVolume.VikingXML`. |
