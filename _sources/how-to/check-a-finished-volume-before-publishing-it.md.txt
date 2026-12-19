---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (MosaicReport, CreateVikingXML -OutputFile Mosaic)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (SliceToVolume, CreateVikingXML -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume, MosaicReport -Output VolumeReport)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (Section, StosGroup zip and stos elements)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListStosMap, ListDamagedSections, ScoreStosGroupQuality)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, a five-section volume made from the Nornir tutorial capture (690 to 694, copies of 695 and 696 with noise): TEMImport, TEMBuild, TEMAlign; the section check run on it, and again after a sixth section was imported and built with TEMBuild but not TEMAlign"
  - "nornir:nornir-buildmanager 4e9becf (TEMAlign writes Grid32.VikingXML after the first grid refine, SliceToVolume.VikingXML at the end; TEMBuild builds Quantized level 032 before Mosaic.VikingXML; tests/pipeline/test_temalign_vikingxml_rerun.py: a second TEMBuild + TEMAlign changes the three files only by ChannelToVolume transform entries)"
---

(check-a-finished-volume)=
# Check a finished volume before publishing it

The checks to run, in order, between the last {term}`TEMAlign` and the day annotators open the volume, each with the page
that covers it.

Annotators trust that every section is there and that a neurite followed from one section to the next is the same
neurite. Every check below catches a fault that would break that trust, and each is cheaper now than after
annotations exist: once annotators have drawn on a section, fixing its mosaic or its pair moves the tissue under
their work ([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)).

## Before you start

- `TEMAlign` has run to the end on the volume, and no pipeline is running on it now
  ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)).
- A shell in the {term}`build appliance` with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md); `VOL` is set in
  [Build a volume](build-a-volume.md), before step 1).
- Checks 8, 10 and 11 need the web server that will publish the volume and a Viking install; if those are another
  person's, run checks 1 to 7 and hand the volume folder on with the results.

## The checklist

| # | Check | Passes when | Page |
|---|---|---|---|
| 1 | The last runs ended cleanly | No `Traceback`; every pipeline of the script finished; each line of the errors files looked up. An `ambiguous pose` line names a pair to open in check 3. | [Read a Nornir build log](read-a-nornir-build-log.md), step 3; [Nornir build messages](../reference/nornir-build-messages.md) |
| 2 | Every mosaic is whole | No seams, doubled blocks or holes in the {term}`mosaic report`; no section flagged `NeedsReview="1"`, or each flagged one looked at. | [Read the mosaic report](read-the-mosaic-report.md) |
| 3 | No pair scores far below its neighbours | Each low pair in `Grid16` was opened and is either right or fixed. | [Score every pair with ScoreStosGroupQuality](score-every-pair-with-scorestosgroupquality.md), then [Find bad section pairs](find-bad-section-pairs.md) |
| 4 | The registered column lines up | Scrolling the whole `VolumeReport.html`, no section or run of sections is turned or shifted against the rest. | [Read the volume report for registration faults](read-the-volume-report-for-registration-faults.md) |
| 5 | The chain has one root | `One root: <center>`. | [Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md) |
| 6 | Every section is in the volume | The check below prints `0 problem(s)`. | This page, below |
| 7 | {term}`Leaf sections <leaf section>` are the ones you meant | `ListDamagedSections` names only the sections you chose as leaf sections. | [Handle damaged and missing sections](handle-damaged-and-missing-sections.md), step 2 |
| 8 | The VikingXML names the right address | `path=` is the address you will publish at. | [Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md), Before you start |
| 9 | The annotation database is ready | Its schema step matches what the servers expect. Only for a volume that gets annotations. | [Check a volume's annotation schema version before publishing it](check-a-volumes-annotation-schema-version-before-publishing-it.md) |
| 10 | Every file Viking needs is served | The check script prints `0 problem(s)`. | [Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md), steps 1 to 3 |
| 11 | Viking opens it | See below. | [Connect to a volume](connect-to-a-volume.md), custom endpoint |
| 12 | A copy of the metadata is kept | A backup taken after the last check. | [Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md) |

Fix a fault where its page says, then run the checks again from the check that found it: a fix ends with a
{term}`TEMBuild` or `TEMAlign` run, which writes the reports and the VikingXML again. One `TEMAlign` writes the
final `SliceToVolume.VikingXML`. `Grid32.VikingXML` and `Mosaic.VikingXML` change once more, at the next `TEMAlign`
and the next `TEMBuild` (they then list each section's `ChannelToVolume` transforms), so publish after those runs if
you publish them too.

(check-every-section-is-in-the-volume)=
## Check that every section is in the volume

A section is in the volume when `SliceToVolume.VikingXML` lists it and each of its {term}`StosGroup` zips holds a
{term}`slice-to-volume transform` for it (the {term}`center section` has none: it is the frame). A section that was
imported or rebuilt after the last `TEMAlign` has a folder and a mosaic, and Viking shows it in `Mosaic.VikingXML`,
but it is not in the volume: annotators would not see it.

Save this as `check_sections_in_volume.py`:

% check: skip needs a built volume folder
```python
import os, re, sys, zipfile
import xml.etree.ElementTree as ET

vol = sys.argv[1]
block = os.path.join(vol, "TEM")
folders = {int(d) for d in os.listdir(block) if re.fullmatch(r"\d{4}", d)}
vx = ET.parse(os.path.join(vol, "SliceToVolume.VikingXML")).getroot()
listed = {int(s.get("Number")) for s in vx.iter("Section")}
problems = 0
for g in vx.iter("StosGroup"):
    names = set(zipfile.ZipFile(os.path.join(vol, g.get("zip"))).namelist())
    mapped = {int(s.get("mappedSection")) for s in g.iter("stos") if s.get("path") in names}
    controls = {int(s.get("controlSection")) for s in g.iter("stos")}
    unplaced = sorted(listed - mapped - controls)
    centers = sorted(controls - mapped)
    print(f"{g.get('Name')}: {len(mapped)} sections placed on center {centers}")
    for s in unplaced:
        problems += 1
        print(f"  section {s} is listed but has no transform in {g.get('Name')}")
for s in sorted(folders - listed):
    problems += 1
    print(f"section {s} has a folder but is not in SliceToVolume.VikingXML")
print(f"{len(folders)} section folders, {len(listed)} sections in SliceToVolume.VikingXML, {problems} problem(s)")
```

Run it in the build appliance, from a folder that outlives the container (`/projects/<topic>`):

```bash
python3 -I check_sections_in_volume.py "$VOL"
```

On the five-section test volume it printed:

```text
SliceToVolume1: 4 sections placed on center [692]
SliceToVolumeLinear1: 4 sections placed on center [692]
5 section folders, 5 sections in SliceToVolume.VikingXML, 0 problem(s)
```

After a sixth section was imported and built with `TEMBuild`, but before `TEMAlign`, the last two lines were:

```text
section 695 has a folder but is not in SliceToVolume.VikingXML
6 section folders, 5 sections in SliceToVolume.VikingXML, 1 problem(s)
```

`TEMAlign` registered it, and the check printed `0 problem(s)` again.

## Open it in Viking

Open the published `SliceToVolume.VikingXML` by its address (**Advanced: Enter Volume URL Manually**,
[Connect to a volume](connect-to-a-volume.md)) before you give the volume to annotators, and look at:

1. **The section list**: the first and last sections are the ones you built, and no warning **Transforms Missing**
   appears. That warning lists sections whose `.stos` did not download; check 10 finds them.
2. **A few sections at full zoom**: membranes are sharp and the tissue fills the view at every zoom. Tissue that
   stays blurred or missing at one zoom is a tile level the server did not hand out; check 10 names it.
3. **Three or four sections in a row, by paging up and down**: the same profiles stay in place from section to
   section, as in the {term}`volume report`, now at full resolution.

The volume opens with {term}`SliceToVolume1`; which transform a published volume should use is
[Choose the volume transform](choose-the-volume-transform.md).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `section <n> has a folder but is not in SliceToVolume.VikingXML` | The section was imported or built after the last `TEMAlign`, or `TEMAlign` stopped before `CreateVikingXML`. | Run `TEMAlign "$VOL"`; for new sections see [Add newly captured sections to a volume](add-newly-captured-sections-to-a-volume.md). |
| `section <n> is listed but has no transform in SliceToVolume1` | The section is not reached from the center: a gap in the chain. | [Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md). |
| `FileNotFoundError` for `SliceToVolume.VikingXML` or a zip | `TEMAlign` has not reached `CreateVikingXML`. | Run `TEMAlign "$VOL"` to the end. |
