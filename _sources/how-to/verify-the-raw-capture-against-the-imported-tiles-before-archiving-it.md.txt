---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (RemoveMissingTiles: tiles not on disk or not readable are skipped with an ERROR line; CreateTilesFromIDocTileData: a tile is named by its place in the .idoc, %03d, from 0; AddIdocNode copies the .idoc into the section; UndecodableTiles.json, Histogram files and .pickle caches written beside the tiles)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialem_utils.py (get_import_cache_path: the capture folder itself unless NORNIR_IMPORT_CACHE_PATH is set); importers/cache_key.py and idoc.py (commits 5118545: caches keyed to their capture; ce6ecb0: ContrastOverrides.txt read from the capture)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (ParseMetadataFromFilename: section number then an optional version letter; the highest version is imported)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xfileelementwrapper.py (Checksum of a Data node: md5 of the file)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/templates.py (TileCoordFormat %03d)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/__init__.py (LoadOrCreateHistogramCutoffs: an empty ContrastOverrides.txt is created when the file has no section; EROFS logged as a warning)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU: TEMImport of a four-section copy of the Nornir tutorial capture with no ContrastOverrides.txt wrote one at the top of the capture, 22 bytes, '#Section Min Max Gamma'"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU: a five-section capture (copies of the Nornir tutorial sections 695 and 696, each .idoc trimmed to its four tiles) imported, built and aligned; the capture's md5 list before and after TEMImport compared; the script below run on it (0 problems), the archive check run on a clean copy and on one with a changed byte and a deleted file"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37, 2026-12-07: a fault capture imported (one tile deleted, one cut to half its size, a section in two folders 702 and 702B), then a folder added and an .idoc edited after the import; the script's output below"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.41, 2026-12-07, CPU, MQTT off, operator walk on a fresh copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 691, 693-695 (4 tiles each): the script, --decode and --manifest as written; --manifest failed with FileNotFoundError until the archive folder existed; after mkdir, rsync and md5sum -c gave exit 0"
---

(verify-raw-capture)=
# Verify the raw capture against the imported tiles before archiving it

Check, section by section, that every tile of a SerialEM capture is in the volume, then copy the capture to the
archive and prove the copy is whole, before the original is deleted.

The raw capture is the only full record of the tissue. Import keeps each tile as 8-bit codes in steps of the camera
noise ([How Nornir builds a volume](../explanation/nornir-tem-pipeline.md)); the raw 16-bit tiles hold more, and a
new import (another `-CrushK`, `-NoCrush`) needs them. A tile that never reached the volume is a hole in that
section's mosaic, and once the capture is gone it cannot be filled. Whether to delete the raw capture at all is the
lab's decision ([Free disk space inside a volume](free-disk-space-inside-a-volume.md#free-disk-space-large-savings)).

The imported tiles cannot be compared with the raw ones by hash: import converts every tile. The check compares
names and counts instead, and the archived copy is checked by hash against the original.

## Before you start

- {term}`TEMImport` has run on the whole capture, and its errors file has been read
  ([Read the errors file](read-the-errors-file-which-error-lines-are-expected.md)).
- A shell in the {term}`build appliance` with the volume folder in `VOL`, the capture folder in `CAPTURE` and the archive
  folder in `ARCHIVE` ([Run the build appliance](run-the-build-appliance.md)).
- Room on the archive for the whole capture. Measure it: `du -sh "$CAPTURE"`.

## What import does with each file

| In the capture | In the volume (`TEM/<section>/TEM/`) |
|---|---|
| `<section>/` folder, named by section number and an optional version letter (`702`, `702B`) | One section folder per number, `0702`. Of several folders with one number, only the highest version is imported. |
| `*.idoc` | Copied as is; its md5 is the `Checksum` of `<Data Name="IDoc">` in the section's `VolumeData.xml`. |
| Each tile the `.idoc` names (`10000.tif`, ...) | `Quantized/TilePyramid/001/<n>.png`, where `<n>` is the tile's place in the `.idoc` from `000`. With `-NoCrush` the filter is `Raw8`. A tile that is missing or unreadable is skipped and has no file. The numbers are the capture's frame order, by design. |
| `*.log`, `*_Notes.txt` | Copied; the notes also go into `VolumeData.xml`. |
| `ContrastOverrides.txt`, `FlipList.txt` at the top | Read, not copied. Keep them with the capture. When the capture has no `ContrastOverrides.txt` (or one with no section in it), import writes one at the top holding only the header line `#Section Min Max Gamma`; on a read-only capture it logs `Warning: Unable to create default histogram cutoff file on read-only filesystem` and goes on. |

Import also writes into the capture folder that `ContrastOverrides.txt` (with or without `NORNIR_IMPORT_CACHE_PATH`)
and, unless that variable sends them elsewhere
([Keep import caches off an archived capture](keep-import-caches-off-an-archived-capture.md)), a `.pickle` beside
each `.idoc` and `.log`, `Histogram.gains.json`, `Histogram.noise.json` and, for a damaged tile,
`UndecodableTiles.json`. They are caches that a later import of the same capture reads again; each records the
capture it was measured from, so another capture never reuses them. They do no harm in the archive.

## 1. Compare the capture with the volume

Save this as `verify_capture.py`:

% check: skip needs a capture folder and a volume imported from it
```python
"""Compare a SerialEM capture folder with the tiles a Nornir import made from it.

Usage: python3 verify_capture.py <capture folder> <volume folder> [--decode] [--manifest <file>]

For each section folder of the capture: which tiles its .idoc names, which of them are in the folder, and which
the volume holds at level 1 (TilePyramid/001). --decode also opens every level-1 tile. --manifest writes the md5
of every file in the capture, for checking the archived copy with md5sum -c. Prints one line per folder and a last
line "<n> problem(s)"; exits 1 when there are problems.
"""
import glob
import hashlib
import os
import re
import sys
import xml.etree.ElementTree as ET


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def idoc_images(path):
    with open(path, encoding='latin-1') as f:
        return re.findall(r'^\[Image\s*=\s*(.+?)\s*\]', f.read(), flags=re.M)


def imported_idoc(section_dir):
    """md5 of the .idoc the volume's section was imported from (VolumeData.xml, Data Name="IDoc")."""
    vd = os.path.join(section_dir, 'VolumeData.xml')
    if not os.path.isfile(vd):
        return None
    for data in ET.parse(vd).getroot().iter('Data'):
        if data.get('Name') == 'IDoc':
            copy = os.path.join(section_dir, data.get('Path'))
            return data.get('Checksum') or (md5(copy) if os.path.isfile(copy) else None)
    return None


def check_folder(src, section_dir, decode):
    """Problems of one capture folder that the volume section was imported from."""
    notes = []
    names = idoc_images(glob.glob(os.path.join(src, '*.idoc'))[0])
    on_disk = [n for n in names if os.path.isfile(os.path.join(src, n))]
    levels = glob.glob(os.path.join(section_dir, '*', 'TilePyramid', '001'))
    level1 = sorted(os.listdir(levels[0])) if len(levels) == 1 else []
    # An import names each tile by its place in the .idoc, from 000 (importers/idoc.py, CreateTilesFromIDocTileData).
    expected = {f'{i:03d}': n for i, n in enumerate(names) if n in on_disk}
    have = {os.path.splitext(f)[0] for f in level1}
    if len(levels) != 1:
        notes.append(f'{len(levels)} TilePyramid/001 folders')
    if len(on_disk) < len(names):
        notes.append(f'{len(names) - len(on_disk)} tile(s) the .idoc names are not in the folder')
    lacking = [expected[k] for k in sorted(expected) if k not in have]
    if lacking:
        notes.append('not in the volume: ' + ', '.join(lacking[:5]) + (' ...' if len(lacking) > 5 else ''))
    extra = sorted(have - set(expected))
    if extra:
        notes.append('volume tiles with no file in the folder: ' + ', '.join(extra[:5]))
    for f in glob.glob(os.path.join(src, '*.log')):
        copy = os.path.join(section_dir, os.path.basename(f))
        if os.path.isfile(copy) and md5(copy) != md5(f):
            notes.append(f'{os.path.basename(f)} differs from the volume copy')
    if decode:
        from PIL import Image
        for f in level1:
            try:
                with Image.open(os.path.join(levels[0], f)) as im:
                    im.load()
            except Exception as e:  # report any tile that does not decode
                notes.append(f'{f} does not decode: {e}')
    mb = sum(os.path.getsize(os.path.join(src, n)) for n in on_disk) / 1e6
    return f'idoc {len(names)} tiles, folder {len(on_disk)} ({mb:.1f} MB), volume {len(have)}', notes


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if '--manifest' in argv:
        manifest = argv[argv.index('--manifest') + 1]
        args.remove(manifest)
    else:
        manifest = None
    capture, volume = args[0], args[1]
    decode = '--decode' in argv
    problems = 0

    by_number = {}
    for d in sorted(os.listdir(capture)):
        m = re.match(r'(\d+)', d)
        if m and os.path.isdir(os.path.join(capture, d)):
            by_number.setdefault(int(m.group(1)), []).append(d)

    for number, folders in sorted(by_number.items()):
        section_dir = os.path.join(volume, 'TEM', f'{number:04d}', 'TEM')
        source_md5 = imported_idoc(section_dir)
        for name in folders:
            src = os.path.join(capture, name)
            idocs = glob.glob(os.path.join(src, '*.idoc'))
            if source_md5 is None:
                print(f'{name}: PROBLEM: section {number} is not in the volume')
                problems += 1
            elif len(idocs) != 1:
                print(f'{name}: PROBLEM: {len(idocs)} .idoc files; check this folder by hand')
                problems += 1
            elif md5(idocs[0]) != source_md5:
                if len(folders) > 1:
                    print(f'{name}: not imported (section {number} came from another folder of this capture)')
                else:
                    print(f'{name}: PROBLEM: its .idoc differs from the one section {number} was imported from')
                    problems += 1
            else:
                summary, notes = check_folder(src, section_dir, decode)
                problems += bool(notes)
                print(f'{name}: {"PROBLEM" if notes else "OK"}: {summary}' + ('; ' + '; '.join(notes) if notes else ''))
        if len(folders) > 1 and source_md5 is not None and not any(
                len(glob.glob(os.path.join(capture, f, '*.idoc'))) == 1
                and md5(glob.glob(os.path.join(capture, f, '*.idoc'))[0]) == source_md5 for f in folders):
            print(f'{number}: PROBLEM: no folder holds the .idoc section {number} was imported from')
            problems += 1

    in_volume = {int(os.path.basename(os.path.dirname(p))) for p in glob.glob(os.path.join(volume, 'TEM', '[0-9]*', 'TEM'))}
    for number in sorted(in_volume - set(by_number)):
        print(f'{number}: note: in the volume, no folder in this capture')

    if manifest:
        with open(manifest, 'w', encoding='utf-8', newline='\n') as out:
            for root, dirs, files in os.walk(capture):
                dirs.sort()
                for f in sorted(files):
                    p = os.path.join(root, f)
                    out.write(f'{md5(p)}  {os.path.relpath(p, capture)}\n')
        print(f'manifest: {manifest}')
    print(f'{problems} problem(s)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
```

Run it:

```bash
python3 verify_capture.py "$CAPTURE" "$VOL"
```

Each folder of the capture gets one line, then the count of problems. A complete capture, as measured:

```text
690: OK: idoc 4 tiles, folder 4 (133.2 MB), volume 4
691: OK: idoc 4 tiles, folder 4 (133.2 MB), volume 4
...
0 problem(s)
```

`idoc` is the number of tiles the `.idoc` names, `folder` how many of them are in the capture folder (with their
size), and `volume` how many the volume holds at full resolution. The three numbers are equal for a whole section.

The fault capture of the test gave:

```text
700: PROBLEM: idoc 4 tiles, folder 3 (79.0 MB), volume 3; 1 tile(s) the .idoc names are not in the folder
701: PROBLEM: idoc 4 tiles, folder 4 (91.6 MB), volume 3; not in the volume: 10015.tif
702: not imported (section 702 came from another folder of this capture)
702B: OK: idoc 4 tiles, folder 4 (104.9 MB), volume 4
703: PROBLEM: its .idoc differs from the one section 703 was imported from
704: PROBLEM: section 704 is not in the volume
4 problem(s)
```

| Line | What it means for the tissue | What to do |
|---|---|---|
| `<n> tile(s) the .idoc names are not in the folder` | The microscope recorded tiles that are not in the capture. The volume lacks them too: a hole in that section. | Find the files (another disk, a failed copy from the microscope PC), put them in the folder and run `TEMImport` again. If they are lost, record the hole. |
| `not in the volume: <files>` | The tile is in the capture, but import skipped it, almost always because the file is damaged (the import's errors file says `not readable images`). | Replace it from the microscope PC's copy and import again. A damaged file in the archive is still worth keeping: it is all there is. |
| `not imported (section <n> came from another folder of this capture)` | A {term}`recapture`: the volume uses the other folder. This folder's tiles are not in the volume. | Not a problem. Keep it in the archive; it is the only copy of that capture. |
| `its .idoc differs from the one section <n> was imported from` | The `.idoc` was changed or replaced after the import, so the volume may not match this capture. | Find out why before archiving. Tile numbers follow the capture's frame order, so an edited `.idoc` is a different capture: import it into a fresh volume, not over the old one (an import over it renumbers the tiles under existing annotations). |
| `section <n> is not in the volume` | The folder was added after the import, or the import was run with `-Sections`. | Import it ([Add newly captured sections to a volume](add-newly-captured-sections-to-a-volume.md)), or record why it is left out. |
| `volume tiles with no file in the folder` | The volume has a tile the capture folder no longer has: the file was moved or deleted after the import. | Find the file before archiving; the volume's copy is only the 8-bit import. |
| `<n> .idoc files; check this folder by hand` | Two captures in one folder. The script does not check these. | Compare the folder with the section by hand. |
| `<name>.log differs from the volume copy` | The capture log changed after the import. | Find out why; keep the capture's own log. |
| `<number>: note: in the volume, no folder in this capture` | The volume has a section this capture does not: it came from another capture folder. | Archive that one too. |

Run it again until it prints `0 problem(s)`, or until each remaining problem is one you have recorded on purpose.

To check that every imported tile also reads, add `--decode`. It opens every full-resolution tile of the volume, so
on a large volume it takes as long as reading the whole `TilePyramid/001` folder once:

```bash
python3 verify_capture.py "$CAPTURE" "$VOL" --decode
```

## 2. Write the checksum list

Run the script once more with `--manifest`: it writes the md5 of every file in the capture, with paths relative
to the capture folder. Keep this file outside the capture folder, and keep a copy with the volume's records:

```bash
mkdir -p "$ARCHIVE"
python3 verify_capture.py "$CAPTURE" "$VOL" --manifest "$ARCHIVE/../capture-md5.txt"
```

The `mkdir` comes first: the list goes beside the archive folder, and the path `"$ARCHIVE/.."` only resolves once
that folder exists.

Write it after the last `TEMImport`: import adds cache files to the capture, and a list made earlier misses them.

## 3. Copy the capture to the archive

Keep the file times:

```bash
rsync -a "$CAPTURE"/ "$ARCHIVE"/
```

## 4. Check the archived copy

```bash
cd "$ARCHIVE" && md5sum --quiet -c ../capture-md5.txt; echo "exit $?"
```

A whole copy prints only `exit 0`. A copy with one changed byte and one file missing printed:

```text
691/10015.tif: FAILED
md5sum: 692/1.log: No such file or directory
692/1.log: FAILED open or read
md5sum: WARNING: 1 listed file could not be read
md5sum: WARNING: 1 computed checksum did NOT match
exit 1
```

Copy each named file again and check again. Run this check against the archive itself, not against a local
staging copy: a copy to tape or cloud storage is only proven by reading it back.

## 5. Delete the original

Only after step 1 printed `0 problem(s)` (or only recorded problems) and step 4 printed `exit 0`. Note in the
volume's records where the archive is and where the checksum list is, so the next person can restore the capture
and import again.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Every folder: `section <n> is not in the volume` | `VOL` points at the wrong folder, or the import wrote the volume elsewhere. | Check that `"$VOL/TEM"` holds the section folders (`0690`, ...). |
| `<n> TilePyramid/001 folders` | The section was imported twice with different filters (`-NoCrush` once). | Check which filter the volume uses ([Free disk space inside a volume](free-disk-space-inside-a-volume.md)); the script needs one. |
| `md5sum: ../capture-md5.txt: No such file or directory` | The list is not beside the archive folder. | Give its full path to `md5sum -c`. |
| Every file `FAILED` in step 4 | `md5sum -c` ran in the wrong folder; paths in the list are relative to the capture folder. | `cd "$ARCHIVE"` first. |
