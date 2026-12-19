---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pixel_spacing_overrides.py (file format, last matching line wins, error messages)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (_CalculateFilterToFilterBruteRegistrationScaleFactor: mapped/control pixel size pre-scales the mapped image; _IsotropicWarpedImageScaleFactor: 'StosBrute pixel spacing override: ...'; StosBruteAll: 'pixel spacing override(s) from ...; they apply to pairs registered in this run, not to existing StosBrute files'; brute_stos_needs_replacement: a Manual .stos is copied as it is; StosGridRefine keeps the input transform checksum)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_brute.py (scale search band 0.90-1.12 around the metadata ratio; the logged scale is the metadata ratio times the scale found)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.41 (buildmanager f2cdb3b: DetermineVolumeScale, the volume's Scale is the StosMap CenterSection's Scale on the registration channel; _warn_scale_outliers names sections more than 1% off; no StosMap: smallest Scale with a warning; AddChannelScale: each section's own value)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (CreateScaleNode: the channel Scale is the .idoc PixelSpacing / 10, set again at every import); volumemanager/channelnode.py (SetScale replaces the Scale node)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (NORNIR_PIXEL_SPACING_OVERRIDES adds -PixelSpacingOverrides to AlignSections; no import script reads it)"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.41), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 693-695, TEMImport, TEMBuild, TEMAlign (root 694, volume Scale 2.176, Mosaic.VikingXML's 'no StosMap given' warning); on a copy CreateVikingXML -StosMap SliceToVolume: 695 set to 2.6 nm (the warning above, volume 2.176, section 695's own Scale 2.6), root 694 set to 2.0 (volume 2.0, warning naming 693 and 695); TEMImport -Sections 694 restored 2.176 from the .idoc; the .idoc's PixelSpacing edited to 20.0 and imported again: Scale 2.0, the .idoc cache renewed, Stage.mosaic byte-identical"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-07, CPU, on a four-section copy of the Nornir tutorial capture (694 = 696, 697 = 695) with section 697's PixelSpacing in the .idoc changed from 21.76 to 26.0 Å: TEMImport, TEMBuild, TEMAlign to SelectBestRegistrationChain; then on copies: the override with the pair kept, with the pair deleted, the factor form, and three bad files"
---

# Fix sections with the wrong pixel size with -PixelSpacingOverrides

When the capture recorded the wrong pixel size for some sections, give Nornir's {term}`brute-force <brute-force registration>` registration the right
size in a small file, and register those sections' pairs again.

Brute-force registration (`AlignSections`, step 2 of {term}`TEMAlign`) first resizes one section's image by the ratio of
the two sections' pixel sizes, then searches only a narrow band of scales around that ratio (about 0.90 to 1.12).
A pixel size that is off by more than that puts the true scale outside the search: the pair gets a wrong rotation,
a flip, or a low weight, and that section and every section placed through it land wrongly in the volume. The
override changes only the sizes this search uses. Nothing else in the volume changes (see
[What the override does not change](#what-the-override-does-not-change)).

The volume's scale, which every measurement in Viking uses, is the pixel size of one section only: the root (center)
section of the registration chain. A wrong size there is fixed at import, not with the override:
[The root section's pixel size](#the-root-sections-pixel-size).

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md), [Build a volume](build-a-volume.md)).
- The output of the last `TEMAlign` run (its `tee` file), or the volume's `logs` folder
  ([Read a Nornir build log](read-a-nornir-build-log.md)).
- No other pipeline running on the volume.
- For the root section's size only: the capture folder in `CAP`.

## 1. Find the sections

List each section's recorded pixel size:

```bash
for f in "$VOL"/TEM/*/TEM/VolumeData.xml; do s=${f#"$VOL"/TEM/}; printf '%s ' "${s%%/*}"; grep -o -m1 'UnitsPerPixel="[^"]*"' "$f"; done
```

Then list what the brute force found for each pair (replace `align.txt` with your `tee` file):

```bash
grep -oE 'StosBrute [0-9]+-[0-9]+_ctrl[^:]*: angle .*weight [0-9.]+' align.txt |
  sed -E 's/StosBrute ([0-9]+-[0-9]+)_ctrl[^:]*: angle ([-0-9.]+),.*scale ([0-9.]+), flipped (True|False), weight ([0-9.]+)/\1  angle \2  scale \3  flipped \4  weight \5/'
```

On the test volume, where section 697 was recorded at 2.6 nm instead of 2.176 nm:

```text
0694 UnitsPerPixel="2.176"
0695 UnitsPerPixel="2.176"
0696 UnitsPerPixel="2.176"
0697 UnitsPerPixel="2.6"
```

```text
696-695  angle -95.62  scale 1.0133  flipped False  weight 3.170
694-695  angle -95.62  scale 1.0133  flipped False  weight 3.170
697-696  angle 88.46  scale 1.1948  flipped True  weight 1.860
```

| Sign | Suspect |
|---|---|
| A section, or a run of sections, has a pixel size different from its neighbours, and nothing changed at the microscope (same camera, same magnification) | Its recorded size. |
| A pair's `scale` is about the ratio of the two recorded sizes (2.6 / 2.176 = 1.19 above), while pairs of sections that really have the same size come out near 1 | The ratio is wrong: the tissue does not shrink or grow by that much between sections. |
| That pair is `flipped True`, has a low weight (`ambiguous pose` in the log), or its overlay is wrong ([Find bad section pairs](find-bad-section-pairs.md)) | The search could not reach the true scale. |

A few percent of real scale change between neighbouring sections is normal; the search covers it.

## 2. Write the overrides file

One line per section or range of sections. `#` starts a comment; blank lines are ignored. Put the file somewhere
the build shell can read, for example next to the volume.

| Line | Means |
|---|---|
| `697 2.176` | Section 697's pixel size is 2.176, in the volume's units (`UnitsOfMeasure`, usually nm). |
| `2-150 x1.038` | Sections 2 to 150: multiply the recorded size by 1.038. |
| `259 2.176` after `2-300 x1.038` | When several lines cover a section, the **last** one wins. |

Give the real size when you know it (from the microscope's calibration). Give a factor when you know only that a
range is off by a fixed ratio. On the test volume `697 2.176` and `697 x0.83692` (21.76 / 26.0) gave the same result.

```bash
cat > "$VOL/pixel-spacing-overrides.txt" <<'EOF'
# Section 697 was recorded at 2.6 nm; the camera's calibration is 2.176 nm.
697 2.176
EOF
```

## 3. Remove the pairs to register again

The override applies only to pairs registered **in this run**; a pair whose `StosBrute` file exists is kept as it
is. Back up, then delete, every brute-force pair the section is in, as control or as mapped:

```bash
S=697
mkdir -p "$VOL/StosBrute64-before-override"
for f in "$VOL"/TEM/StosBrute64/*.stos; do
  case "$(basename "$f")" in "$S"-*|*-"$S"_ctrl-*) cp -p "$f" "$VOL/StosBrute64-before-override/" && rm "$f" && echo "removed $f";; esac
done
```

For a range of sections, run it once per section. A pair with a hand-made `.stos` in `StosBrute64/Manual` is copied
from there and ignores the override; leave those alone.

## 4. Register again with the overrides

```bash
NORNIR_PIXEL_SPACING_OVERRIDES="$VOL/pixel-spacing-overrides.txt" TEMAlign "$VOL" -stop-after SelectBestRegistrationChain 2>&1 | tee align-override.txt
```

`TEMAlign` passes the file to `AlignSections` as `-PixelSpacingOverrides` and prints `Pixel spacing : <file>` at the
start. Check the log:

```bash
grep -E 'pixel spacing override|pair\(s\) to register' align-override.txt
```

On the test volume:

```text
StosBruteAll: 1 pixel spacing override(s) from /data/tP/pixel-spacing-overrides.txt; they apply to pairs registered in this run, not to existing StosBrute files
StosBruteAll: 1 pair(s) to register (in process)
StosBrute pixel spacing override: control metadata, mapped 697 2.176 (line 2); warped scale 1.00000 (metadata 1.19485) from /data/tP/pixel-spacing-overrides.txt
```

`0 pair(s) to register` means step 3 removed nothing. Then run the pair list from step 1 on `align-override.txt`.
On the test volume the pair became:

```text
697-696  angle 97.03  scale 0.9876  flipped False  weight 2.934
```

No flip, and the scale near 1. Section 697 is a copy of 695, so the right answer is the reverse of `696-695`
(angle 95.62, scale 1 / 1.0133 = 0.987). Its weight is still just under 3, so the log calls it `ambiguous pose`:
look at its overlay before you trust it, as for any pair.

If the new pairs are worse, put the backed-up files back and run without the variable.

## 5. Finish the alignment

```bash
TEMAlign "$VOL" -start-at RefineSectionAlignment#1
```

The grid refinement starts from the brute-force result and keeps a checksum of it, so the changed pairs are refined
again ([Re-run a build after a change](re-run-a-build-after-a-change.md)). Keep the overrides file with the volume
and set the variable on every later `TEMAlign` run: a pair registered again without it gets the wrong size back.
Then delete `StosBrute64-before-override`.

(what-the-override-does-not-change)=

## What the override does not change

| Thing | Changed? |
|---|---|
| The section's pixel size in `VolumeData.xml` | No. The wrong value stays. |
| The VikingXML: the volume's `Scale` and each section's own `Scale` | No. Viking measures with the volume's `Scale` only, and that is the root section's pixel size ([The root section's pixel size](#the-root-sections-pixel-size)): a wrong size on any other section leaves measurements and the scale bar right. The section's own `Scale` (on its Pyramid or Tileset) only picks which image level Viking fetches, so a wrong one makes that section look blurrier or load more tiles; positions, annotations and measurements don't change. |
| Mosaics, assembled images, grid refinement settings | No. |
| `.stos` files that already exist | No (step 3). |

(the-root-sections-pixel-size)=

## The root section's pixel size

Every section is registered into the pixels of the root (center) section of the `SliceToVolume` StosMap, so the
volume's scale in the VikingXML is the root's recorded pixel size, and Viking measures every length, area and
distance with it. A wrong size on any other section leaves the scale right: `CreateVikingXML` names such sections in
one warning (this is the test volume, root 694, with 695 recorded at 2.6 nm):

```text
CreateVikingXML: volume Scale is root section 694's 2.176 nm/pixel (TEM); 1 section(s) record a TEM Scale more than 1% different, left as they are: 695: 2.6 nm
```

When the warning lists nearly every section, the root's own size is the wrong one. On the test volume, with the
root recorded at 2.0 nm, the volume's scale became 2.0 and the warning named the other sections:
`volume Scale is root section 694's 2 nm/pixel (TEM); 2 section(s) record a TEM Scale more than 1% different, ...: 693: 2.176 nm, 695: 2.6 nm`.

The override above does not change the scale. Fix the root's size at import:

1. Find the root and the scale the volume has now:

   ```bash
   grep -o '<StosMap Name="SliceToVolume"[^>]*>' "$VOL/TEM/VolumeData.xml" | grep -o 'CenterSection="[0-9]*"'
   grep -m1 '<Scale' "$VOL/SliceToVolume.VikingXML"
   ```

   ```text
   CenterSection="694"
     <Scale UnitsOfMeasure="nm" UnitsPerPixel="2.176" />
   ```

2. Correct the size in the root's capture metadata. In an `.idoc` it is `PixelSpacing`, in ångströms (21.76 for
   2.176 nm), on the header line and on every tile's lines; keep a copy of the file first. An `.mrc` or `.dm4`
   import reads the size from the file's header, and Nornir has no option to override it there.
3. Import the root section again, then write the VikingXML again:

   ```bash
   TEMImport "$VOL" "$CAP" -Sections 694
   TEMAlign "$VOL" -start-at CreateVikingXML#2
   ```

   The section's `Scale` in `VolumeData.xml` is the new size. On the test volume the import quantized nothing again and
   kept `Stage.mosaic` byte for byte, so nothing else needed rebuilding, and step 1's `<Scale>` line showed the new
   value.
4. Tell the volume's annotators that measurements changed: every length, area and distance taken in Viking before the
   fix is off by the ratio of the old size to the new one.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `ValueError: -PixelSpacingOverrides file not found: <path>`; `TEMAlign` exits 1 | Wrong path, or a path outside the container. | Use a path the build shell can read. |
| `ValueError: <file> line 1: 'abc' is not a number` | A value that is not a number. | Fix that line. |
| `ValueError: <file> line 1: range 697-690 is reversed` | First section after the last. | Write `690-697`. |
| `ValueError: <file> line 1: '2.176nm' is not a number` | A unit after the number. | Leave the unit out; the value is in the volume's units. |
| `ValueError: <file> line 1: expected "<section>[-<last>] <value>" or "<section>[-<last>] x<factor>", got '697 2.176 nm'` | More than one value on the line. | One section or range, then one number, or `x` and a number. |
| `0 pair(s) to register` and no `StosBrute pixel spacing override` line | The pairs still exist. | Step 3. |
