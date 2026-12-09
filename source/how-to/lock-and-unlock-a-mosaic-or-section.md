---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetMosaicLock, SetTransformLock, SetFilterLock, SetPruneCutoff)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (SetLocked)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/transformnode.py (IsValid: locked transforms)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (Skipping locked transform)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (filter Locked / Unlocked cell)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.32 (sha256:244b2f01060e), run on copies of the Nornir tutorial volume"
---

# Lock and unlock a mosaic or section by hand

Lock a section's mosaics before you change a build setting, so that the tissue under its annotations stays where it
is, and unlock one when you mean to rebuild it.

Viking stores each annotation in the pixels of its section's {term}`mosaic`. If Nornir rebuilds that mosaic (a new
prune cutoff, a manual offset, different refinement settings), the tiles can land in new places and every outline,
synapse and link on the section then marks the wrong tissue. A {term}`lock <locked>` makes Nornir keep the mosaic
whatever its inputs say. Why this matters and what else protects annotations:
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md). Every lock
pipeline, flag and message: [Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md).

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- No pipeline is running on the volume: the lock pipelines save the same {term}`VolumeData.xml` files a build does.
- For a section you are about to change, a backup: [Back up and restore one section](back-up-and-restore-a-section.md).

## 1. See what is locked

```bash
grep -r --include=VolumeData.xml -o -E '<(Transform|Filter) [^>]*Locked="1"[^>]*>' "$VOL/TEM" \
  | sed -E 's#^.*/TEM/([0-9]+)/.*<(Transform|Filter) .* Name="([^"]*)".*#\1 \2 \3#' | sort -u
```

Each line is a section, then what is locked:

```text
0695 Transform Grid
0695 Transform Translated_Prune
0696 Filter Leveled
```

No output means nothing is locked. A section's mosaics are `Stage`, `Prune`, `Translated_Prune` and `Grid`; `Grid`
is the one Viking's images are assembled from. The [mosaic report](read-the-mosaic-report.md) shows each filter as
`Locked` or `Unlocked` under its image.

## 2. Lock the mosaics

Lock `Translated_Prune` and `Grid` of every section that has annotations:

```bash
nornir-build SetMosaicLock "$VOL" -Locked 1 -Sections 1-9999 -Transforms "Grid|Translated_Prune"
```

- A range past the last section is fine; sections that do not exist are skipped. For one section: `-Sections 512`.
- `-Transforms` is a regular expression matched against the whole name: `Grid` matches `Grid` only, not a trial
  named `GridTrial`; `Translated.*` matches `Translated_Prune`.
- Lock **before** you change a setting. Run step 1 again to check.
- `SetMosaicLock` locks whatever is there, without validating it. So does
  `nornir-build SetTransformLock "$VOL" -Locked 1 -Sections 512 -Transform "Grid|Translated_Prune"`.

## 3. Lock the filters too, to keep the contrast

A mosaic lock keeps where the tiles are. It does not keep the contrast: images and tiles are still rebuilt from
the locked mosaic when their own inputs change. To keep a section's contrast as well:

```bash
nornir-build SetFilterLock "$VOL" -Locked 1 -Sections 512 -Filters Leveled
```

`SetPruneCutoff` unlocks every filter of the section it changes, so lock filters again after it.

## 4. Make the change and build

Change what you meant to change (for example
[the prune cutoff of other sections](change-contrast-or-prune-cutoff.md)), then build:

```bash
TEMBuild "$VOL"
```

For each locked mosaic the log has one line, and the file is kept:

```text
Skipping locked transform /storage4/Volumes/MyVolume/TEM/0512/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic
```

On the tutorial volume, a new prune cutoff on a locked section left its `Translated_Prune` and `Grid` files byte for
byte the same.

## 5. Unlock a section to rebuild it

Unlock only the section you mean to rebuild:

```bash
nornir-build SetMosaicLock "$VOL" -Locked 0 -Sections 512 -Transforms "Grid|Translated_Prune"
nornir-build SetFilterLock "$VOL" -Locked 0 -Sections 512
```

The next {term}`TEMBuild` cleans and rebuilds that section's `Translated_Prune`, `Grid` and its tiles if their inputs
changed (`Cleaning <path>` in the log). If the section has annotations, they now sit on the old tile positions: move
them with the new mosaic, as in [Replace a section's mosaic](replace-a-section-mosaic.md), before anyone traces on
it.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| Step 1 lists nothing after step 2 | `-Sections` or `-Transforms` matched nothing, or the volume path is wrong. | Check the section numbers (`ls "$VOL/TEM"`) and the names in step 1's list. |
| `Skipping locked transform <path>` on a section you changed | The mosaic is locked, so your change did not reach it. | Expected for an annotated section. To rebuild it, step 5. |
| `Could not delete resource with locked flag set: <path>` | A stage wanted to replace a locked mosaic or filter; it was kept. | Expected. |
| A section's contrast went back to the default after `SetPruneCutoff` | `SetPruneCutoff` unlocked its filters. | Lock the filter again (step 3) and rebuild. |
| A locked mosaic was rebuilt | Its file was missing from disk, which unlocks it. | Restore the section from its backup ([Back up and restore one section](back-up-and-restore-a-section.md)). |
| `write lock <path> still held by another writer after <n> s` (`WriteLockTimeout`), or `BlockingIOError` on a CIFS share | Another pipeline is running on the volume. | Wait for it to end; run the lock again ([Nornir build messages](../reference/nornir-build-messages.md)). |
