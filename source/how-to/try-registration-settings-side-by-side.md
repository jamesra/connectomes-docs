---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (RefineSectionAlignment -OutputGroup -Spacing -CellArea -MappedSections, CreateStosGroup, AddStos, CopyStosGroup, RemoveStosGroup, ScoreStosGroupQuality, CreateVikingXML)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py (decide_stos_grid_refine_need: settings are not compared; Manual always wins)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup.py (ImportStos: Originals copy, _PointStosAtFilterImages; CopyStosGroup, CopySectionMappingTransforms)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (ScoreStosGroupQuality)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (RefineSectionAlignment StosBrute64 to Grid32 to Grid16)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on copies of the Nornir tutorial volume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: CopyStosGroup copies Grid32 byte for byte, a missing -Input fails (09918d9)"
---

# Try registration settings side by side

Refine section pairs with other settings into a separate trial {term}`StosGroup`, score them against the pairs the
volume uses, and adopt the better ones.

A refine moves every point of a {term}`slice-to-slice transform` to where the membranes of the two sections match.
Its settings (grid spacing, cell size) decide how fine that match is: too coarse and a bend between sections is
smoothed over, too fine and a point can lock onto the wrong membrane. A trial group lets you compare settings on the
same pairs without touching the registration tracers use.

## Why a separate group

Re-running a refine into the volume's own group with new settings changes nothing. Nornir re-registers a pair only
when its images or its input pair change; the settings are not compared. On the tutorial volume,
`RefineSectionAlignment` into `Grid32` with `-Spacing 128 -CellArea 192` left the `Grid32` file byte for byte the
same. A new group name has no pairs yet, so every pair in it is refined with the settings you give.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- `TEMAlign` has run at least to `RefineSectionAlignment#1`, so `StosBrute64`, `Grid32` and `FinalStosMap` exist.
- No other pipeline running on the volume.

## 1. Refine into a trial group

Use the command `TEMAlign` uses for `Grid32`, with another `-OutputGroup` and the settings you want to try:

```bash
nornir-build RefineSectionAlignment "$VOL" -InputGroup StosBrute -InputDownsample 64 -OutputGroup GridTrial -OutputDownsample 32 -Filters Leveled -Spacing 128 -CellArea 192
```

- The trial lands in `$VOL/TEM/GridTrial32`. Pick a name that says what you changed.
- `-MappedSections 512-530` refines only the pairs whose mapped section is listed; on a large volume, try the
  settings on the pairs you care about first.
- The other settings are in `nornir-build RefineSectionAlignment --help` (`-Iterations`, `-AngleRange`,
  `-MinAlignOverlap`, ...). `TEMAlign` uses the defaults (`-Spacing 192 -CellArea 256`).

On the tutorial volume (one pair) this took about 9 seconds.

### Or bring in a .stos made elsewhere

A pair registered outside the volume (another tool, a script, another copy of the volume) goes into a group of its
own. The group must exist first:

```bash
nornir-build CreateStosGroup "$VOL" -StosGroup Imported -Downsample 32
nornir-build AddStos "$VOL" -File /storage4/incoming/696-695.stos -StosGroup Imported -ControlSection 695 -ControlChannel TEM -ControlFilter Leveled -ControlDownsample 32 -MappedSection 696 -MappedChannel TEM -MappedFilter Leveled -MappedDownsample 32 -Type Grid
```

`AddStos` copies the file into the group under the pair's standard name, keeps the file as given in
`Imported32/Originals/`, and rewrites its image and mask lines to name this volume's `Leveled` images at
{term}`downsample` 32, so Pyre and the scoring can open it. A `.stos` made at another downsample than the control's
is rescaled to it (`-MappedDownsample`). Without the group it prints `No stos group found with name Imported32` and
exits 0 with nothing imported.

## 2. Score both groups

```bash
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup GridTrial -Downsample 32 -StosMap FinalStosMap
```

Each writes `stos_quality.json` in its group folder. List the two side by side:

```bash
for g in Grid32 GridTrial32; do
  python3 -c "import json,sys; e=json.load(open(sys.argv[1]))['entries']
for k in sorted(e): print(f\"{sys.argv[2]:12s} {e[k]['pair_zncc']:.3f}  {k}\")" "$VOL/TEM/$g/stos_quality.json" "$g"
done | sort -k3
```

On the tutorial volume:

```text
Grid32       0.187  696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
GridTrial32  0.356  696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
```

Higher is better: the membranes of the two sections line up over more of the overlap. Compare a pair only with the
same pair; the size of a score depends on the tissue. What the score measures, and how close is "the same", is in
[Score a hand fix against the automatic pair](score-a-hand-fix-against-the-automatic-pair.md). A pair left out by
`-MappedSections` is logged as `No transform found for mapping: <mapped> -> <control>` when the trial is scored.

## 3. Look at the trial pairs

A score is one number for the whole overlap. Before adopting, look where they differ:

- In Pyre, open the pair's file from each group folder and compare them in the Composite window
  ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)).
- In Viking, export the trial group and open it next to `Grid32.VikingXML`:

  ```bash
  nornir-build CreateVikingXML "$VOL" -StosGroup GridTrial32 -StosMap FinalStosMap -OutputFile GridTrial32
  ```

  This writes `$VOL/GridTrial32.VikingXML`.

## 4. Adopt the better pairs

**A few pairs:** copy each trial file into the volume group's `Manual` folder and re-run the refines:

```bash
PAIR=696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
mkdir -p "$VOL/TEM/Grid32/Manual"
cp "$VOL/TEM/GridTrial32/$PAIR" "$VOL/TEM/Grid32/Manual/"
TEMAlign "$VOL" -start-at RefineSectionAlignment#1 -stop-after RefineSectionAlignment#2
```

The log says `Copy manual override stos file to output: <pair file>`, and `Grid32`'s file is then the trial file.
A file in `Manual` stays the pair's result through later runs
([Protect a slice-to-slice pair](protect-a-slice-to-slice-pair.md)).

**Every pair:** remove the group from the volume's metadata and refine into it with the new settings:

```bash
nornir-build RemoveStosGroup "$VOL" -StosGroup Grid -Downsample 32
nornir-build RefineSectionAlignment "$VOL" -InputGroup StosBrute -InputDownsample 64 -OutputGroup Grid -OutputDownsample 32 -Filters Leveled -Spacing 128 -CellArea 192
TEMAlign "$VOL" -start-at RefineSectionAlignment#2
```

On the tutorial volume the new `Grid32` pair was the trial pair, and a later `TEMAlign` run kept it. Pairs with a
file in `Grid32/Manual` are kept as they are. `Grid16` is then refined from the new `Grid32` with `TEMAlign`'s own
settings.

Keep a note of the settings next to the volume. `TEMAlign` always refines with its defaults: when a pair's images or
brute-force pair change later, that pair is refined again with the defaults, not with yours.

Then build the volume ([Build a volume](build-a-volume.md), step 6) and, on an annotated volume, refresh the
annotations once ([Update volume positions](update-volume-positions.md)).

## 5. Remove the trial group

```bash
nornir-build RemoveStosGroup "$VOL" -StosGroup GridTrial -Downsample 32
mkdir -p "$VOL/../set-aside"
mv "$VOL/TEM/GridTrial32" "$VOL/../set-aside/"
```

`RemoveStosGroup` prints `Removed Stos group GridTrial32 with transforms downsampled by 32` and leaves the folder
on disk; move it out of the volume. Remove `GridTrial32.VikingXML` and `TEM/GridTrial32.zip` too if you made them.

## Copy a group with CopyStosGroup

From Nornir 1.7.35, `CopyStosGroup` copies a group's pairs into a new group of the volume, for example to keep the
current `Grid32` beside a trial:

```bash
nornir-build CopyStosGroup "$VOL" -Input Grid -Output GridKeep -Downsample 32
```

`-Input` and `-Output` are names without the {term}`downsample`; `-Downsample` adds it to both (`GridKeep32`). On the
tutorial volume the copied `.stos` was byte for byte the original, and `ListStosGroups` listed `GridKeep32`. A
mistyped `-Input` stops with `Stos group <name><n> with downsample <n> does not exist in block TEM. Existing stos
groups: ...` (exit 1) and creates nothing. Remove the copy as in step 5.

In 1.7.34 and earlier it stops with `AttributeError: SourceSectionNumber. Did you mean: 'MappedSectionNumber'?` on
any group that has pairs, and a mistyped `-Input` leaves an empty group. There, copy the group's folder outside the
volume instead:
`cp -a "$VOL/TEM/Grid32" /storage4/_nornir_backups/MyVolume-Grid32-$(date -u +%F)`
([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| The pair in `Grid32` did not change after a refine with new settings | Settings are not part of Nornir's up-to-date check. | Refine into a new group (step 1). |
| `Required Select matched nothing: XPath StosGroup[@Name='GridTrial3232'] ...` | `-StosGroup` takes the name without the downsample. | `-StosGroup GridTrial -Downsample 32`. |
| `No stos group found with name Imported32` from `AddStos` | The group does not exist. | `CreateStosGroup` first. |
| `No transform found for mapping: 513 -> 512` from `ScoreStosGroupQuality` | That pair is not in the trial group (left out by `-MappedSections`). | Nothing, or refine it into the trial too. |
| `AttributeError: SourceSectionNumber` | `CopyStosGroup` (or `ListGroupSectionMappings`) in Nornir 1.7.34 or earlier. | Copy the folder instead (above), or use 1.7.35. |
| `Stos group <name><n> with downsample <n> does not exist in block TEM` | `-Input` (or `-StosGroup`) names no group at that downsample; the message lists the groups. | Use a name from the list, without its downsample. |
