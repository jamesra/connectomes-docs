---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at 29ceea6 (_raise_if_every_pose_ambiguous)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.35 (d9b1d7c; unchanged at c545ce1): CreateOrUpdateSectionToSectionMapping ('Sections dropped from registration: no channel matching ...'); _stos_brute_pairs ('StosBrute could not prepare pair', 'StosBrute failed for pair', a failed pair stops new submissions, finished pairs are saved, then StosBrutePairError; 'ambiguous pose (weight ... < 3.0)'); prepare_filter_to_filter_brute_registration (a pair whose image cannot be made is skipped without an error); SelectBestRegistrationChain (works only on the mapped sections of PotentialRegistrationChain; 'No control section candidates found', 'No SectionMapping data found', 'Winning transform is none'); BuildSliceToVolumeTransforms ('SliceToVolume stopped before writing')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py (StosBrutePairError; STOS_BRUTE_AMBIGUOUS_WEIGHT = 3.0)"
  - "nornir:nornir-buildmanager at release 1.7.36 (umbrella b2575db; messages from the code, not re-run): a4ea0da 'StosBrute skips ...' and 'N of M pair(s) skipped'; 7ed250d image size check (more than 3 px off); d86e56e ListGroupSectionMappings 'MISSING FILE'; 4a5c6b8 SelectBestRegistrationChain 'Removed <n> <map> row(s) whose mapped section is no longer mapped in <input map>'"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections: CreateOrUpdateSectionToSectionMapping, then StosBruteAll into StosBrute<downsample>)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (set -e; AlignSections -Filters Blob -Downsample 64 -Channels TEM; SelectBestRegistrationChain -InputStosMap PotentialRegistrationChain -OutputStosMap FinalStosMap)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-06, on copies only: the Nornir tutorial capture copied to four sections (694 = 696, 697 = 695; TEMImport, TEMBuild, TEMAlign), then on fresh copies with pair 697 -> 696 removed: section 697's 64 mask replaced by a folder (StosBrute failed, exit 1; put back, the next TEMAlign registered it); 697's Leveled and Blob folders removed (Sections dropped, SliceToVolume stopped, exit 1; TEMBuild then TEMAlign repaired it); 697's Blob image made black (weight 0.000 at angle 0, kept in the chain, exit 0); 696's Blob image made black, then 696 marked damaged. A corrupt (unreadable) Blob image and a black mask were rebuilt or ignored without a message. The check script also ran on a copy of nornir-tutorial-1735/volume"
---

# Find the sections a failed brute-force registration skipped, and decide: re-register or make a leaf section

After `AlignSections` fails or warns, find every section that has no usable section-to-section registration, and
decide for each one whether to register it again or make it a {term}`leaf section`.

`AlignSections` (step 2 of {term}`TEMAlign`) finds a rough rotation and shift between each section and its neighbour
toward the center, by brute force on small `Blob` images. Every later step starts from that guess. A section with no
result, or a wrong one, is placed wrongly in the volume, or not at all, and every section beyond it in the chain
moves with it: a neurite traced across that section lands on the wrong cell.

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- No other pipeline running on the volume.
- The console output of the run (the `tee` file) and the volume's `logs` folder
  ([Read a Nornir build log](read-a-nornir-build-log.md)).

## 1. Read how AlignSections ended

Search the run's output for these lines:

```bash
grep -nE -e 'StosBrute (failed|could not|skips)|pair\(s\) skipped|StosBrutePairError|Sections dropped' \
  -e 'ambiguous pose|No control section|No SectionMapping|Winning transform is none' \
  -e 'stopped before writing|Removed [0-9]+ FinalStosMap' <tee file> | cut -c1-300
```

| Line | What happened | Which sections |
|---|---|---|
| `StosBrute failed for pair 697-696_ctrl-TEM_Blob_map-TEM_Blob.stos: Unable to load image: .../0697/TEM/Mask/Images/064/0697_TEM_Mask.png`, then `StosBrutePairError: StosBrute failed for 1 pair(s): ... 0 pair(s) completed and were saved.` | A pair could not be computed. `TEMAlign` stops with exit 1. Pairs already running finish and are saved; pairs not yet started are not, so they are missing too. | The pairs named, and any not yet computed: step 2 lists them. |
| `StosBrute could not prepare pair <file>: <reason>` | The pair's inputs could not be read or made, often `no Assemble mask`. Same stop as above. | The pair named, and the pairs after it. |
| `StosBrute skips <mapped> -> <control> (<filter> -> <filter>): <reason>`, and at the end `<n> of <m> pair(s) skipped` | An input image could not be made, or (reason `... is <w>x<h> pixels, but downsample 64 of the assembled image ... is <w>x<h>: the image was rescaled or replaced outside the pipeline`) it is not the size the section's assembled image gives. The pair is skipped and the others go on; if every pair is skipped the run stops. Nornir 1.7.35 and earlier skip a pair whose image cannot be made without naming it, and register a rescaled image. | The pairs named. |
| `Sections dropped from registration: no channel matching 'TEM' with a filter matching 'Blob': 697` | The section has no `Blob` images, usually because it has no `Leveled` images. It is left out of the candidate pairs without an error, and the run goes on. | The sections listed. |
| `StosBrute <pair>: ambiguous pose (weight 2.93 < 3.0); ...` | A result was saved, but no pose clearly beat the others. Not a skip: the pair is in the chain and may be wrong. | The pair named. |
| `ambiguous pose (weight 0.00 < 3.0)` and, earlier, `angle 0.00, offset (0.0x, 0.0y)` | The search found nothing at all: one image is blank or the two share no tissue. The pair is kept, unrotated. | The pair named. |
| `<n> -> ? No control section candidates found`, `<n> -> ? No SectionMapping data found`, `Winning transform is none, section #<n>` | `SelectBestRegistrationChain` found no result for section `<n>`, and left it out of {term}`FinalStosMap`. | Section `<n>`. |
| `SliceToVolume stopped before writing: 1 pair(s) of StosMap 'FinalStosMap' have no transform in Grid16 ...` and `697 -> 696: no transform; 1 section(s) depend on it: [697]` | A later step found the hole: the chain needs a pair that was never registered. | The pair named, and the sections that depend on it. |

`log-<session>-Errors.txt` in `$VOL/logs` has the `StosBrute failed` lines but not the `StosBrutePairError` summary;
that is in the console output.

## 2. List the sections without a result

The log names what failed in this run. This check reads the volume itself, so it also finds pairs skipped in
earlier runs and pairs skipped without a message. It lists every candidate pair whose brute-force file is missing,
and every section that is in no candidate pair at all:

```bash
cd "$(mktemp -d)"
nornir-build ListStosMap "$VOL" -Block TEM -Name PotentialRegistrationChain 2>/dev/null |
  awk '/^[0-9]+ +[0-9]/ {c = $1; $1 = ""; n = split($0, m, /[ ,]+/); for (i = 1; i <= n; i++) if (m[i] != "") print m[i], c}' > wanted
echo "Candidate pairs with no brute-force result:"
while read -r m c; do
  [ -f "$VOL/TEM/StosBrute64/$m-${c}_ctrl-TEM_Blob_map-TEM_Blob.stos" ] || echo "  $m -> $c"
done < wanted
echo "Sections in no candidate pair:"
ls "$VOL/TEM" | grep -E '^[0-9]+$' | sed 's/^0*//' | sort > all
{ cut -d' ' -f1 wanted; cut -d' ' -f2 wanted; } | sort -u > paired
comm -23 all paired | sed 's/^/  /'
```

It checks the files, not `ListGroupSectionMappings`: that command lists the metadata entry of a pair whose file is
gone (it adds `MISSING FILE <path>` to such a row). On the test volume after the failed mask
(first row of step 1):

```text
Candidate pairs with no brute-force result:
  697 -> 696
Sections in no candidate pair:
```

After the missing `Leveled` images (third row):

```text
Candidate pairs with no brute-force result:
Sections in no candidate pair:
  697
```

On a whole volume both lists are empty. Leaf sections still appear in candidate pairs, as mapped sections.

## 3. Look at each section, then decide

For each section from step 2, and each pair with a weight below 3, open the section in the {term}`mosaic report`
([Read the mosaic report](read-the-mosaic-report.md)) and the pair's overlay (`overlay_<pair>.png` in
`$VOL/TEM/StosBrute64`, [Find bad section pairs](find-bad-section-pairs.md)). Then:

| What you find | Do |
|---|---|
| The log names a file that cannot be read (`Unable to load image`, `no Assemble mask`), or the run was interrupted (out of memory, a killed container) | **Register again** (step 4, first row). Nothing is wrong with the tissue. |
| `Sections dropped ...`: the section has no `Leveled` images | **Build its images, then register** (step 4, second row). |
| The section's images are fine, but the overlay with this neighbour is wrong and the weight is low | **Register to another neighbour**, or fix the pair by hand: [Edit a StosMap](edit-a-stosmap.md), step 3, or [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| The section is torn, folded, stained, or mostly without tissue (weight near 0) | **Make it a leaf section** (step 5), then fix its own pair in Pyre if its overlay is wrong. Tell annotators: [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md). |
| The section is blank (no tissue at all) | Make it a leaf section (step 5). It still gets a pair, at no rotation; annotators step over it. |

Making a section a leaf section does not remove it from the volume: it is still registered to its neighbour, but no other
section is registered *to* it, so a bad section no longer bends the chain beyond it
([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)).

## 4. Register again

| Cause | Run |
|---|---|
| A file could not be read, or the run stopped | Fix or remove the file the log names, then `TEMAlign "$VOL"`. Pairs already saved are reused; only the missing ones are computed. |
| No `Leveled` images | `TEMBuild "$VOL"`, then `TEMAlign "$VOL"`. |

On the test volume both ran to the end with exit 0, and the check from step 2 then printed empty lists:

```text
Candidate pairs with no brute-force result:
Sections in no candidate pair:
```

Both logged `StosBrute 697-696_ctrl-TEM_Blob_map-TEM_Blob.stos: ambiguous pose (weight 2.93 < 3.0)`: a result now
exists, but look at its overlay (step 3) before trusting it.

To register one pair without a full run: `nornir-build StosBrutePair "$VOL" -Control 696 -Mapped 697 -Downsample 64 -Filters Blob`
([Handle damaged and missing sections](handle-damaged-and-missing-sections.md#re-register-after-mosaic)), then
`TEMAlign "$VOL" -start-at AssembleStosOverlays#1`.

## 5. Make a section a leaf section

The command is named after damage, but it adds the section to the leaf list (`NonStosSectionNumbers`):

```bash
nornir-build MarkSectionsDamaged "$VOL" -Sections 696
TEMAlign "$VOL" -stop-after SelectBestRegistrationChain
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap
```

On the test volume, with 696's `Blob` image made black, the first run had left `696 -> 695` and `697 -> 696` at
weight `0.00`. With 696 a leaf section, the run registered `697-695` (weight 14.06) and `FinalStosMap` became:

```text
Control # Mapped #'s
695       694, 696, 697
```

The section after the leaf section is now registered across it, to the next section off the list; the leaf section keeps
its own pair (here still weight `0.00`, so fix it in [Pyre](correct-a-registration-in-pyre.md)). Check that new pair's
overlay, then build the volume: [Handle damaged and missing sections](handle-damaged-and-missing-sections.md),
step 4.

## 6. Check the chain

Run the check in [Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md),
step 1: it should print `One root: <center>`. Then run step 2 here again: both lists should be empty.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `TEMAlign` exits 0, but a section is out of place in the volume | A pair with a low weight, or weight `0.00`, was kept. Not an error, unless every chosen pair is ambiguous: then `AlignSections` exits non-zero ([Nornir build log messages](../reference/nornir-build-messages.md), Section registration). | `grep 'ambiguous pose'` in the output; step 3. |
| A section is in `FinalStosMap` but the check lists it in no candidate pair | The row's pair has a locked transform: `SelectBestRegistrationChain` removes rows for sections that are no longer candidates (`Removed <n> FinalStosMap row(s) whose mapped section is no longer mapped in PotentialRegistrationChain: ...`), but keeps a locked one with a warning. | Build the section's images (step 4), or remove the row: [Edit a StosMap](edit-a-stosmap.md), step 2. |
| The check lists every section, and `ListStosMap` says `No stos map found with name PotentialRegistrationChain` | `TEMAlign` has not run on the volume yet. | Nothing to find: run `TEMAlign "$VOL"`. |
| `StosBrute ...: no Assemble mask` | The section's `Mask` filter at level 64 is missing. | `TEMBuild "$VOL"`; then step 4. |
| The same pair fails again after a rerun | The file the log names is still unreadable. | Remove it (Nornir makes it again from the section's images), or rebuild the section with {term}`TEMBuild`. |
