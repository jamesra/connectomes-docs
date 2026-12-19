---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (find_sections: highest version letter wins; ToMosaic: RemoveOutdatedFile idoc vs Stage.mosaic, RemoveStaleTilesFromOutputDir, previous Stage put back when the placement is the same)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (ParseMetadataFromFilename version letter; KeepPreviousStageMosaic; CleanCrushedFilterIfGainsChanged 'Tile gains changed')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pruneobj.py (Prune output removed on a changed InputTransformChecksum or prune data)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (GridTransform: 'Skipping mosaic grid refine; existing output matches input transform')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ImportIDoc ImportDir help: version letter marks a recapture; RemoveTransform)"
  - "nornir:nornir-buildmanager/scripts/TEMImport.sh, TEMBuild.sh, TEMAlign.sh"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (the tile remap needs the same tile images in both mosaics)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.43, 2026-12-08, CPU, MQTT off, on fresh copies of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 693-695 (4 tiles each), built with TEMImport, TEMBuild, TEMAlign. Recapture: section 697's capture put beside 695 as 695B; TEMImport -Sections 695 ('Tile gains changed', Quantized cleaned and crushed again, Stage.mosaic rewritten with the same bytes), TEMBuild (Prune remade byte for byte, 'Skipping mosaic grid refine', Translated_Prune and Grid kept); RemoveTransform -Sections 695 -Transform 'Translated_Prune|Grid' then TEMBuild (Translated_Prune offsets moved by up to 11.5 px); TEMAlign ('2 pair(s) to register', 'Input Images are Outdated', both slice-to-volume transforms changed). One tile replaced in place in section 693's folder: the same rebuild and the same kept Translated_Prune and Grid. 695B moved out and TEMImport -Sections 695 again: 'Tile gains changed', the original tiles back."
---

# Rebuild one section after replacing its tiles

Bring a {term}`section` back into a built volume after its tiles were captured again, so its images, its mosaic and
its registration all come from the new capture.

A section is captured again when its first capture was bad: out of focus, charged, a tile missing, the grid not flat.
The new tiles are new images of the tissue. Nornir notices the new pixels and rebuilds the section's images, but it
keeps the old tile placement (the `Translated_Prune` and `Grid` {term}`mosaic`s) when the new capture lists its tiles
at the same stage positions, which a repeat of the same montage does. Those placements were measured on the old
pixels, so the new tiles would be joined with the old capture's offsets: misjoined seams that cut through
membranes and synapses. Step 4 makes Nornir measure them again.

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL` and the capture folder in `CAPTURE`
  ([Run the build appliance](run-the-build-appliance.md), [Build a volume](build-a-volume.md)).
- No other pipeline running on the volume
  ([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md),
  "One pipeline per volume").
- **The section has no annotations**, or everyone agrees they will be redrawn. Check with
  [List a volume's untraced sections](list-a-volumes-untraced-sections.md), or page to the section in Viking.
  See {ref}`rebuild-tiles-annotations` before going on.
- A backup of the section ([Back up and restore one section](back-up-and-restore-a-section.md)), and the
  section's {term}`slice-to-volume transform` checksums, to see afterwards which sections moved:

  ```bash
  md5sum "$VOL"/TEM/SliceToVolume1/*.stos > "$VOL/../s2v-before.md5"
  ```

## 1. Put the new capture beside the old one

Copy the new capture into the capture folder as a new section folder named with the section number and a version
letter: `695B` for the first recapture of 695, `695C` for the next. Leave the old folder (`695`) where it is.

- The import takes the folder with the highest letter for each section number, so the volume follows the new
  capture and the old one stays as the archive copy and the way back.
- Don't copy the new tiles over the old ones in `695`: it works the same in Nornir, but the first capture is then
  gone, and so is the undo.

## 2. Import the section

```bash
TEMImport "$VOL" "$CAPTURE" -Sections 695 2>&1 | tee import-695.txt
grep -E 'SerialEM to Mosaic|Tile gains changed|Crushing section|not on disk' import-695.txt
```

The log lists both folders and imports the one with the higher letter. For a {term}`quantized` section it then finds
the new pixels through the tile gains and stores every tile again:

```text
Stage: SerialEM to Mosaic /storage4/Captures/MyVolume/695B/1.idoc
--- Tile gains changed (bf348750e4e7ccd1175748692be9d2f7 -> 81342a164e1896d1ec70aac838eaf38d): the section is crushed again
Crushing section 695: sigma 74.9 counts, step 187, offset 0, 8-bit codes
```

No `Tile gains changed` line means the import kept the old tiles: see Troubleshooting.

## 3. Build the section

```bash
TEMBuild "$VOL"
```

Only section 695 is rebuilt; the other sections are reused. To skip visiting every other section on a large volume,
run the steps for this section only ([Re-run one stage for one section](re-run-one-stage-for-one-section.md)).

## 4. Measure the tile placement again

Do this after a recapture or a replaced tile file. A re-quantization for changed gains only (the tile files are the same)
needs neither this step nor the check of the offsets file.

First open `$VOL/TEM/0695/TEM/Translated_Prune_ManualOffsets.csv`. Offsets in it were set by hand for the old
capture's tiles and are applied to the new ones: remove the rows that no longer apply, keep the header line.

Then remove the section's `Translated_Prune` and `Grid` mosaics and build again:

```bash
nornir-build RemoveTransform "$VOL" -Sections 695 -Transform 'Translated_Prune|Grid'
TEMBuild "$VOL"
```

`Mosaic` then translates and refines the new tiles from their own overlaps. In the rehearsal the kept placement
was off by up to 11.5 pixels against the one measured on the new tiles.

## 5. Check the new section

1. Read the section's row in the {term}`mosaic report` ([Read the mosaic report](read-the-mosaic-report.md)) and its
   Translate report ([Read the Translate report](read-the-translate-reports-needs-review-split-and-act-on-it.md)).
2. Compare it with the old build before you register it
   ([Compare two builds of one section side by side](compare-two-builds-of-one-section-side-by-side.md)): the
   tissue should match the old capture's, with the defect gone.
3. Check the tile gains ([Check tile brightness gains after import](check-tile-brightness-gains-after-import.md)).

## 6. Register it again

```bash
TEMAlign "$VOL" 2>&1 | tee align-695.txt
grep -E 'pair\(s\) to register|Input Images are Outdated|Outdated transform' align-695.txt
md5sum -c "$VOL/../s2v-before.md5" | grep -v ': OK$'
```

{term}`TEMAlign` registers the pairs the section is in again (`Input Images are Outdated`) and reuses the others. The
`md5sum` lines name every section whose placement in the volume changed: the recaptured one and each section
placed through it, seen from the {term}`center section`. Check the new pairs
([Find bad section pairs](find-bad-section-pairs.md)).

## 7. Publish and tell annotators

1. Publish the volume folder ([Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md)).
2. If step 6 listed sections that carry annotations, run **Update Volume Positions** once
   ([Update volume positions](update-volume-positions.md)).
3. Annotators have the old tiles cached: they clear them
   ([Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md)),
   and [hear about the change](tell-users-about-a-change.md).

## What Nornir rebuilds and what it keeps

| Output | After a recapture |
|---|---|
| The section's tiles (`Quantized`) | Stored again, when the tile gains changed. Pipeline checks never delete level 1 of an imported filter; only the import replaces it. |
| `Stage.mosaic` | Written again; when the tiles sit at the same stage positions the old bytes are put back, so it counts as unchanged. |
| `Prune` | Remade from the new tiles. |
| `Translated_Prune`, `Grid` | **Kept** when `Prune` came out the same: `Skipping mosaic grid refine; existing output matches input transform`. Step 4 rebuilds them. |
| Assembled images, Viking tiles | Remade from the new tiles. |
| The section's pairs, every slice-to-volume transform placed through it | Remade by `TEMAlign`. |
| Other sections' mosaics and images | Kept. |

A {ref}`locked <lock-what-a-transform-lock-does>` filter keeps its old tiles through the import, and a locked
mosaic is kept through step 4. Unlock them first if the section should take the new capture
([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)).

(rebuild-tiles-annotations)=

## If the section has annotations

Annotations are stored in the section's {term}`mosaic space`
([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)). After a
recapture each {term}`location` keeps its coordinates, which now point at whatever tissue the new capture put
there: a few pixels off for a repeat of the same montage, far off if the grid was put back rotated.

[Replace a section's mosaic](replace-a-section-mosaic.md) cannot move them: it carries each annotation with the tile
it was drawn on, which works only when the tile images are the same in both mosaics. Nothing moves annotations onto
new images of the tissue. So:

- Recapture a section before anyone traces it whenever you can. A section reported as damaged
  ([Report a bad section](report-a-bad-section.md)) usually has few annotations.
- Otherwise, list the section's locations first, and after step 7 have the annotators check and move or redraw
  them ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).

## Undo

1. Move the new folder (`695B`) out of the capture folder.
2. Run steps 2 to 6 again. The import takes `695` again (`Tile gains changed`, quantized again from the first
   capture's tiles), and step 4 measures the placement on those tiles.

Or restore the section's mosaics and images from the backup ([Back up and restore one section](back-up-and-restore-a-section.md));
the tiles still come back only through the import.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| The import logs no `Tile gains changed` and the old images are still shown | The section's `Quantized` filter is locked (`Locked filter keeps tiles made with other gains`), or the new folder was not taken (no version letter, or a lower one). | Unlock the filter, or name the folder with a higher letter (`ls "$CAPTURE" \| grep 695`). |
| `<n> of <m> tiles named by the idoc are not on disk in <folder> and will be skipped` | The new capture's `.idoc` lists tiles that were not copied. | Copy the missing tiles and import again; a section with holes misplaces its neighbours' registration. |
| Seams in the new section, with no Translate warning | Step 4 was skipped: the old capture's tile placement was kept. | Run step 4. |
| Sections beyond the recaptured one moved (step 6) | They are placed in the volume through it. | Expected; update volume positions (step 7). |
| Annotations on the section sit beside their tissue | The section was annotated before the recapture. | {ref}`rebuild-tiles-annotations` |
