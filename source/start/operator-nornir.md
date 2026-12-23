---
page-kind: landing
---

# Start here: build volumes with Nornir

Start here if you turn microscope {term}`tiles <tile>` into an aligned {term}`volume` with Nornir. To run the servers that publish a
volume, ask the person who runs your server. An unfamiliar word ({term}`mosaic`, {term}`StosMap`,
{term}`center section`, {term}`VikingXML`) is in the [Glossary](../reference/glossary.md).

## Read these first

In this order; the rest of the page is a catalogue to come back to.

1. [What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md): the {term}`pipeline` from tiles
   to volume, and what each step does to the tissue images.
2. [Run the build appliance](../how-to/run-the-build-appliance.md): build in the {term}`build appliance` container.
3. [Build a volume](../how-to/build-a-volume.md): run a build from tiles to volume.
4. [Read a Nornir build log](../how-to/read-a-nornir-build-log.md): where the log files are, what the lines mean,
   and how to find a crash.
5. [Check a finished volume before publishing it](../how-to/check-a-finished-volume-before-publishing-it.md): the
   checks, in order, from the last {term}`TEMAlign` to annotators opening it.

## Set up and run a build

- [Nornir](../explanation/nornir.md): what it is and which packages it has.
- [Run the TEM scripts](../how-to/run-the-tem-scripts.md): {term}`TEMImport`, {term}`TEMBuild` and `TEMAlign`, and what to do
  when one stops. The scripts are templates:
  [adapt a copy to your capture platform](../how-to/run-the-tem-scripts.md#tem-scripts-adapt).
- [Watch builds on the dashboard](../how-to/watch-builds-on-the-dashboard.md): follow progress.
- [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md): where each build output
  lands, once you have one to look at.
- [Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md): what a build needs.

Checking registrations in {term}`Pyre` or developing Nornir instead:
[Get started with Nornir](../how-to/get-started-with-nornir.md) has the installs for those roles.

## Follow a build and recover from a stop

- [Nornir build log messages](../reference/nornir-build-messages.md): what each log message means.
- [Read the errors file: which ERROR lines are expected](../how-to/read-the-errors-file-which-error-lines-are-expected.md):
  sort each line of a run's errors files into expected or fault.
- [Resume a build that was killed](../how-to/resume-a-build-that-was-killed.md):
  check nothing runs, find why, leftovers, re-run, check the tile sets.
- [Find the slow stage of a build from its timing logs](../how-to/find-the-slow-stage-of-a-build-from-its-timing-logs.md):
  Timing.txt and StageTimings.json, per stage and per section or pair.
- [Re-run one stage for one section](../how-to/re-run-one-stage-for-one-section.md):
  rebuild one section's mosaic and images with -Sections, without the whole TEMBuild.
- [Free disk space inside a volume](../how-to/free-disk-space-inside-a-volume.md): which folders can go, which come back
  on the next run, and which Viking and re-runs need.

## Add sections and export images

- [Add newly captured sections to a volume](../how-to/add-newly-captured-sections-to-a-volume.md): import, build
  and {term}`register <registration>` them, and find which sections moved.
- [Rebuild one section after replacing its tiles](../how-to/rebuild-one-section-after-replacing-its-tiles.md): take
  a recaptured section into a built volume, re-measure its tile placement, and find which sections moved.
- [Verify the raw capture against the imported tiles before archiving it](../how-to/verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md):
  tile counts per section, then an md5-checked archive copy.
- [Build light-microscopy (CMP) channels and register them into a TEM volume](../how-to/build-cmp-channels-and-register-them-into-a-tem-volume.md):
  import, {term}`mosaic`, hand {term}`registration` in Pyre, volume {term}`transforms <transform>`, overlay in Viking.
- [Export the registered sections as an image stack](../how-to/export-the-registered-sections-as-an-image-stack.md):
  aligned images finer than {term}`downsample` 32, for Fiji and figures.

## A new microscope or build host

- [Import from DM4, MRC or a plain image folder](../how-to/import-from-dm4-mrc-or-a-plain-image-folder.md):
  ImportMRC, ImportDM4 and ImportImages ({term}`MRC` stacks, DM4 files or plain images), what each does to the images, and the checks after import.
- [Choose -CrushK and -CropTo for a new microscope](../how-to/choose-crushk-and-cropto-for-a-new-microscope.md):
  measure the noise ({term}`quantized` tiles are reduced to 8 bits) and the frame border on one stack before the first import.
- [Choose -DefaultThreshold from the prune scores of quantized tiles](../how-to/choose-defaultthreshold-from-the-prune-scores-of-crushed-tiles.md):
  measure one section's {term}`prune` scores and set the cutoff before the first build.
- [Verify an MRC capture against its imported tiles before archiving it](../how-to/verify-an-mrc-capture-against-its-imported-tiles-before-archiving-it.md):
  frames, pixel size and crop from each stack's header, then an md5-checked archive copy.
- [Keep import caches off an archived capture](../how-to/keep-import-caches-off-an-archived-capture.md):
  NORNIR_IMPORT_CACHE_PATH, one cache folder per capture.
- [Size a build host's memory and concurrency](../how-to/size-a-build-hosts-memory-and-concurrency.md): peak
  memory per worker of Assemble, AssembleTiles, brute force and refine, and MAX_PYTHON_THREADS.
- [Measure refine memory on one full-size section pair](../how-to/measure-refine-memory-on-one-full-size-section-pair.md):
  the memory TEMAlign's refine needs for your largest sections.

## When a section's tiles look wrong

- [Read the mosaic report and decide what to fix](../how-to/read-the-mosaic-report.md): the {term}`mosaic report`, which rates how
  well each section's tiles joined.
- [Compare two builds of one section side by side](../how-to/compare-two-builds-of-one-section-side-by-side.md):
  one frame, how far each tile moved, a diff image of the seams.
- [Read the Translate report's needs-review split and act on it](../how-to/read-the-translate-reports-needs-review-split-and-act-on-it.md):
  what each review reason in the {term}`Translate report` means, misplaced block or not, and the fix.
- [Fix a section's tile placement with manual offsets](../how-to/fix-tile-placement-with-manual-offsets.md): when
  the Translate report shows tiles placed wrongly.
- [Read and tune Grid refine results](../how-to/read-and-tune-grid-refine-results.md):
  {term}`Grid <grid>` refine corrects local distortion; read its log line, check seams, try settings in a trial mosaic.
- [Change the contrast or prune cutoff for a few sections](../how-to/change-contrast-or-prune-cutoff.md): redo
  the brightness range or the tile pruning for the sections that need it.
- [Check tile brightness gains after import](../how-to/check-tile-brightness-gains-after-import.md):
  CrushGainFirst, the gain log line, per-tile gains, and what "Tile gains changed" means.
- [Compute code histograms for older quantized volumes](https://github.com/jamesra/nornir/blob/dev/guides/how-to/compute-code-histograms-for-older-crushed-volumes.md):
  add the histogram and display range to volumes imported before Nornir kept them.
- [Repair a missing or damaged pyramid tile](../how-to/repair-a-missing-or-damaged-pyramid-tile.md): find a short or
  unreadable {term}`tile pyramid` level and rebuild it.

## When a whole section is damaged or missing

- [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md): keep each {term}`damaged section` out of
  the chain.
- [Find damaged sections from the difference-image means](../how-to/find-damaged-sections-from-the-difference-image-means.md):
  rank every pair before marking.
- [Choose a registration layout for a series with many damaged sections](../how-to/choose-a-registration-layout-for-a-series-with-many-damaged-sections.md):
  make {term}`leaf sections <leaf section>`, -NumAdjacentSections 2 or StosMap edits, and the checks after each.
- [Replace a section's mosaic on an annotated volume](../how-to/replace-a-section-mosaic.md): move annotations
  with a new mosaic.

## Understand the transforms

- [Alignment theory](../explanation/alignment-theory.md): why the order matters.
- [SliceToVolume1 and SliceToVolumeLinear1](../explanation/slicetovolume1-and-slicetovolumelinear1.md): what
  {term}`LinearizeVolume` changes and which one Viking opens with.
- [Find which StosMap and StosGroup a published VikingXML was made from](../how-to/find-which-stosmap-and-stosgroup-a-published-vikingxml-was-made-from.md):
  the map, the groups, and whether the published file still matches them.
- [Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md): what follows from
  rebuilding or reordering a group.
- [What LinearizeVolume's settings do](../explanation/linearizevolume-settings.md): what each option changes,
  measured.
- [What CreateVikingXML writes and when it rewrites the VikingXML and group zips](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md):
  why a changed registration may not reach Viking.
- [How About.xml works](../explanation/how-about-xml-works.md): keep VolumeToEndpoint, hotkeys and the web address
  through rebuilds.
- [How StosMaps pick the pairs each VikingXML lists](../explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md):
  {term}`FinalStosMap` vs SliceToVolume.

## Find the bad pair

- [Check a published volume before telling annotators it changed](../how-to/check-a-published-volume-before-telling-annotators-it-changed.md):
  the checks, in order, after a change to a volume annotators already use.
- [Read the volume report for registration faults](../how-to/read-the-volume-report-for-registration-faults.md): the
  registered column across the series, what each fault looks like, and which page fixes it.
- [Find bad section pairs](../how-to/find-bad-section-pairs.md): scores, overlays and the {term}`volume report`.
- [Score every pair with ScoreStosGroupQuality](../how-to/score-every-pair-with-scorestosgroupquality.md): rank the pairs
  of a group by {term}`ZNCC`, and read the scores.
- [Read the stos warp-metric heat maps](../how-to/read-the-stos-warp-metric-heat-maps.md): see where a pair's {term}`warp metric` bends
  the tissue.
- [Find and fix a gap in the registration chain](../how-to/find-and-fix-a-gap-in-the-registration-chain.md): two roots
  in the SliceToVolume map, and the repair.
- [Check a volume's registration chain for skipped sections](../how-to/check-a-volumes-registration-chain-for-skipped-sections.md):
  {term}`control sections <control section>`, sections registered past a neighbour, missing sections; read-only, works on a published volume.
- [Compare two builds of a whole volume](../how-to/compare-two-builds-of-a-whole-volume.md):
  how far each section moved between two builds, before you publish the new one.
- [Find the sections a failed brute-force registration skipped, and decide: re-register or make a leaf section](../how-to/find-the-sections-a-failed-brute-force-registration-skipped.md):
  read the {term}`brute-force registration` log and list them.
- [Fix sections with the wrong pixel size with -PixelSpacingOverrides](../how-to/fix-sections-with-the-wrong-pixel-size.md): when the capture
  recorded the wrong size and brute force cannot find the scale.
- [Run brute-force registration on GPU workers](../how-to/run-brute-force-registration-on-gpu-workers.md): set
  -GpuWorkers, and read the out-of-memory retry lines.

## Fix a pair in Pyre or by settings

- [Correct a registration in Pyre](../how-to/correct-a-registration-in-pyre.md): fix a pair of sections that
  registered wrongly.
- [Review every pair of a group in Pyre](../how-to/review-every-pair-of-a-group-in-pyre.md): step through a group's
  pairs and note the ones to fix.
- [Score a hand fix against the automatic pair](../how-to/score-a-hand-fix-against-the-automatic-pair.md): decide
  which registration the volume keeps.
- [Protect a slice-to-slice pair](../how-to/protect-a-slice-to-slice-pair.md): keep a good pair's {term}`slice-to-slice transform` through later
  TEMAlign runs.
- [Edit a StosMap](../how-to/edit-a-stosmap.md): change which neighbour a section registers to, and which runs keep
  the edit.
- [Register across a damaged section with -NumAdjacentSections 2](../how-to/register-across-a-damaged-section-with-numadjacentsections-2.md):
  let Nornir pick the neighbour or the section beyond it.
- [Narrow the brute-force search with -AngleRange and -NoFlipCheck](../how-to/narrow-the-brute-force-search-with-anglerange-and-noflipcheck.md):
  when each is safe, and why "" is not "all angles".
- [Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md): refine into a trial
  group, score, adopt.
- [Re-register a CMP section after a TEM re-registration](../how-to/re-register-a-cmp-section-after-a-tem-re-registration.md):
  put light-microscopy sections back into FinalStosMap and check they follow their TEM neighbour.

## Choose or move the center section

- [Choose or change the center section](../how-to/choose-or-change-the-center-section.md): what moving it does to
  every transform, and to an annotated volume.
- [Move the center section back](../how-to/move-the-center-section-back.md): what is reused, what goes stale, and
  the center's own volume images.
- [Clean up stale SliceToVolume files after a center change](../how-to/clean-up-stale-slicetovolume-files-after-a-center-change.md):
  for volumes that still hold the old center's transforms.

## Carry a registration change to annotators

- [Build a trial slice-to-volume and compare it in Viking](../how-to/build-a-trial-slice-to-volume-and-compare-it-in-viking.md):
  see a trial registration through the whole stack before adopting it.
- [Update volume positions](../how-to/update-volume-positions.md): after registration work.
- [Check that an annotated volume's positions are all in one frame](../how-to/check-that-an-annotated-volumes-positions-are-in-one-frame.md):
  find locations whose stored volume position is in an older frame.
- [Rebuild SliceToVolume1 on an annotated volume](../how-to/rebuild-slicetovolume1-on-an-annotated-volume.md):
  registration, correction set, positions, check, in that order.
- [Refresh volume positions headless with VikingAU](../how-to/refresh-volume-positions-headless-with-vikingau.md):
  the same refresh from the command line with {term}`VikingAU`, with the frame check as the test.
- [Roll back a SliceToVolume1 rebuild after positions were refreshed](../how-to/roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md):
  restore, clear cached transforms, refresh, check.
- [Empty the section-correction service's transform cache and force a rebuild](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/empty-the-section-correction-services-transform-cache.md):
  after older {term}`.stos` files were restored.
- [Check that a restored registration reached the server](../how-to/check-that-a-restored-registration-reached-the-server.md):
  what Viking, VikingAU and the correction service will load.
- [Remove a correction set no context uses](https://github.com/jamesra/Viking/blob/dev/guides/how-to/remove-a-correction-set-no-context-uses.md): drop a stale {term}`correction set`
  such as RC1's grid16.
- [Check that annotators' Viking caches match the server after a registration change](../how-to/check-annotators-viking-caches-after-a-registration-change.md):
  what each annotator does.
- [Re-publish one StosGroup after hand edits without re-running TEMAlign](../how-to/re-publish-one-stosgroup-after-hand-edits.md):
  CreateVikingXML alone, then check the zip.
- [Check that a published StosGroup zip matches the group's .stos files](../how-to/check-that-a-published-stosgroup-zip-matches-the-groups-stos-files.md):
  size and CRC32 of every member against the group folder, and missing or extra members.

## Rebuild an annotated volume safely

- [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md): read
  this first.
- [Back up and restore one section](../how-to/back-up-and-restore-a-section.md): before a risky change.
- [Back up and roll back a whole volume's metadata](../how-to/back-up-and-roll-back-a-volume.md): before a big rebuild.
- [Lock and unlock a mosaic or section by hand](../how-to/lock-and-unlock-a-mosaic-or-section.md): before changing
  settings on an annotated volume.
- [Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md): protect outputs from a re-run.
- [Remove or re-run one transform or StosGroup](../how-to/remove-or-re-run-a-transform-or-stosgroup.md): rebuild one
  mosaic, pair or group.
- [Re-run a build after a change](../how-to/re-run-a-build-after-a-change.md): change one input and let Nornir rebuild what depends on it.
- [Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md): VikingXML,
  Identity Registration, correction set, volume positions and export, in order.
- [Rename sections and volumes in the VikingXML](../how-to/rename-sections-and-volumes-in-the-vikingxml.md): the
  names Viking shows, kept by later exports.
- [Repair a volume's VolumeData.xml](../how-to/repair-a-volumes-volumedata-xml.md): repair the {term}`VolumeData.xml` file with RepairXML, RecoverLinks, Cleanup,
  RenameFilter.
- [Adopt an old Viking-layout volume into Nornir](../how-to/adopt-an-old-viking-volume.md): bring a volume made before Nornir's
  VolumeData.xml under Nornir.

## Move a volume

- [Copy or move a volume safely](../how-to/copy-or-move-a-volume.md): keep file times so nothing rebuilds.
- [Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md): a new image address, and
  Identity's mirrors.
  the network share ({term}`NAS`) a build host reads from moves or changes its encryption.
- [Publish a volume folder to the web server](../how-to/publish-a-volume-folder-to-the-web-server.md): copy with times
  kept, then check what is served.
- [Serve a volume over HTTPS with the headers Viking and the segmentation server need](../how-to/serve-a-volume-over-https-for-viking-and-the-segmentation-server.md):
  the nginx configuration, tested.
- [Get and renew a certificate for an nginx volume server](../how-to/get-and-renew-a-certificate-for-an-nginx-volume-server.md):
  viking-certs on a proxy host or on its own.

## Look it up

- [Nornir reference](https://nornir.github.io/): pipelines, packages and settings.
- [nornir-build utility commands](../reference/nornir-build-utility-commands.md): small list, report and repair
  commands, and what each changes.
- [TEMImport, TEMBuild and TEMAlign step names](../reference/tem-script-step-names.md): every `-start-at` and
  `-stop-after` name, and what each step reads and writes.
- [VikingAU commands and options](../reference/vikingau-commands-and-options.md): every verb, option, log line and
  exit code.
