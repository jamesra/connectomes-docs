---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (MosaicToVolume -OutputTransform ChannelToVolume; Assemble -Transform ChannelToVolume -ChannelPrefix Registered_ -Downsample 32; AdjustAssembledContrast; ExportImages -Downsample 32 -Output $VOLUME_DIR/Registered)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTransformScipy: 'Cropping assembled image to volume boundary')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (CopyImage: export file names <section>_<channel>_<filter>.png)"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.39; one build also prod-1.7.38), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 693-697, TEMImport, TEMBuild, TEMAlign (center 695) in A; B rebuilt from the capture with prod-1.7.38 (Registered images byte-identical); B a copy of A with 697 registered onto 695 (AddToStosMap/RemoveFromStosMap on PotentialRegistrationChain, StosBrutePair, SelectBestRegistrationChain, TEMAlign -start-at RefineSectionAlignment#1); B a copy of A moved to center 694 (AlignSections -Center 694, TEMAlign -start-at AssembleStosOverlays#1); the script on A against each, and on A against itself"
---

# Compare two builds of a whole volume

Measure, for every {term}`section`, how far the registered image of one build lies from the other's, to find the
sections a rebuild moved before you publish it.

A rebuild of a volume (a newer Nornir, other registration settings, an edited {term}`StosMap`, a replaced
mosaic) can place some sections differently in the volume. Annotations on those
sections no longer sit on their structure, and a neurite traced across them can be continued into the wrong profile.
Where a pair of sections changed, every section registered through it moves too, so moves start at one section and
carry on to the end of the chain. Looking through two stacks by eye misses a move of a few pixels; the script below
measures it on every section and writes a difference image of each.

To compare the tiles of one section's mosaic, use
[Compare two builds of one section side by side](compare-two-builds-of-one-section-side-by-side.md); to rank the
pairs of one build, [Find bad section pairs](find-bad-section-pairs.md).

## Before you start

- A shell in the {term}`build appliance` ([Build a volume](build-a-volume.md)) that sees both volume folders, here in `A` (the
  build in use) and `B` (the new build). Use copies, or volumes no pipeline is running on; the script only reads.
- {term}`TEMAlign` has run to the end in both. It writes each section's mosaic, placed in the volume through its
  {term}`slice-to-volume transform`, to `$VOL/Registered` at {term}`downsample` 32, cropped to the volume's bounds.
  At 32 a pixel of RC1 is about 70 nm: the script finds a move of one pixel, so 32 full-resolution pixels.
  For finer moves, export both builds at 16 or 8 first
  ([Export the registered sections as an image stack](export-the-registered-sections-as-an-image-stack.md)), and
  compare those folders.

## 1. Save the script

Save this as `compare_volume_builds.py` in the appliance. It needs NumPy and Pillow, which the appliance has.

% check: skip needs two built volumes in the build appliance
```python
"""Compare two builds of one volume, section by section: how far each registered section moved between them.

Usage: python3 compare_volume_builds.py <A folder> <B folder> <downsample> <output folder>
Each folder holds one registered image per section, named <section number>_..., as TEMAlign writes to
$VOL/Registered (downsample 32) or ExportImages writes at another downsample. Writes moves.csv and one
diff_<section>.png per section into the output folder. Changes nothing in either volume.
"""
import csv
import os
import re
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def load_sections(folder):
    """{section number: image path} for the PNG files of a folder."""
    found = {}
    for name in sorted(os.listdir(folder)):
        match = re.match(r'(\d+)_.*\.png$', name)
        if match:
            found[int(match.group(1))] = os.path.join(folder, name)
    return found


def tissue(canvas, shape):
    """Where the image has tissue: not the padding, and not the flat value outside the section (the commonest
    value on the image's border, 0 before the contrast step and another dark grey after it)."""
    image = canvas[:shape[0], :shape[1]]
    border = np.concatenate([image[0], image[-1], image[:, 0], image[:, -1]])
    values, counts = np.unique(border, return_counts=True)
    mask = np.zeros(canvas.shape, bool)
    mask[:shape[0], :shape[1]] = image != values[np.argmax(counts)]
    return mask


def standardise(image, tissue):
    """Mean 0 and spread 1 over the tissue, 0 elsewhere, so contrast differences do not count as moves."""
    out = np.zeros_like(image)
    values = image[tissue]
    out[tissue] = (values - values.mean()) / (values.std() or 1)
    return out


def find_shift(a, b):
    """How far B's tissue lies from A's (Y, X), in image pixels, by phase correlation; and how far the peak
    stands above the rest of the correlation surface (its height in standard deviations)."""
    spectrum = np.conj(np.fft.rfft2(a)) * np.fft.rfft2(b)
    spectrum /= np.abs(spectrum) + 1e-12
    surface = np.fft.irfft2(spectrum, s=a.shape)
    peak = np.unravel_index(np.argmax(surface), surface.shape)
    shift = np.array([p if p <= n // 2 else p - n for p, n in zip(peak, a.shape)])
    return shift, surface[peak] / (surface.std() or 1)


def pearson(a, b, mask):
    return float(np.corrcoef(a[mask], b[mask])[0, 1]) if mask.sum() > 100 else float('nan')


def main():
    a_folder, b_folder, ds, out = sys.argv[1:5]
    ds = int(ds)
    os.makedirs(out, exist_ok=True)
    a_files, b_files = load_sections(a_folder), load_sections(b_folder)
    common = sorted(set(a_files) & set(b_files))
    if not common:
        sys.exit(f"No section number is in both folders ({len(a_files)} images in A, {len(b_files)} in B)")
    print(f"Sections in both builds: {len(common)}; "
          f"in one only: {', '.join(map(str, sorted(set(a_files) ^ set(b_files)))) or 'none'}")

    def prepare(section):
        """Both images on one canvas with room to shift, scaled over their tissue; and the tissue masks."""
        ia = np.asarray(Image.open(a_files[section]).convert('F'))
        ib = np.asarray(Image.open(b_files[section]).convert('F'))
        size = (max(ia.shape[0], ib.shape[0]), max(ia.shape[1], ib.shape[1]))
        pa, pb = np.zeros((2 * size[0], 2 * size[1]), np.float32), np.zeros((2 * size[0], 2 * size[1]), np.float32)
        pa[:ia.shape[0], :ia.shape[1]], pb[:ib.shape[0], :ib.shape[1]] = ia, ib
        ta, tb = tissue(pa, ia.shape), tissue(pb, ib.shape)
        return standardise(pa, ta), standardise(pb, tb), ta, tb, size

    rows = []
    for section in common:
        za, zb, ta, tb, _ = prepare(section)
        if not ta.any() or not tb.any():
            print(f"{section}: no tissue in {'A' if not ta.any() else 'B'}; skipped")
            continue
        shift, strength = find_shift(za, zb)
        aligned = ta & np.roll(tb, tuple(-shift), axis=(0, 1))
        rows.append(dict(section=section, dy=int(shift[0]), dx=int(shift[1]), peak=round(float(strength)),
                         r_aligned=round(pearson(za, np.roll(zb, tuple(-shift), axis=(0, 1)), aligned), 3)))
    if not rows:
        sys.exit("No section has tissue in both builds")

    # A change that moves the whole volume (another center section, other volume bounds) moves every section alike.
    frame = np.median([[r['dy'], r['dx']] for r in rows], axis=0).round().astype(int)
    print(f"Whole-volume shift of B against A (Y, X): {frame[0] * ds}, {frame[1] * ds} px at full resolution")
    print("Section  moved (px)  (Y, X)          r here  r aligned  peak")
    for r in rows:
        # Both images with the whole-volume shift taken out: what an annotator would see change.
        za, zb, ta, tb, size = prepare(r['section'])
        zb, tb = np.roll(zb, tuple(-frame), axis=(0, 1)), np.roll(tb, tuple(-frame), axis=(0, 1))
        r['r_here'] = round(pearson(za, zb, ta & tb), 3)
        r['moved_y'], r['moved_x'] = int(r['dy'] - frame[0]) * ds, int(r['dx'] - frame[1]) * ds
        r['moved'] = round(float(np.hypot(r['moved_y'], r['moved_x'])))
        yx = f"({r['moved_y']}, {r['moved_x']})"
        print(f"{r['section']:>7}  {r['moved']:10}  {yx:<14}  {r['r_here']:6.2f}  {r['r_aligned']:9.2f}  {r['peak']:4}")
        diff = np.where(ta & tb, np.abs(za - zb), 0)[:size[0], :size[1]]
        Image.fromarray((np.clip(diff / 4, 0, 1) * 255).astype(np.uint8)).save(
            os.path.join(out, f"diff_{r['section']}.png"))
    with open(os.path.join(out, 'moves.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
```

## 2. Run it

```bash
python3 compare_volume_builds.py "$A/Registered" "$B/Registered" 32 /tmp/compare-volume
```

Give the downsample of the images you compare, and an output folder outside both volumes. It writes there:

| File | What it holds |
|---|---|
| `moves.csv` | One row per section: the shift found at the image's downsample (`dy`, `dx`), `peak`, the two correlations, and the move in full-resolution pixels. Open it in a spreadsheet to plot `moved` against section number. |
| `diff_<section>.png` | How much the two builds differ at each pixel where both have tissue, once the whole-volume shift is out: black where they agree, white where they differ by four standard deviations or more. |

## 3. Read the result

On a test volume of five sections (693 to 697, center 695), build B registered section 697 onto 695 in place of
696, with everything else unchanged:

```text
Sections in both builds: 5; in one only: none
Whole-volume shift of B against A (Y, X): 32, 0 px at full resolution
Section  moved (px)  (Y, X)          r here  r aligned  peak
    693           0  (0, 0)            0.99       0.99   604
    694           0  (0, 0)            0.99       0.99   629
    695           0  (0, 0)            0.98       0.98   644
    696           0  (0, 0)            0.99       0.99   632
    697        1944  (-1824, 672)      0.05       0.02     9
```

Sections 693 to 696 did not move. Section 697 has a peak of 9 and `r aligned` near 0: in B it is rotated by a
different angle, so the shift on its line means nothing (step 4). The whole-volume shift of 32 px is one pixel at
downsample 32: 697's new footprint changed the volume's bounds.

The same capture built by two releases of the published Nornir image gave 0 for every section, `r here` 1.00 and a
peak of 667, as a build against itself does: the images were the same.

| Output | What it says |
|---|---|
| `Sections in both builds` / `in one only` | A section in one build only was added, removed or marked missing between the builds. |
| `Whole-volume shift` | How far build B put the whole stack: the median of the sections' shifts. Other volume bounds move every section alike; that changes no section against its neighbours, and the script takes it out before the per-section moves. |
| `moved (px)`, `(Y, X)` | How far that section moved in B once the whole-volume shift is out, in full-resolution pixels: a multiple of the downsample. On RC1, 1 px is 2.18 nm. |
| `r here` | The correlation of the two images once the whole-volume shift is out, from -1 to 1. 1: the same tissue in the same place. |
| `r aligned` | The same after B's image is also moved back by that section's shift. Higher than `r here`: the section moved as a whole. Low even when aligned: the section was rotated or warped differently, or it is not the same tissue. |
| `peak` | How far the best shift stands above every other shift. On the test volume: in the hundreds for the same tissue, and below 20 when a section was rotated. With a low peak, the `moved` value means nothing. |

## 4. Act on what you found

- **Every section 0, `r here` near 1:** the builds place the tissue alike; B can replace A.
- **Moves that start at one section and carry on to the end of the volume on that side of the center:** the pair
  between the first moved section and its control changed, and every section registered through it moved with it.
  Compare that pair in both builds ([Find bad section pairs](find-bad-section-pairs.md),
  [Compare two builds of one section side by side](compare-two-builds-of-one-section-side-by-side.md)) and keep the
  better one.
- **One section moved and its neighbours did not:** that section's own pair changed, and nothing is registered
  through it (a damaged section, or the end of the chain).
- **A low `peak` and `r aligned` near 0 on one section:** B rotated or warped that section differently. Open
  `diff_<section>.png` and both images, and check that pair as above.
- **A low `peak` on every section:** the builds are in different frames, as after a move of the center section (on
  the test volume every peak was below 20 and `r here` about 0.1). This comparison does not apply; see
  [Choose or change the center section](choose-or-change-the-center-section.md).

Compare a move with the size of what is traced there: on RC1, 100 px is about 0.2 µm, the width of a thin process.
Sections that moved that far carry annotations that are no longer on their structure if B replaces A. Read
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) before you
publish B, and [Update volume positions](update-volume-positions.md) after.

<!-- media wanted: test volume section 697 at downsample 32 from builds A and B side by side, with its diff image, to show a section B rotated differently. -->

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `No section number is in both folders (<n> images in A, <m> in B)` | A folder is not a `Registered` folder, or the exports have other names. | Use `$VOL/Registered`, or the folder `ExportImages` wrote. |
| `No section has tissue in both builds` | The images are empty, or one flat value. | Check the folders; open one image. |
| `<section>: no tissue in A` (or `B`) | That build's image of the section holds no tissue: the section is not placed. | [Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md). |
| Most sections moved by the same amount and a few did not | The median fell on the moved sections, because more than half moved. | Read the moves against each other: the few that "moved" are the ones that kept their place. |
| Moves of one downsample pixel that come and go between neighbouring sections | The images are too coarse for this comparison. | Export both builds at 16 or 8 and compare again. |
