---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at dev 76f34bc (_parse_stos_for_group: the zip holds one member per StosMap pair the group has, named by the .stos file's bare name; _pending_stos_members; _drop_missing_stos; _stos_group_zip_is_fresh: names, then size and mtime_ns, then CRC32; _write_stos_group_zip)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs at b665347a1 (FetchStosZip: every member extracted into the cache under its name in the zip; an unreadable zip leaves the group without a zip; LoadStos: the cached <name>.stos when the zip was read, else {path}/<name>, then the group folder next to the zip)"
  - "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML and Grid32.VikingXML, their zips, TEM/VolumeData.xml, each group's VolumeData.xml and .stos files, read with the script 2026-12-07"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.39), CPU, MQTT off, on a copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 693-695: TEMImport, TEMBuild, TEMAlign; the script on the volume (0 problems); on a copy with one .stos lengthened, one changed at the same size, and a Grid32 zip with one member dropped and one stray member in a subfolder; the same copy served by python3 -m http.server after the rsync filter of Publish a volume folder (no VolumeData.xml); CreateVikingXML for both files, then the script again (0 problems)"
---

# Check that a published StosGroup zip matches the group's .stos files

Compare every `.stos` file in a {term}`StosGroup`'s zip with the file of the same name in the group's folder, by
size and CRC32, and list members that are missing, extra or misnamed. The check only reads.

Viking reads a volume's registration from the group zips, not from the group folders
([What CreateVikingXML writes](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md)). Each `.stos`
in a zip places one {term}`section`'s tissue in the volume. A zip that holds an older copy of a pair than the group
folder shows annotators an older registration than the one on the {term}`build host`: profiles in that section sit where
the older registration put them, and a neurite traced across it can be continued into the wrong profile. The {term}`VikingXML` alone does not show this; the names in it can match while the bytes differ.

Use this page after a hand edit, a restore from a backup or a re-run, before telling annotators about it. Related
checks:

- Is the served zip the same file as the build host's? [Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md),
  step 4.
- Which StosMap and groups a VikingXML was written from:
  [Find which StosMap and StosGroup a published VikingXML was made from](find-which-stosmap-and-stosgroup-a-published-vikingxml-was-made-from.md).
- What one annotator's Viking will load:
  [Check that a restored registration reached the server](check-that-a-restored-registration-reached-the-server.md).

## Before you start

- Python 3. The script uses only its standard library; it needs no Nornir and no account.
- The VikingXML to check, one of:
  - **On the build host:** `$VOL/SliceToVolume.VikingXML` (or `Grid32.VikingXML`), in a shell in the build
    appliance ([Run the build appliance](run-the-build-appliance.md)). Run it when no pipeline runs on the volume:
    `CreateVikingXML` writes zips in place.
  - **On the web server:** the address you open in Viking, for RC1
    `https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML`. The script downloads each zip and
    every `.stos` in it; on RC1 that is about 30 MB and takes under a minute.

## 1. Run the check

Save the block as `check_stos_zips.py`, or paste it into Python as it is to check RC1:

% check: run
```python
import concurrent.futures
import io
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
import zlib

# The address annotators open, or the VikingXML in the volume folder on the build host.
viking_xml = sys.argv[1] if len(sys.argv) > 1 else "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"


def fetch(address):
    """The bytes of a file, from a web address or a path; None when it is not there."""
    try:
        if address.startswith(('http://', 'https://')):
            with urllib.request.urlopen(address) as response:
                return response.read()
        with open(address, 'rb') as handle:
            return handle.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    except FileNotFoundError:
        return None


def names(items, limit=5):
    items = sorted(items)
    shown = ', '.join(items[:limit])
    return shown + (f" and {len(items) - limit} more" if len(items) > limit else '') if items else 'none'


vx = ET.fromstring(fetch(viking_xml))
on_web = viking_xml.startswith(('http://', 'https://'))
volume = (vx.get('path') if on_web and vx.get('path') else viking_xml.replace('\\', '/').rsplit('/', 1)[0]).rstrip('/')
print(f"{viking_xml}\n  volume {volume}")

problems = 0
for out_group in vx.iter('StosGroup'):
    group, zip_rel = out_group.get('Name'), out_group.get('zip')
    listed = [s.get('path') for s in out_group.iter('stos')]
    print(f"\nStosGroup {group}: {len(listed)} .stos listed, zip {zip_rel}")
    if not zip_rel:
        problems += 1
        print("  NO ZIP: the VikingXML names no zip for this group")
        continue
    data = fetch(f"{volume}/{zip_rel}")
    if data is None:
        problems += 1
        print("  ZIP NOT FOUND")
        continue
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        broken = archive.testzip()
    except zipfile.BadZipFile as e:
        problems += 1
        print(f"  ZIP UNREADABLE: {e}")
        continue
    if broken:
        problems += 1
        print(f"  ZIP DAMAGED: {broken} does not match its own CRC")
    members = archive.infolist()

    # The group's folder and the transforms it holds, from the VolumeData.xml files when they can be read.
    block_dir = zip_rel.split('/')[0]
    folder, in_group = f"{volume}/{block_dir}/{group}", None
    block_xml = fetch(f"{volume}/{block_dir}/VolumeData.xml")
    if block_xml:
        block = ET.fromstring(block_xml)
        link = next((l for l in block.iter('StosGroup_Link') if l.get('Name') == group), None)
        inline = next((g for g in block.iter('StosGroup') if g.get('Name') == group), None)
        if link is not None:
            folder = f"{volume}/{block_dir}/{link.get('Path')}"
            group_xml = fetch(f"{folder}/VolumeData.xml")
            inline = ET.fromstring(group_xml) if group_xml else None
        elif inline is not None:
            folder = f"{volume}/{block_dir}/{inline.get('Path') or group}"
        if inline is not None:
            in_group = {t.get('Path') for t in inline.iter('Transform')}
    if in_group is None:
        print(f"  group folder {folder}: no VolumeData.xml to read; the group's transform list is not checked")
        in_group = set(m.filename for m in members)
    else:
        print(f"  group folder {folder}: {len(in_group)} transforms in the group")

    # 1. Names: Viking opens each listed .stos by its bare name in the zip's root folder.
    member_names = [m.filename for m in members]
    nested = [n for n in member_names if '/' in n or '\\' in n]
    duplicates = {n for n in member_names if member_names.count(n) > 1}
    missing = set(listed) - set(member_names)
    extra = set(member_names) - set(listed)
    not_in_group = set(member_names) - in_group
    bad = set()
    for label, found in (("listed in the VikingXML but not in the zip", missing),
                         ("in the zip but not listed in the VikingXML", extra),
                         ("in a subfolder of the zip", nested),
                         ("in the zip twice", duplicates),
                         ("in the zip but not a transform of the group", not_in_group)):
        if found:
            bad |= set(found)
            print(f"  {len(found)} {label}: {names(found)}")

    # 2. Bytes: each member against the file of the same name in the group folder.
    def compare(member):
        source = fetch(f"{folder}/{member.filename}")
        if source is None:
            return member.filename, 'not in the group folder'
        if len(source) != member.file_size:
            return member.filename, f"size {member.file_size} in the zip, {len(source)} in the folder"
        if zlib.crc32(source) != member.CRC:
            return member.filename, 'same size, other bytes'
        return member.filename, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(compare, members))
    differ = [(n, why) for n, why in results if why]
    bad |= {n for n, _ in differ}
    problems += len(bad)
    print(f"  {len(members) - len(differ)} of {len(members)} members match the group folder byte for byte")
    for n, why in sorted(differ)[:10]:
        print(f"    {n}: {why}")
    if len(differ) > 10:
        print(f"    and {len(differ) - 10} more")

print(f"\n{problems} problem(s)")
```

Run it for each VikingXML you publish. On the build host:

```bash
python3 -I check_stos_zips.py "$VOL/SliceToVolume.VikingXML"
python3 -I check_stos_zips.py "$VOL/Grid32.VikingXML"
```

On the web server, give the address instead:

```bash
python3 -I check_stos_zips.py https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML
```

A run on the build host checks what `CreateVikingXML` wrote; a run on the address checks what annotators download.
When the web server serves a copy of the volume folder, run both.

## 2. Read the output

RC1's `SliceToVolume.VikingXML` on 2026-12-07, where every zip matches its group:

```text
https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML
  volume https://storage2.connectomes.pitt.edu/RC1_Crush

StosGroup SliceToVolume1: 344 .stos listed, zip TEM/SliceToVolume1.zip
  group folder https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/SliceToVolume1: 344 transforms in the group
  344 of 344 members match the group folder byte for byte

StosGroup SliceToVolumeLinear1: 344 .stos listed, zip TEM/SliceToVolumeLinear1.zip
  group folder https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/SliceToVolumeLinear1: 344 transforms in the group
  344 of 344 members match the group folder byte for byte

0 problem(s)
```

The same day RC1's `Grid32.VikingXML`, which annotators do not trace in, did not match:

```text
StosGroup Grid32: 340 .stos listed, zip TEM/Grid32.zip
  group folder https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/Grid32: 346 transforms in the group
  340 in the zip but not a transform of the group: 10-9_ctrl-TEM_Raw8_map-TEM_Raw8.stos, 100-99_ctrl-TEM_Raw8_map-TEM_Raw8.stos, ... and 335 more
  0 of 340 members match the group folder byte for byte
    10-9_ctrl-TEM_Raw8_map-TEM_Raw8.stos: not in the group folder
    ...
340 problem(s)
```

RC1's `Grid32` is a legacy export: the group was rebuilt with other file names after the zip was written, so the
zip holds the older pairs. Viking places RC1's sections only through `SliceToVolume.VikingXML`.

A copy of the test volume with three faults made by hand printed, in part:

```text
StosGroup SliceToVolume1: 2 .stos listed, zip TEM/SliceToVolume1.zip
  group folder volB/TEM/SliceToVolume1: 2 transforms in the group
  1 of 2 members match the group folder byte for byte
    695-694_ctrl-TEM_Leveled_map-TEM_Leveled.stos: size 586 in the zip, 587 in the folder

StosGroup SliceToVolumeLinear1: 2 .stos listed, zip TEM/SliceToVolumeLinear1.zip
  group folder volB/TEM/SliceToVolumeLinear1: 2 transforms in the group
  1 of 2 members match the group folder byte for byte
    693-694_ctrl-TEM_Leveled_map-TEM_Leveled.stos: same size, other bytes

StosGroup Grid32: 2 .stos listed, zip TEM/Grid32.zip
  group folder volB/TEM/Grid32: 2 transforms in the group
  1 listed in the VikingXML but not in the zip: 693-694_ctrl-TEM_Leveled_map-TEM_Leveled.stos
  1 in the zip but not listed in the VikingXML: old/694-693_ctrl-TEM_Raw8_map-TEM_Raw8.stos
  1 in a subfolder of the zip: old/694-693_ctrl-TEM_Raw8_map-TEM_Raw8.stos
  1 in the zip but not a transform of the group: old/694-693_ctrl-TEM_Raw8_map-TEM_Raw8.stos
  1 of 2 members match the group folder byte for byte
    old/694-693_ctrl-TEM_Raw8_map-TEM_Raw8.stos: not in the group folder
```

`problem(s)` counts files with at least one problem, plus a zip that is missing or damaged.

## 3. Act on what you found

| The script prints | It means | What Viking does | Do this |
|---|---|---|---|
| `size <a> in the zip, <b> in the folder`, or `same size, other bytes` | The `.stos` was edited, restored or rebuilt after the zip was written, and `CreateVikingXML` has not run since. | Loads the zip's copy: the older registration. | Re-publish the group ([Re-publish one StosGroup after hand edits](re-publish-one-stosgroup-after-hand-edits.md)). |
| `listed in the VikingXML but not in the zip` | The zip and the VikingXML were written at different times, or the zip was replaced by an older one. | Loads that pair from its cache if an earlier zip put it there, which may be an older registration; otherwise downloads the `.stos` by itself from the server. | Re-publish the group. |
| `in the zip but not listed in the VikingXML` | The same, the other way round. | Unpacks it into its cache and never reads it. | Re-publish the group. |
| `in the zip but not a transform of the group`, with `not in the group folder` | The group was rebuilt with other file names, or a pair was removed, after the zip was written. | Loads the zip's copies: the older registration. | Re-publish the group with the map the file was made from ([Find which StosMap and StosGroup a published VikingXML was made from](find-which-stosmap-and-stosgroup-a-published-vikingxml-was-made-from.md)). |
| `in a subfolder of the zip`, `in the zip twice` | The zip was made or edited by hand: `CreateVikingXML` writes each `.stos` once, at the root. | A member in a subfolder is never read. | Re-publish the group: `CreateVikingXML` writes a new zip when the names differ. Never edit a zip by hand. |
| `no VolumeData.xml to read` | The web server serves a copy without `VolumeData.xml` files, as [Publish a volume folder](publish-a-volume-folder-to-the-web-server.md) copies it. | Nothing: Viking never reads them. | The bytes are still compared. Run the script on the build host too, to check the group's transform list. |
| `ZIP NOT FOUND`, `ZIP UNREADABLE`, `ZIP DAMAGED` | The zip is missing, cut short by an interrupted copy, or not a zip. | Opens the volume without the zip and downloads every `.stos` of the group one by one; slow on a large volume. | Copy the zip from the build host again with its time kept ([Publish a volume folder](publish-a-volume-folder-to-the-web-server.md)); on the build host, re-publish the group. |

After a re-publish, run the script again; it must print `0 problem(s)`. If the web server serves a copy, copy the
VikingXML and the zips there with their times kept and run it on the address too. Annotators load the new zip the
next time they open the volume
([Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md)).

Re-publishing changes where sections sit for anyone who traced on the old zip. On an annotated volume, read
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `urllib.error.HTTPError: HTTP Error 404: Not Found` on the first read | The address is not a VikingXML. | Use the address you open in Viking. |
| `FileNotFoundError` on the first read | The path is not the VikingXML on the build host. | Give the full path, for example `"$VOL/SliceToVolume.VikingXML"`. |
| Every member `not in the group folder`, and no `not a transform of the group` line | The web server does not serve the group folders (`<block>/<group>/*.stos`). | Serve them: Viking falls back to them when a zip cannot be read ([Publish a volume folder](publish-a-volume-folder-to-the-web-server.md), What the server needs). Or run the script on the build host. |
| No `StosGroup` lines | The file lists no groups: `Mosaic.VikingXML` registers nothing. | Use `SliceToVolume.VikingXML` or `Grid32.VikingXML`. |
