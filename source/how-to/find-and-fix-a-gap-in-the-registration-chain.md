---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosmap.py at release 1.7.35 (ListStosMap output: 'Center Section:', one row per control section; AddMapping, RemoveMapping)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.35 (__StosMapToRegistrationTree; __RegistrationTreeToSliceToVolumeMap writes one row per root; BuildSliceToVolumeTransforms returns without writing when the map has no pairs; 'SliceToVolume stopped before writing'; SelectBestRegistrationChain '-> ? No control section candidates found', '-> ? No SectionMapping data found')"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh at release 1.7.35 (step order; SliceToVolume then CreateVikingXML -StosMap SliceToVolume)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-06: the Nornir tutorial capture with two sections copied to four (694 = 696, 697 = 695; TEMImport, TEMBuild, TEMAlign); RemoveFromStosMap 696 -> 695, TEMAlign -start-at SliceToVolume, the gap check, AddToStosMap, TEMAlign -start-at RefineSectionAlignment#1; then 696 -> 694 with no registration. Also a copy of nornir-tutorial-1735/volume (two sections): RemoveFromStosMap 696 -> 695 left an empty FinalStosMap, and SliceToVolume wrote nothing, exit 0"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.36 (umbrella b2575db): 81b7279 'has no section pairs', 9e2daa8 'splits into <n> unconnected chains' (message text from the code; not run on a split map)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36, 2026-12-07, a copy of the two-section tutorial volume: RemoveFromStosMap 696 -> 695, TEMAlign -start-at SliceToVolume stopped with 'has no section pairs', exit 1"
---

# Find and fix a gap in the registration chain

Check that every section of a volume is placed through one unbroken chain to the {term}`center section`, and repair
the chain when it is split.

Nornir places each section by composing the registrations along the chain from it to the center section
([How StosMaps pick the pairs](../explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md)). If one pair is
missing from `FinalStosMap`, the chain splits in two. From Nornir 1.7.36 `SliceToVolume` (and so `TEMAlign`) stops
before writing anything and names the split (step 4). Nornir 1.7.35 and earlier do not stop: they place the far part
relative to its own first section (a second root), and that section gets no transform at all. Every pair still
looks registered to its neighbour, but the far part of the volume is out of register with the near part. A neurite
traced across the split jumps to the wrong place, and its synapses land on the wrong cells. The check in step 1
finds such a volume, whichever version built it.

## How a gap appears

| Cause | Where you see it |
|---|---|
| A pair was taken out by hand with `RemoveFromStosMap` and nothing replaced it | Your own notes; the volume's notes file ([Edit a StosMap](edit-a-stosmap.md)) |
| A section had no brute-force registration, so `SelectBestRegistrationChain` skipped it | The TEMAlign log: `<section> -> ? No SectionMapping data found` or `<section> -> ? No control section candidates found` ([Read a Nornir build log](read-a-nornir-build-log.md)) |

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- No other pipeline running on the volume.
- On an annotated volume, read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)
  first, and back up the block's `VolumeData.xml` ([Edit a StosMap](edit-a-stosmap.md), Before you start).

## 1. Check the SliceToVolume map

The `SliceToVolume` map has one row per root of the chain. A whole chain has one row, whose control is the center
section. This prints every other row:

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name SliceToVolume 2>/dev/null |
  awk '/^Center Section:/ {center = $3}
       /^[0-9]+ +[0-9]/   {if ($1 != center) {print "Gap: root " $1 " holds " substr($0, 11); gaps++}}
       END                {print (gaps ? gaps " gap(s)" : "One root: " center)}'
```

On a whole chain it prints `One root: 695`. On the test volume, after pair 696 -> 695 was removed and
`SliceToVolume` run again with Nornir 1.7.35, it printed:

```text
Gap: root 696 holds 697
1 gap(s)
```

The full map shows the same thing:

```text
Stosmap Name:   SliceToVolume
Center Section: 695
Control # Mapped #'s
695       694
696       697
```

Read it as: section 694 is placed onto the center; section 697 is placed onto 696; section 696 is placed nowhere.
In Viking, 696 opens unregistered, at its mosaic position, and 697 follows 696 rather than the volume.

The map shows the chain as of the last `SliceToVolume` run that wrote it. If `FinalStosMap` was edited since, run
step 2 before you trust it. With Nornir 1.7.36 a split `FinalStosMap` is never written here, so a 1.7.36 run that
stopped as in step 4 leaves the previous map in place; read the message instead.

## 2. Find the missing pair

List the chain the volume is built from:

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap
```

On the test volume:

```text
Stosmap Name:   FinalStosMap
Center Section: 695
Control # Mapped #'s
695       694
696       697
```

Each root from step 1 (here 696) should appear as a mapped section in some row, registered to its neighbour on the
center side. It does not: the missing pair is 696 -> 695. For a section next to a damaged or missing section, the
neighbour is the next good section toward the center
([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)).

## 3. Put the pair back

```bash
nornir-build AddToStosMap "$VOL" -Block TEM -Name FinalStosMap -ControlSection 695 -MappedSection 696
```

It prints the row after the edit (`695       694, 696`). Give a section one control only.

## 4. Rebuild from the refine

```bash
TEMAlign "$VOL" -start-at RefineSectionAlignment#1
```

The refines register only pairs that lack a result, `SliceToVolume` writes the map again from the whole chain, and
`CreateVikingXML` writes `Grid32.VikingXML` and `SliceToVolume.VikingXML`. Starting here keeps the edit; a run
that starts at `AlignSections` or earlier rebuilds the maps ([Edit a StosMap](edit-a-stosmap.md#which-runs-keep-an-edit)).

If the pair was never registered (the second cause above), `SliceToVolume` stops before writing anything:

```text
SliceToVolume stopped before writing: 1 pair(s) of StosMap 'FinalStosMap' have no transform in Grid16 (/data/volume/TEM/Grid16); 2 section(s) would get no updated volume transform.
  696 -> 694: no transform; 2 section(s) depend on it: [696, 697]
```

Register the pair by brute force first ([Edit a StosMap](edit-a-stosmap.md), step 3), then run this step again.

From Nornir 1.7.36, if the chain is still split (a root other than the center), `SliceToVolume` stops before writing
anything, with exit 1:

```text
SliceToVolume stopped before writing: StosMap 'FinalStosMap' splits into <n> unconnected chains, so the volume would be built in several frames (center section <center>)
  section <root> has no control in FinalStosMap; <n> section(s) hang off it: [<sections>]
Add the missing pair for each listed section (register it to a neighbour that reaches <center>), or remove those sections from the map.
```

Each listed section is a root from step 1: go back to step 2 for it.

## 5. Check again

Run the check from step 1. It should print `One root: <center>`, and the map should list every section except the
center and the damaged ones in that one row. On the test volume:

```text
Stosmap Name:   SliceToVolume
Center Section: 695
Control # Mapped #'s
695       694, 696, 697
```

Then:

1. Look at the repaired pair ([Find bad section pairs](find-bad-section-pairs.md)).
2. Publish the new VikingXML files and zips ([Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md)).
3. On an annotated volume, refresh the stored positions once ([Update volume positions](update-volume-positions.md)):
   every section beyond the gap has moved.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| The check prints `One root` but some sections are in no row | They are damaged or missing, so left out on purpose, or `SliceToVolume` has not run since `FinalStosMap` changed. | Compare with the damaged list ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)); run step 4. |
| `SliceToVolume stopped before writing: ... no transform in Grid16` | The pair you added has no registration. | Register it ([Edit a StosMap](edit-a-stosmap.md), step 3), then step 4. |
| `SliceToVolume stopped before writing: StosMap 'FinalStosMap' has no section pairs, so no section can be registered to the volume. ...`, exit 1 (Nornir 1.7.36) | `FinalStosMap` has no rows at all; nothing is written. Seen on a two-section volume after its only pair was removed. | Put the pair back (step 3) and run step 4. |
| `SliceToVolume stopped before writing: StosMap '<map>' splits into <n> unconnected chains ...` (Nornir 1.7.36) | A pair is missing from the chain. | Steps 2 to 4 for each section it lists. |
| `FinalStosMap` has no rows at all, `TEMAlign` exits 0, and the `SliceToVolume` map still shows the old chain (Nornir 1.7.35 and earlier) | With no pairs, `SliceToVolume` returns without writing, so the old map and transforms stay. | Put the pair back (step 3) and run step 4. |
| `... would make a cycle in stos map ...`, exit 1 | The pair you added points back along the chain. | Remove the opposite mapping first ([Edit a StosMap](edit-a-stosmap.md), step 2). |
| The gap is back after a full `TEMAlign` run | A full run rebuilds `FinalStosMap` from the candidates; a section with no brute-force result is skipped again. | Register the pair so `SelectBestRegistrationChain` has a candidate, or mark the section damaged. |
