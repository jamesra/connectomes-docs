---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/lockable.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/transformnode.py (IsValid: locked transforms, missing file unlocks)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/validation/transforms.py (LoadOrCleanExistingTransformForInputTransform)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (Skipping locked transform; manual offsets checksum)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (locked Stage kept on re-import)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (locked elements not cleaned; StageTimings write)"
  - "nornir:nornir-buildmanager aa2c797 (release 1.7.42) volumemanager/levelnode.py CleanIfInvalid, tilepyramidnode.py IsImportedSourceLevel, ReportInvalidImportedSourceLevel ('Not cleaning level ... of imported filter')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetMosaicLock, SetTransformLock, SetFilterLock)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (-no-delete)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/no_delete.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/container_storage.py (VolumeData.xml.backup.xml, atomic replace)"
  - "nornir:.cursor/skills/rescue-damaged-section/SKILL.md (Annotations first; install_rescue.py locks Translated and Grid; backup_section.sh)"
  - "nornir:.cursor/skills/repair-section-registration/SKILL.md (Pitfalls: two pipelines on one CIFS volume)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md"
  - "Viking:.cursor/rules/annotation-volume-geometry.mdc"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
---

# Keeping annotations safe while rebuilding

Why some Nornir rebuilds leave Viking's annotations exactly where they were drawn, why others would move the tissue
out from under them, and what protects them: locked mosaics, backups and one pipeline per volume.

## Annotations are pinned to the mosaic

Viking stores every annotation in its {term}`section`'s {term}`mosaic space`: pixels of that section's assembled
{term}`mosaic`. The copy in {term}`volume space` is a cache, recomputed from the mosaic shape through the section's
{term}`slice-to-volume transform` ([Mosaic space and volume space](annotation-data-model.md#mosaic-space-and-volume-space)).
Anderson et al. (2009) chose this so the registration between sections can be improved without losing any tracing.

So a rebuild is safe or not depending on which of the two it changes:

| What the rebuild changes | Examples | What happens to the annotations |
|---|---|---|
| Pixel values only | Contrast, blob filter, assembled overview images, Viking tiles rebuilt from the same mosaic | Nothing. Every outline stays on its tissue. |
| Section-to-section registration | {term}`TEMAlign`, a pair corrected in Pyre, a new {term}`leaf section` | The mosaic shapes stay as drawn and stay on their tissue in each section. Only the volume cache is out of date until **Update Volume Positions** is run. |
| Where the tiles sit in the section (the mosaic) | A new prune cutoff, a manual offset, re-run translate or grid refinement, a repaired mosaic | The tissue moves under the annotations. Every outline, synapse and link on that section now marks the wrong place until the annotations are moved with their tiles. |

The third row is the one to guard against. A cell traced across that section would jump onto a neighbour, and the
connections counted from it would be wrong.

## Nornir rebuilds a mosaic when its inputs change

Nornir records, for each output, a checksum of the inputs it was made from. When an input changes, the output is
cleaned and made again on the next run. For a mosaic that chain is `Stage` → `Prune` → `Translated` → `Grid`: a new
prune cutoff, a changed manual offset or different refinement settings rebuild `Translated` and `Grid`, and the
images and Viking tiles are then assembled from the new placement. On a volume nobody has annotated, that is what you
want. On an annotated one it silently moves the tissue.

The imported tiles themselves are never cleaned this way. Level 1 of an imported filter (`Quantized`, `Raw8`) cannot
be made again without the capture, so when it looks invalid Nornir keeps the files and logs
`Not cleaning level 1 of imported filter: ...` in the errors file. Coarser levels, and level 1 of `Leveled`, are
cleaned and rebuilt as usual.

## A locked mosaic is kept

A transform marked `Locked="1"` in {term}`VolumeData.xml` is treated as valid whatever its inputs say. Grid and
translate refinement log `Skipping locked transform <path>` and keep the file, and the pipeline does not clean it. A
re-import keeps a locked `Stage` placement too, and says so (`Stage transform is locked, keeping <path>`). Images
and tiles are still rebuilt *from* the locked mosaic, so contrast and tile fixes still reach the section.

- Lock or unlock: `nornir-build SetMosaicLock "$VOL" -Locked 1 -Sections 512 -Transforms "Grid|Translated_Prune"`.
  `SetTransformLock` does the same with a default of every transform. `SetFilterLock` keeps a filter's folder and
  contrast; the images inside it are still rebuilt when the mosaic they come from changes.
- `Prune` and `Mosaic` skip locked transforms, also a locked mosaic that has no `Compressed` mark (an adopted Viking
  volume's): see [Adopt an old Viking volume](../how-to/adopt-an-old-viking-volume.md).
- Installing a repaired mosaic with the rescue tools locks `Translated` and `Grid` as part of the install
  ([Replace a section's mosaic](../how-to/replace-a-section-mosaic.md)).
- The one exception: a locked transform whose file is missing from disk is unlocked and rebuilt, since there is
  nothing left to keep.

Lock the mosaics of every section that has annotations before you change prune cutoffs, offsets or refinement
settings for other sections. Unlock one only when you mean to rebuild it and move its annotations.

## Moving annotations with a rebuilt mosaic

When a section's mosaic has to change, the annotations are moved first-class, not approximated: each tile image is
the same in the old and new mosaic, only its position differs. So every vertex is taken through the old mosaic into
the tile it was drawn on, then through the new mosaic back to the section. The policy for every repaired mosaic is
annotations first: the move is dry-run and reviewed before the mosaic is installed, and the install refuses to run
without that report. The steps are in [Replace a section's mosaic](../how-to/replace-a-section-mosaic.md).

Two rules follow from moving by tile:

- **Move once.** Moving the same annotations twice moves them twice. A section whose locations all changed at once
  after an earlier mosaic change has probably been moved already.
- **Stop edits on the section while it is moved.** A location edited between the export and the move is left where
  it is, for a person to check.

## Backups

- Every save of a `VolumeData.xml` first keeps the previous file as `VolumeData.xml.backup.xml` beside it, and the
  new file replaces the old one in a single step, so a crash never leaves a half-written file. That is one step of
  undo for the metadata, not for images or mosaics.
- Before installing a mosaic, back up the section's channel folder: its `VolumeData.xml`, the `.mosaic` files and
  the images built from them. The old mosaic is also what you need to undo an annotation move.
- `nornir-build -no-delete <Pipeline> ...` runs a pipeline without deleting anything: every clean is logged as what
  would have been removed. It is not a dry run: the stages still run, against the outputs it kept. See
  [locks and no-delete](../reference/nornir-locks-and-no-delete.md).

## One pipeline per volume

Run one pipeline at a time on a volume, from one host. Each `VolumeData.xml` save is atomic, but saves are not locked
across processes: two pipelines that load the same file and save it both keep only the last writer's changes. On a
CIFS share the second pipeline can also fail with `BlockingIOError` (or log `write lock <path> still held by another
writer after <n> s`, a `WriteLockTimeout`) and still exit 0, so the failure is easy to miss.
Queue the runs instead (`--then` chains them in one process).

## Afterwards: refresh the volume positions

After any registration change, and after a mosaic install once the section is re-registered, the volume cache is
stale. Viking's **Annotation → Update Volume Positions…** (or VikingAU `update-positions`) recomputes it from the
mosaic shapes for the whole volume. It doesn't move annotations, so it is safe to run again; run it once, after the
last registration fix. Both the menu and VikingAU also repair a location whose type doesn't match its shape (for
example a circle stored as a line), which can change that location's type, width and mosaic shape.
