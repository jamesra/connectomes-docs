---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMImport.sh, TEMBuild.sh, TEMAlign.sh (the three steps; TEMAlign runs AlignSections without -Center)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping: the first run's center section is saved in the StosMap and reused, 'Requested center section ... Replacing existing mappings' only when -Center changes it, 'Sections dropped from registration'; StosBruteAll: existing StosBrute files are kept, 'pair(s) to register'; SelectBestRegistrationChain: 'Removing <m> -> <c>: No longer considered a valid control section.'; SliceToVolumeFromRegistrationTreeNode: 'Outdated transform')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections -Center help: the first run center is saved in meta-data and re-used)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35, 2026-12-07, CPU, on a volume made from the Nornir tutorial capture with sections 694, 695 and 697 (copies of the two tutorial sections): TEMImport, TEMBuild, TEMAlign -stop-after CreateVikingXML#2; then section 698 added after the end, the same three commands; then section 696 added into the gap, the same three commands. md5 of every SliceToVolume1 .stos and the file times of every mosaic compared after each round."
  - "image:ghcr.io/jamesra/nornir:prod-1.7.41, 2026-12-07, CPU, MQTT off, operator walk on a fresh copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 691, 693-695 (4 tiles each): section 697 added after the end with steps 1-4 as written: '1 pair(s) to register', md5sum -c printed nothing"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.43, 2026-12-08, the same walk with 697 added after the end: '1 pair(s) to register', md5sum -c printed nothing; the re-import printed 'Select matched nothing ... Registered_TEM' once per built section (Pipelines.xml ImportIDoc TileGains iterate selects Transform[@Name='Stage'] in every channel), exit 0"
---

# Add newly captured sections to a volume

Import, build and register sections captured after a volume was built, and know which existing sections' placement
in the volume changes, so annotations can follow.

The three TEM scripts only add what is new. A section already in the volume keeps its tiles and its mosaic, and a
brute-force pair already registered is kept. What can change is the **chain**: each section is placed in the volume
through the pairs between it and the {term}`center section`. A section added after the first or last one hangs off
the end of the chain, and nothing else moves. A section added into a gap (a section that was missing and was
captured later) becomes a new link: every section on the far side of it, seen from the center, is placed through it
from then on, so their {term}`slice-to-volume transform`s change.

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL` and the capture folder in `CAPTURE`
  ([Run the build appliance](run-the-build-appliance.md), [Build a volume](build-a-volume.md)).
- The new sections' folders in the capture folder, each named by its section number, like the sections already
  there.
- No other pipeline running on the volume.
- If people annotate the volume: a backup ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)),
  and read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md).

## 1. Write down where the sections are now

List the sections already in the volume, and save a checksum of every section's slice-to-volume transform, so you can
tell afterwards which ones changed:

```bash
ls "$VOL/TEM"
md5sum "$VOL"/TEM/SliceToVolume1/*.stos > "$VOL/../s2v-before.md5"
```

## 2. Import and build the new sections

```bash
TEMImport "$VOL" "$CAPTURE"
TEMBuild "$VOL"
```

The import adds the sections it does not have and leaves the others alone; to import only some, add
`-Sections 698` ([Run the TEM scripts](run-the-tem-scripts.md), import options). {term}`TEMBuild` then builds the new
sections' mosaics, contrast and images. On the test volume, the existing sections' `Stage`, `Prune`, `Translated` and
`Grid` mosaics kept their file times through both rounds.

Read the new sections' {term}`mosaic report` before going on ([Read the mosaic report](read-the-mosaic-report.md)): a bad
section registered into the chain misplaces the sections beyond it.

## 3. Register them

```bash
TEMAlign "$VOL" 2>&1 | tee align-new-sections.txt
grep -E 'pair\(s\) to register|Removing .* No longer considered|Sections dropped' align-new-sections.txt
```

`AlignSections` reuses the center section saved by the first run, adds the new pairs, and registers only those. On
the test volume, adding 698 after the end:

```text
StosBruteAll: 1 pair(s) to register (in process)
```

Adding 696 into the gap between 695 and 697 registered two pairs (696 to 695, and 697 to 696), and the old pair left
the chain:

```text
StosBruteAll: 2 pair(s) to register (in process)
Removing 697 -> 695: No longer considered a valid control section.
```

Check the new pairs as for any build ([Find bad section pairs](find-bad-section-pairs.md)).

## 4. Find the sections that moved

```bash
md5sum -c "$VOL/../s2v-before.md5" | grep -v ': OK$'
```

Each line is a section whose placement in the volume changed; no output means none moved. New sections are not in
the list. On the test volume:

| Added | Chain after | Changed |
|---|---|---|
| 698, after the last section | 695 ← 694, 697; 697 ← 698 | none |
| 696, into the gap | 695 ← 694, 696; 696 ← 697; 697 ← 698 | 697 and 698 (the sections beyond 696) |

The log names the changed ones too: `697 -> 696 -> 695: Outdated transform 697-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos`.

## 5. Publish, and update the annotations' volume positions

1. Publish the volume folder ([Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md)).
   The VikingXML that {term}`TEMAlign` wrote lists the new sections.
2. If step 4 listed sections, run **Update Volume Positions** for those sections
   ([Update volume positions](update-volume-positions.md)). The annotations stay on their tissue in each section
   (they are stored in the section's mosaic); only their stored volume positions, used by exports and queries, are
   out of date until then.
3. If step 4 listed sections, annotators clear the old transforms from their caches
   ([Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Sections dropped from registration: no channel matching 'TEM' with a filter matching 'Blob': <n>` | `TEMBuild` did not finish for section `<n>`. | Run `TEMBuild "$VOL"` again and read its log ([Run the TEM scripts](run-the-tem-scripts.md)). |
| {term}`TEMImport` prints a block of `*` lines and `WARNING - PipelineManager - Select matched nothing; skipping the rest of this step. Pipeline ImportIDoc, step Iterate, Select TransformNode XPath Transform[@Name='Stage'], searched <volume>/TEM/<section>/Registered_TEM`, once per existing section | The `Registered_TEM` channels `TEMAlign` made have no `Stage` mosaic; the import's tile-gain check skips them. Exit 0. | Nothing. |
| `0 pair(s) to register` and the new section is not in the VikingXML | The section was not imported (wrong folder name, or left out by `-Sections`). | `ls "$VOL/TEM"`; import it. |
| `Requested center section <a> has changed from current value of <b>.  Replacing existing mappings.` | `AlignSections` was run with a `-Center` different from the saved one. Every section's chain is rebuilt, and the whole volume moves. | Run with the saved center, or none. Find it with `nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap` (`Center Section:`). |
| Sections beyond a gap moved, and you did not want them to | A section was added into the gap (step 4). | Keep them: [Roll back a whole volume](back-up-and-roll-back-a-volume.md), and add the section later, or accept the new chain and update positions (step 5). |
| A hand-corrected pair across the gap (`<group>/Manual/`) is no longer used | The chain no longer contains that pair. | Correct the new pairs instead ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)). |
