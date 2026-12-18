---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (MRCFile.Load: frame width, height and count, mode, pixel size = cell size / grid size / 10 in nm, extended header size; HealthProblem: 'truncated: <n> bytes, header implies <m>', checked before each section; one tile per frame, named %03d.png from 000; level-1 completion record .mrc_export_complete.json with num_tiles, source and crop_border; TilePyramid NumberOfTiles and Stage.mosaic from the frame count; channel Scale from the header; SelectOneFilePerSection via shared.py)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (ParseMetadataFromFilename: section number from the leading digits of the file name, then an optional version letter; SelectOneFilePerSection: higher version, then later creation date; CropBorderForFrame)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialem_utils.py (get_import_cache_path: cache files beside the .mrc unless NORNIR_IMPORT_CACHE_PATH is set)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ImportMRC: -CropTo, -CrushK, -NoCrush; no -Sections)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/MRC/SmallMouse (sections 1 and 2, 16 frames of 4096 x 4096 each, mode 1, 2.176 nm) imported with ImportMRC (default, -CrushK 1.5, -CrushK 4, -CropTo 4080); the script below run on each, and on a fault copy (a stack cut short, a stack added after the import, a second stack for section 1, a deleted tile); md5sum -c run on an archive copy. The test data are not tissue from an example volume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.41, 2026-12-07, CPU, MQTT off, a fresh copy of SmallMouse: ImportMRC, the script (0 problems), step 2 as written with mkdir first (exit 0)"
---

# Verify an MRC capture against its imported tiles before archiving it

Check, stack by stack, that every frame of a SerialEM `.mrc` capture reached the volume at the right pixel size,
then archive the capture and prove the copy is whole, before the original is deleted.

This is the `.mrc` version of
[Verify the raw capture against the imported tiles before archiving it](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md),
which covers `.idoc` captures. Why the raw capture matters, and the archive steps, are on that page; this page adds
what is different for a stack.

An `.mrc` stack holds a whole {term}`section`: a header that says how many frames it has, how large each one is and
the pixel size, then the frames themselves. `ImportMRC` writes one {term}`tile` per frame. So the check is direct:
the frame count, frame size and pixel size in the header must match what the volume holds. A section that lacks a
frame has a hole in its {term}`mosaic`; a wrong pixel size makes every length, area and distance measured in it wrong
by the same factor. Both can only be repaired from the raw stack.

## Before you start

- `ImportMRC` has run on the whole capture and its errors file has been read
  ([Import from DM4, MRC or a plain image folder](import-from-dm4-mrc-or-a-plain-image-folder.md), step 3).
- A shell in the {term}`build appliance` with the volume in `VOL`, the capture in `CAPTURE` and the archive folder in `ARCHIVE`
  ([Run the build appliance](run-the-build-appliance.md)).

## What import does with each stack

| In the capture | In the volume (`TEM/<section>/TEM/`) |
|---|---|
| `0005.mrc`, `5.mrc`, `0347B.mrc`: the leading number is the section | Section folder `0005`. Of two stacks with one number, the higher version letter is imported, then the later file; the other is not imported. |
| Header: frame count | One tile per frame, `000.png` upward, in `<filter>/TilePyramid/001`; `Stage.mosaic` places the same number. |
| Header: frame width and height | The tile size, less twice the border when `-CropTo` cropped it. |
| Header: pixel size (cell size over grid size, in Å) | `UnitsPerPixel` of `Scale/X` in the channel's `VolumeData.xml`, in nm. |
| (written by the import) | `.mrc_export_complete.json` beside the tiles: the frame count, the stack's file name and the border cropped. It is written only after every tile of the section was exported. |

The filter is `Quantized` for a quantized import, and `Raw8` for `-NoCrush` and for an 8-bit stack. Import also
writes into the capture: a `ContrastOverrides.txt` at the top when there is none, and `Histogram-<n>.gains.json` and
`Histogram-<n>.noise.json` beside each stack unless `NORNIR_IMPORT_CACHE_PATH` sends those elsewhere
([Keep import caches off an archived capture](keep-import-caches-off-an-archived-capture.md)). They do no harm in the
archive.

## 1. Compare the stacks with the volume

Save this as `verify_mrc_import.py`:

% check: skip needs a capture of .mrc stacks and a volume imported from it
```python
"""Compare SerialEM MRC stacks with the sections a Nornir ImportMRC made from them.

Usage: python3 verify_mrc_import.py <capture folder> <volume folder> [--decode] [--manifest <file>]

For each .mrc below the capture folder: the header's frame count, frame size and pixel size, whether the file is as
long as its header says, and what the volume holds for that section (level-1 tiles, Stage.mosaic, the import's
completion record, the recorded pixel size). --decode also opens every level-1 tile. --manifest writes the md5 of
every file in the capture, for checking the archived copy with md5sum -c. Prints one line per stack and a last
line "<n> problem(s)"; exits 1 when there are problems.
"""
import glob
import hashlib
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

BYTES_PER_PIXEL = {0: 1, 1: 2, 2: 4, 6: 2}  # MRC modes: 8-bit, signed 16-bit, float, unsigned 16-bit
MARKER = '.mrc_export_complete.json'  # written by ImportMRC when every tile of a section is exported


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def mrc_header(path):
    with open(path, 'rb') as f:
        h = f.read(1024)
    endian = '>' if struct.unpack('<I', h[0xD4:0xD8])[0] == 17 else '<'
    nx, ny, nz, mode = struct.unpack(endian + '4I', h[0:16])
    mx, my, _ = struct.unpack(endian + '3I', h[0x1C:0x28])
    cx, cy, _ = struct.unpack(endian + '3f', h[0x28:0x34])
    (ext,) = struct.unpack(endian + 'I', h[0x5C:0x60])
    expected = 1024 + ext + nx * ny * nz * BYTES_PER_PIXEL.get(mode, 0)
    return dict(nx=nx, ny=ny, nz=nz, mode=mode, nm=cx / mx / 10, expected=expected)


def imported_level(channel_dir):
    """The level-1 folder of the filter the import wrote (the one holding the completion record), and the record."""
    for level in sorted(glob.glob(os.path.join(channel_dir, '*', 'TilePyramid', '001'))):
        marker = os.path.join(level, MARKER)
        if os.path.isfile(marker):
            with open(marker, encoding='utf-8') as f:
                return level, json.load(f)
    return None, None


def recorded_nm(channel_dir):
    root = ET.parse(os.path.join(channel_dir, 'VolumeData.xml')).getroot()
    x = root.find('Scale/X')
    return None if x is None else float(x.get('UnitsPerPixel'))


def check_stack(path, volume, decode):
    """Summary and problems of one stack."""
    notes = []
    hd = mrc_header(path)
    size = os.path.getsize(path)
    summary = f"{hd['nz']} frames of {hd['nx']} x {hd['ny']}, {hd['nm']:.3f} nm"
    if size < hd['expected']:
        notes.append(f"truncated: {size:,} bytes, header implies {hd['expected']:,}")
    number = int(re.match(r'\d+', os.path.basename(path)).group(0))
    channel_dir = os.path.join(volume, 'TEM', f'{number:04d}', 'TEM')
    if not os.path.isdir(channel_dir):
        return summary, notes + [f'section {number} is not in the volume']
    level, record = imported_level(channel_dir)
    if level is None:
        return summary, notes + ['no finished import in the volume (no completion record)']
    if record.get('source') != os.path.basename(path):
        return summary, [f"not imported (section {number} came from {record.get('source')})"]
    border = int(record.get('crop_border', 0))
    tiles = sorted(f for f in os.listdir(level) if f.endswith('.png'))
    expected_tiles = [f'{i:03d}.png' for i in range(hd['nz'])]
    missing = [t for t in expected_tiles if t not in tiles or os.path.getsize(os.path.join(level, t)) == 0]
    filter_name = os.path.basename(os.path.dirname(os.path.dirname(level)))
    summary += f"; volume {filter_name} {len(tiles)} tiles"
    if border:
        summary += f", cropped {border} px a side"
    if missing:
        notes.append('tiles missing or empty: ' + ', '.join(missing[:5]) + (' ...' if len(missing) > 5 else ''))
    extra = sorted(set(tiles) - set(expected_tiles))
    if extra:
        notes.append('tiles beyond the frame count: ' + ', '.join(extra[:5]))
    if int(record.get('num_tiles', -1)) != hd['nz']:
        notes.append(f"import recorded {record.get('num_tiles')} tiles, header says {hd['nz']}")
    with open(os.path.join(channel_dir, 'Stage.mosaic'), encoding='utf-8') as f:
        placed = int(re.search(r'number_of_images:\s*(\d+)', f.read()).group(1))
    if placed != hd['nz']:
        notes.append(f'Stage.mosaic places {placed} tiles')
    nm = recorded_nm(channel_dir)
    if nm is None or abs(nm - hd['nm']) > 1e-4 * hd['nm']:
        notes.append(f'volume pixel size {nm} nm, header {hd["nm"]:.4f} nm')
    if tiles:
        from PIL import Image
        want = (hd['nx'] - 2 * border, hd['ny'] - 2 * border)
        for t in (tiles if decode else tiles[:1]):
            try:
                with Image.open(os.path.join(level, t)) as im:
                    im.load()
                    if im.size != want:
                        notes.append(f'{t} is {im.size[0]} x {im.size[1]}, expected {want[0]} x {want[1]}')
            except Exception as e:  # report any tile that does not decode
                notes.append(f'{t} does not decode: {e}')
    return summary, notes


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    manifest = None
    if '--manifest' in argv:
        manifest = argv[argv.index('--manifest') + 1]
        args.remove(manifest)
    capture, volume = args[0], args[1]
    decode = '--decode' in argv
    problems = 0
    stacks = sorted(p for p in glob.glob(os.path.join(capture, '**', '*.mrc'), recursive=True)
                    if re.match(r'\d+', os.path.basename(p)))
    for path in stacks:
        summary, notes = check_stack(path, volume, decode)
        name = os.path.relpath(path, capture)
        if notes and notes[0].startswith('not imported'):
            print(f'{name}: {notes[0]}')
            continue
        problems += bool(notes)
        print(f'{name}: {"PROBLEM" if notes else "OK"}: {summary}' + ('; ' + '; '.join(notes) if notes else ''))
    numbers = {int(re.match(r'\d+', os.path.basename(p)).group(0)) for p in stacks}
    for d in sorted(glob.glob(os.path.join(volume, 'TEM', '[0-9]*'))):
        if int(os.path.basename(d)) not in numbers:
            print(f'{int(os.path.basename(d))}: note: in the volume, no stack in this capture')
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
python3 verify_mrc_import.py "$CAPTURE" "$VOL"
```

Each stack gets one line, then the count of problems. The two test stacks, imported with defaults:

```text
0001/1.mrc: OK: 16 frames of 4096 x 4096, 2.176 nm; volume Quantized 16 tiles
0002/2.mrc: OK: 16 frames of 4096 x 4096, 2.176 nm; volume Quantized 16 tiles
0 problem(s)
```

`frames` and the size are from the header; `volume` is the filter the import wrote and how many tiles it holds at
full resolution. For a whole section the tile count equals the frame count.

A capture with faults gave:

```text
0001/1.mrc: OK: 16 frames of 4096 x 4096, 2.176 nm; volume Quantized 16 tiles
0002/2.mrc: PROBLEM: 16 frames of 4096 x 4096, 2.176 nm; volume Quantized 15 tiles; tiles missing or empty: 005.png
0003/3.mrc: PROBLEM: 16 frames of 4096 x 4096, 2.176 nm; section 3 is not in the volume
0004/4.mrc: PROBLEM: 16 frames of 4096 x 4096, 2.176 nm; truncated: 200,000,000 bytes, header implies 536,941,568; section 4 is not in the volume
old/0001.mrc: not imported (section 1 came from 1.mrc)
3 problem(s)
```

| Line | What it means for the tissue | What to do |
|---|---|---|
| `truncated: <n> bytes, header implies <m>` | The stack is shorter than its header says: an unfinished copy from the microscope PC, or a failed write. Its last frames are missing or partial. `ImportMRC` skipped it (`UNHEALTHY ... section skipped` in the log). | Copy the stack again from the microscope PC and run `ImportMRC` again; finished sections are skipped. If no whole copy exists, record which frames are lost. |
| `section <n> is not in the volume` | The stack was added after the import, or the import skipped it. | Import it ([Add newly captured sections to a volume](add-newly-captured-sections-to-a-volume.md)), or record why it is left out. |
| `not imported (section <n> came from <file>)` | A second stack for the same section; the volume uses the other one. | Not a problem. Keep it in the archive; it is the only copy of that capture. |
| `tiles missing or empty: <names>` | The volume lacks those frames: a hole in the section. | Run `ImportMRC` again with the same options: a section with a missing tile is exported again (the fault copy above came back whole). Then rebuild the section's mosaic ([Re-run a build after a change](re-run-a-build-after-a-change.md)). |
| `no finished import in the volume (no completion record)` | The import of this section stopped part way. | Run `ImportMRC` again with the same options; it finishes the section. |
| `volume pixel size <x> nm, header <y> nm` | The volume's scale is not the stack's. | Find out which is right before anything is measured; see [Fix sections with the wrong pixel size](fix-sections-with-the-wrong-pixel-size.md). |
| `<tile> is <w> x <h>, expected ...` | A tile does not have the frame size less the recorded crop: it was written by another run or changed afterwards. | Delete the tile and run `ImportMRC` again with the volume's options; then check again. |
| `<n>: note: in the volume, no stack in this capture` | The section came from another capture folder. | Check and archive that capture too. |

Run it again until it prints `0 problem(s)`, or until each remaining problem is one you have recorded on purpose.

To check that every imported tile also reads, add `--decode`. It opens every full-resolution tile, so it takes as
long as reading the section's level-1 folder once:

```bash
python3 verify_mrc_import.py "$CAPTURE" "$VOL" --decode
```

## 2. Archive the capture and check the copy

Write the checksum list after the last import (import adds its cache files to the capture), keep it outside the
capture folder, then copy and check:

```bash
mkdir -p "$ARCHIVE"
python3 verify_mrc_import.py "$CAPTURE" "$VOL" --manifest "$ARCHIVE/../capture-md5.txt"
rsync -a "$CAPTURE"/ "$ARCHIVE"/
cd "$ARCHIVE" && md5sum --quiet -c ../capture-md5.txt; echo "exit $?"
```

A whole copy prints only `exit 0`. What a failed check looks like, and when the original may be deleted, are steps 4
and 5 of [Verify the raw capture against the imported tiles before archiving it](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Every stack: `section <n> is not in the volume` | `VOL` points at the wrong folder. | Check that `"$VOL/TEM"` holds the section folders (`0001`, ...). |
| A `struct.error` traceback | A `.mrc` file too short to hold even its header. `ImportMRC` logs `UNHEALTHY <file>: header does not parse (...)` for it and skips it. | Copy it again from the microscope PC, or move it out of the capture. |
| Every stack: `no finished import in the volume` | The volume was imported by {term}`TEMImport` from `.idoc` files, not by `ImportMRC`. | Use the [`.idoc` page](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md). |
