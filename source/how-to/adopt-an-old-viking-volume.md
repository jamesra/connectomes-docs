---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AdoptVikingVolume, ListStosGroups, CreateVikingXML)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/vikingvolume.py"
  - "nornir:nornir-buildmanager/tests/importers/test_vikingvolume.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (CompressTransforms)"
  - "nornir:nornir-docker/agent/rules/build-agent-rules.md (never on a live volume)"
  - "nornir:.cursor/nornir-bug-review-master.md (C13-B001)"
---

# Adopt an old Viking-layout volume into Nornir

Turn a copy of a volume built before Nornir's current layout (one folder per section with `grid.mosaic`, `.stos`
files at the top) into a Nornir volume with a {term}`VolumeData.xml` tree, without changing any image.

`AdoptVikingVolume` **moves** files out of the source folder into the new volume and renames them. It never rewrites
image bytes, and it locks every {term}`mosaic`, section pair and {term}`filter` it adopts, so the tissue stays exactly
where annotators traced it. Locks are described in [Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md).

## Before you start

- **Work on a copy, never the volume Viking serves.** The source is emptied as it is adopted. Copy the old volume
  to a new folder and rename the copy so its name ends in `_Original` (e.g. `RC1_Original`). The pipeline refuses a
  source still named `RC1` and any folder named `Rabbit`.
- Let the copy finish. The pipeline compares the section folders with `num_sections` in `volume.vikingxml` and
  refuses an incomplete copy.
- An empty destination folder on the same share (moves within one share are fast; across shares they copy).
- A shell in the build appliance, as in [Build a volume](build-a-volume.md).

What the source must hold:

| In the source | Becomes, in the new volume (`<NNNN>` = `TEM/<NNNN>/TEM/`) |
|---|---|
| `volume.vikingxml` (required: scale, section count, default section) | copied to the volume folder |
| `<NNNN>/<NNNN>_Supertile.mosaic`, `translate.mosaic`, `grid.mosaic` | `<NNNN>/Stage.mosaic`, `Translated_Stage_Max0.5.mosaic`, `Grid.mosaic` |
| `<NNNN>/8-bit/` (captured tiles) | `<NNNN>/Raw8/TilePyramid` |
| `<NNNN>/TEM/` (Viking display tiles) | `<NNNN>/Leveled/Tileset` |
| `<NNNN>_mosaic_<ds>.png`, `_blob_`, `_mask_` (assembled images) | `Leveled`, `Blob`, `Mask` image sets (read-only) |
| `<NNNN>/<Channel>/` (molecular channels) | channel `<Channel>`, filter `VikingTEM` |
| `<mapped>-<control>_grid_<ds>.stos`, `_brute_32.stos` | {term}`StosGroup`s `TEM/Grid8`, `Grid16`, `Grid32`, `Brute32` |
| `StosMap.txt`, `FlipList.txt`, `About.xml`, `Stos.zip`, `RC1.zip` | copied or moved to the volume folder |

## 1. Dry run

```bash
SRC=/storage4/Volumes/RC1_Original
DEST=/storage4/Volumes/RC1
nornir-build AdoptVikingVolume "$DEST" "$SRC" -Sections 1,2,47 -DryRun
```

The dry run moves and writes nothing in the volume (it writes only its own logs). It prints one line per planned
action:

```text
Inventoried 2 sections, 1 stos, 7 root assemble PNGs. Scale=2.176 nm/px
DryRun: printing planned moves, not writing dest data
COPY .../RC1_Original/volume.vikingxml -> .../RC1/volume.vikingxml
MOVE .../RC1_Original/0001/grid.mosaic -> .../RC1/TEM/0001/TEM/Grid.mosaic
MOVE .../RC1_Original/0001/8-bit -> .../RC1/TEM/0001/TEM/Raw8/TilePyramid
MOVE .../RC1_Original/0001/TEM -> .../RC1/TEM/0001/TEM/Leveled/Tileset
WRITE .../RC1/TEM/Grid16/2-1_ctrl-TEM_Raw8_map-TEM_Raw8.stos from .../RC1_Original/0002-0001_grid_16.stos
```

(From the pipeline's test fixture: two sections and one pair.) Check the scale and the counts in the first line, and
that every section you expect has its three mosaics.

## 2. Adopt

Start with a few sections, check them (step 3), then run the rest. Run the same command without `-DryRun`:

```bash
nornir-build AdoptVikingVolume "$DEST" "$SRC" -Sections 1,2,47
```

Then all sections:

```bash
nornir-build AdoptVikingVolume "$DEST" "$SRC"
```

- A run that stops part way can be run again: what is already in place is logged as `SKIP mosaic already present`,
  `SKIP section file adopt: <n>` and so on, and the rest is moved.
- A pair is adopted only when both its sections are: `SKIP stos <name> until both sections are adopted`.
- Files the pipeline does not know stay in the source (for example each section's `histogram.txt`). Look at what is
  left before you delete the source copy.

## 3. Check

1. Every adopted element is locked:

   ```bash
   grep -rl 'Locked="1"' "$DEST" --include=VolumeData.xml
   ```

2. The pairs are there:

   ```bash
   nornir-build ListStosGroups "$DEST"
   ```

3. Tiles the old mosaics name but the copy lacks are reported, not made up:
   `Section <NNNN>: <n> mosaic tiles missing from capture pyramid (not inventing transforms). First: [...]`. Find
   those files in the original before going on.

## Do not rebuild an adopted volume yet

Adopted mosaics carry no `Compressed` mark. Before Nornir 1.7.34, `Prune` and `Mosaic` (and so `TEMBuild` and
`TEMBuildLegacy`) rewrite such a mosaic even when it is locked (Nornir issue C13-B001): on a test volume one `Prune`
run rewrote the locked `Stage.mosaic`. The rewrite keeps six significant digits, so on a large volume tile positions
can move by up to half a pixel, which moves the tissue under the annotations. On 1.7.33 or earlier, do not run these
stages on an adopted volume.

This is fixed in Nornir 1.7.34: those stages skip a locked transform (`Skipping compression of locked transform:
<path>`), and its file and checksum stay byte for byte the same. Even then, ask the Nornir owner before any rebuild
step on an adopted volume.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Refusing to read or write the live Rabbit volume` | Source or destination is named `Rabbit`. | Never adopt the served volume; copy it first. |
| `Source is still named RC1; rename the clone to RC1_Original first` | The copy kept the original name. | Rename the copy. |
| `Destination and source are the same path` | Both arguments name one folder. | Give an empty destination folder. |
| `Missing volume.vikingxml in <path>` | Not a Viking-layout volume, or the wrong folder. | Point at the folder that holds `volume.vikingxml`. |
| `Source has <n> section folders, volume.vikingxml expects <m>. The clone may still be copying.` | The copy is incomplete. | Wait for the copy; check it. |
| `Missing inventoried files:` followed by `Section <n> is missing <kind> mosaic` or `Unsupported stos family <name>` | A section has tiles but lacks a mosaic, or a `.stos` of a downsample the pipeline does not adopt. | Find the missing file in the original volume; a pair family the pipeline does not know needs the Nornir owner. |
| `Destination already exists: <path>` | A file is already at the target, from another source. | Look at both files before removing either. |
| `Skipping stos with unrecognized name: <name>` | A `.stos` whose name is not `<mapped>-<control>_<grid|brute>_<ds>.stos`. | It stays in the source; adopt it by hand only if it is needed. |
