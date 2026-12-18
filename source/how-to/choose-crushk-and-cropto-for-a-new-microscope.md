---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ImportMRC: -CrushK default 2.5, -CropTo default 0, -NoCrush; ImportIDoc: -CrushK, no -CropTo)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/noise_crush.py (estimate_noise_sigma: Haar HH subband of the centre 2048 pixels, MAD / 0.6745; section_sigma: median of the sampled tiles; make_crush_params: step = max(1, round(k * sigma)), offset 0 for unsigned data, 8 bits when the largest code fits, else 16-bit storage; crush: floor((count - offset) / step); uncrush: the middle of the step)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (GetSectionNoise: up to 16 tiles spread over the section, gain-corrected, cached in Histogram-<n>.noise.json; 'sampled tiles have no measurable noise' message; CropToForImport and CropBorderForFrame and their error messages; ResolveCrushMode: 'Crush mismatch: crush step <a> -> <b>' cleans the filter)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (ToMosaic: 'Crushing section <n>: sigma ... counts, step ..., offset ..., <b>-bit codes'; crop_tile; CreateMosaic: the cropped tile's origin moves by the border; the noise and gains are measured on cropped tiles; a change of crop changes the gains variant; _clean_if_crop_border_changed (f8be529): 'Section <n>: re-exporting the tiles and Stage.mosaic because the crop border changed from <a> to <b>' for the filter the import writes (Quantized, or Raw8 with -NoCrush), 'Locked filter keeps tiles exported with a crop border of <a>, not <b>: <path>')"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.40, CPU, MQTT off, on a copy of SmallMouse section 2: ImportMRC, then again with -CropTo 4080 ('re-exporting ... from 0 to 8', tiles 4080 x 4080 after), and with the Quantized filter locked and another -CropTo"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/MRC/SmallMouse (sections 1 and 2, 16 frames of 4096 x 4096, mode 1, 2.176 nm). The script below on both stacks; ImportMRC with -CrushK 1, 1.5, 2.5 and 4 (section 1 level-1 sizes measured with du); ImportMRC with and without -CropTo 4080, each followed by TEMBuild (exit 0 both), median overlap NCC read from Translated_Prune_TranslateReport.json; a re-import with another -CrushK ('Crush mismatch') and with -CropTo added ('Tile gains changed ...: the section is crushed again', tiles 4080 x 4080 after). The test data are not tissue from an example volume"
  - "Not rehearsed: a -NoCrush import whose -CropTo is changed, a camera with a non-square frame, an .idoc capture"
---

# Choose -CrushK and -CropTo for a new microscope

Measure the camera noise and the frame border on one section from a new microscope or camera, and pick the two
import settings that depend on them before the first volume is imported.

Both settings change what every later step sees, and both are fixed for a section once it is imported (changing
them means importing again and rebuilding):

- **`-CrushK`** sets how finely the grey values are stored. Import measures the camera's noise (sigma, in counts)
  and stores each pixel as a code: its count divided by a step of `-CrushK` times sigma, rounded down. A viewer reads
  back the middle of the step. The rounding adds noise of its own, so the step decides how faint a difference
  between a membrane or a synaptic density and the cytoplasm beside it survives in the stored image. Background:
  [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md). {term}`TEMImport` takes the same `-CrushK` for
  `.idoc` captures; the script below reads only `.mrc` stacks.
- **`-CropTo`** ({term}`MRC` stacks only; `TEMImport` has no such option) cuts the same number of pixels off every side of
  each frame. Some cameras write a band at the frame edge that is not tissue. Left in, mosaic registration compares
  that band with the neighbouring tile as if it were tissue.

A new microscope usually also needs an edited copy of the build scripts ({ref}`tem-scripts-adapt`).

## Before you start

- One `.mrc` stack from the new microscope, of tissue typical of the series, in `CAP`.
- A shell in the {term}`build appliance` ([Run the build appliance](run-the-build-appliance.md)) and a scratch folder for a
  trial volume in `TRIAL`.

## 1. Measure one stack

Save this as `measure_mrc_frames.py`. It only reads the stack.

% check: skip needs an MRC stack from a microscope
```python
"""Measure the noise and the frame border of one SerialEM MRC stack, to choose -CrushK and -CropTo.

Usage: python3 measure_mrc_frames.py <stack.mrc> [--frames 4] [--edge 16]

Reads only the stack (no Nornir import needed). Prints, for a few frames spread over the stack: the detector noise
sigma, measured as the import measures it; the brightness of the outermost rows and columns against the middle of
the frame; then what each -CrushK would store, and the -CropTo that removes the border it found.
"""
import struct
import sys

import numpy as np

DTYPES = {0: np.uint8, 1: np.int16, 6: np.uint16}  # MRC modes SerialEM writes for camera frames


def read_header(path):
    with open(path, 'rb') as f:
        h = f.read(1024)
    endian = '>' if struct.unpack('<I', h[0xD4:0xD8])[0] == 17 else '<'
    nx, ny, nz, mode = struct.unpack(endian + '4I', h[0:16])
    mx, my, _ = struct.unpack(endian + '3I', h[0x1C:0x28])
    cx, cy, _ = struct.unpack(endian + '3f', h[0x28:0x34])
    (ext,) = struct.unpack(endian + 'I', h[0x5C:0x60])
    return dict(endian=endian, nx=nx, ny=ny, nz=nz, mode=mode, ext=ext, nm=(cx / mx / 10, cy / my / 10))


def read_frame(path, hd, i):
    dtype = np.dtype(DTYPES[hd['mode']]).newbyteorder(hd['endian'])
    offset = 1024 + hd['ext'] + i * hd['nx'] * hd['ny'] * dtype.itemsize
    return np.array(np.memmap(path, dtype=dtype, mode='r', offset=offset, shape=(hd['ny'], hd['nx'])))


def noise_sigma(img, crop=2048):
    """The import's estimator: finest Haar diagonal subband of the centre 2048 pixels, median absolute deviation."""
    h, w = min(img.shape[0], crop) // 2 * 2, min(img.shape[1], crop) // 2 * 2
    y0, x0 = (img.shape[0] - h) // 4 * 2, (img.shape[1] - w) // 4 * 2
    c = img[y0:y0 + h, x0:x0 + w].astype(np.float64)
    hh = (c[0::2, 0::2] - c[0::2, 1::2] - c[1::2, 0::2] + c[1::2, 1::2]) / 2.0
    return float(np.median(np.abs(hh - np.median(hh))) / 0.6745)


def edge_profile(img, edge):
    """Mean of each of the outer *edge* rows or columns, as a fraction of the mean of the frame's middle."""
    middle = float(img[edge:-edge, edge:-edge].mean())
    f = img.astype(np.float64)
    return {
        'top': f[:edge, edge:-edge].mean(axis=1) / middle,
        'bottom': f[-edge:, edge:-edge].mean(axis=1)[::-1] / middle,
        'left': f[edge:-edge, :edge].mean(axis=0) / middle,
        'right': f[edge:-edge, -edge:].mean(axis=0)[::-1] / middle,
    }


def border_width(profile, jump=0.01):
    """Rows or columns from the edge to the largest step in the profile, when that step stands out (else 0).

    A camera border is a band whose brightness changes abruptly where the real frame starts; tissue changes
    gradually. The step must exceed *jump* (1% of the middle's mean) and five times every other step.
    """
    steps = np.abs(np.diff(profile))
    i = int(np.argmax(steps))
    others = np.delete(steps, i)
    if steps[i] > jump and steps[i] > 5 * float(np.max(others)):
        return i + 1
    return 0


def main(argv):
    path = argv[0]
    n_frames = int(argv[argv.index('--frames') + 1]) if '--frames' in argv else 4
    edge = int(argv[argv.index('--edge') + 1]) if '--edge' in argv else 16
    hd = read_header(path)
    if hd['mode'] not in DTYPES:
        sys.exit(f"MRC mode {hd['mode']} is not a camera frame mode this script reads")
    print(f"{path}: {hd['nz']} frames of {hd['nx']} x {hd['ny']}, mode {hd['mode']}, "
          f"{hd['nm'][0]:.3f} x {hd['nm'][1]:.3f} nm per pixel")

    frames = sorted({round(float(i)) for i in np.linspace(0, hd['nz'] - 1, min(n_frames, hd['nz']))})
    sigmas, widths, samples = [], [], []
    for i in frames:
        img = read_frame(path, hd, i)
        s = noise_sigma(img)
        sigmas.append(s)
        prof = edge_profile(img, edge)
        w = {side: border_width(p) for side, p in prof.items()}
        widths.append(max(w.values()))
        samples.append(img[::4, ::4].ravel())
        print(f"frame {i}: mean {img.mean():.0f}, sigma {s:.1f} counts, border (top/bottom/left/right) "
              f"{w['top']}/{w['bottom']}/{w['left']}/{w['right']} px")
        for side, p in prof.items():
            print(f"  {side:6s} outer {edge} px, edge first: " + ' '.join(f'{r:.2f}' for r in p))

    sigma = float(np.median([s for s in sigmas if s > 0])) if any(s > 0 for s in sigmas) else 0.0
    values = np.concatenate(samples)
    lo, hi = np.quantile(values, [1e-4, 1 - 1e-4])
    signed = np.issubdtype(np.dtype(DTYPES[hd['mode']]), np.signedinteger)
    offset = min(0, int(np.floor(lo))) if signed else 0
    test = read_frame(path, hd, frames[len(frames) // 2]).astype(np.int64)
    print(f"\nsection sigma (median of frames) {sigma:.1f} counts; 0.01%-99.99% of pixels: {lo:.0f} to {hi:.0f}")
    print("CrushK  step  codes in that range  stored in  added noise (x sigma)  noise after crush (x sigma)")
    for k in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0):
        step = max(1, round(k * sigma))
        codes = int((hi - offset) // step) - int(max(0.0, lo - offset) // step) + 1
        bits = 8 if int(max(0.0, values.max() - offset) // step) <= 255 else 16
        back = (np.clip(test - offset, 0, None) // step) * step + step / 2.0 + offset
        added = float(np.std(back - test)) / sigma if sigma else 0.0
        print(f"{k:6.1f}  {step:4d}  {codes:19d}  {bits:2d}-bit     {added:20.2f}  {np.hypot(1.0, added):27.2f}")

    width = max(widths)
    if width:
        print(f"\nborder: {width} px on the worst side; -CropTo {hd['nx'] - 2 * width} removes it from every side")
    else:
        print("\nborder: none found; leave -CropTo out")


if __name__ == '__main__':
    main(sys.argv[1:])
```

Run it on one stack:

```bash
python3 measure_mrc_frames.py "$CAP/0001/1.mrc"
```

The test stack printed (two of the four frames shown):

```text
cap/0001/1.mrc: 16 frames of 4096 x 4096, mode 1, 2.176 x 2.176 nm per pixel
frame 0: mean 4768, sigma 91.9 counts, border (top/bottom/left/right) 8/0/8/8 px
  top    outer 16 px, edge first: 0.95 0.95 0.95 0.95 0.95 0.95 0.95 0.95 0.98 0.97 0.97 0.97 0.98 0.97 0.97 0.97
  bottom outer 16 px, edge first: 1.03 1.03 1.03 1.03 1.03 1.03 1.03 1.03 1.01 1.00 1.00 1.00 1.01 1.00 1.01 1.01
  left   outer 16 px, edge first: 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.96 0.96 0.96 0.96 0.96 0.96 0.96 0.97
  right  outer 16 px, edge first: 1.02 1.02 1.02 1.02 1.02 1.02 1.02 1.02 1.00 1.00 1.00 1.00 1.00 1.00 1.00 1.00
frame 5: mean 4631, sigma 92.7 counts, border (top/bottom/left/right) 8/0/8/8 px
  top    outer 16 px, edge first: 1.00 1.00 1.00 1.00 1.00 1.00 1.00 1.00 1.03 1.02 1.02 1.02 1.02 1.02 1.02 1.02
  bottom outer 16 px, edge first: 1.03 1.03 1.03 1.03 1.03 1.03 1.03 1.03 1.01 1.00 1.00 1.00 1.00 1.00 1.00 1.00
  left   outer 16 px, edge first: 0.07 0.07 0.07 0.07 0.07 0.06 0.06 0.06 1.02 1.02 1.02 1.02 1.02 1.02 1.03 1.03
  right  outer 16 px, edge first: 0.95 0.95 0.95 0.95 0.95 0.95 0.95 0.95 0.97 0.97 0.97 0.97 0.97 0.97 0.97 0.97
...

section sigma (median of frames) 92.3 counts; 0.01%-99.99% of pixels: 242 to 6903
CrushK  step  codes in that range  stored in  added noise (x sigma)  noise after crush (x sigma)
   1.0    92                   74  16-bit                     0.29                         1.04
   1.5   138                   50   8-bit                     0.43                         1.09
   2.0   185                   37   8-bit                     0.58                         1.16
   2.5   231                   29   8-bit                     0.72                         1.23
   3.0   277                   25   8-bit                     0.87                         1.32
   4.0   369                   19   8-bit                     1.15                         1.53

border: 8 px on the worst side; -CropTo 4080 removes it from every side
```

## 2. Choose -CropTo from the border

Read the four profiles of each frame. Each number is one row or column, from the edge inward, as a fraction of the
brightness of the frame's middle. Tissue changes gradually; a camera border is a band of rows or columns that are
all alike and then change abruptly where the real image starts. In the test stack every frame has an 8-pixel band:
near black on one side (`0.06`), a few per cent off on the others, then a step.

- **A band on any side:** `-CropTo` is the frame size less twice the widest band, here `4096 - 2 x 8 = 4080`. The
  script prints it. The crop is the same on all four sides, so the frame and the target must differ by an even number
  of pixels.
- **No band:** leave `-CropTo` out.

What `-CropTo` does to the section:

- Every frame larger than the target loses the band on each side; frames already that size, or smaller, are left as
  they are. So one setting serves a series that mixes frame sizes.
- Each tile's place in the {term}`stage` {term}`mosaic` moves by the band width, so the tissue stays where it was.
  Neighbouring tiles overlap by twice the band less (in the test, about 863 rather than 879 pixels).
- The noise and the tile brightness gains are measured on the cropped tiles.

On the test data, cropping the 8-pixel band raised the median match score of overlapping tiles in the mosaic's
translate step (NCC, 1 is a perfect match) from 0.911 to 0.971 on section 1 and from 0.880 to 0.962 on section 2. A
higher score means the tiles were placed on tissue that continues across the seam, not on the band.

## 3. Choose -CrushK from the noise

The table shows what each `-CrushK` would store for this stack:

| Column | Meaning |
|---|---|
| `step` | Counts per stored code: `-CrushK` x sigma, rounded. |
| `codes in that range` | How many codes cover all but the darkest and brightest 0.01% of pixels. |
| `stored in` | 8-bit tiles when the brightest pixel's code fits in 8 bits, else 16-bit tiles (twice the size). |
| `added noise` | The noise the rounding adds, in sigmas, measured on one frame. |
| `noise after crush` | The noise a stored pixel carries, camera plus rounding, in sigmas. |

At the default 2.5 a stored pixel carries about 1.23 times the camera's own noise. The level-1 tiles of test section
1 (16 frames, a 537 MB stack) took, with each setting:

| `-CrushK` | 1 | 1.5 | 2.5 | 4 |
|---|---|---|---|---|
| Step (counts) | 93 | 139 | 232 | 371 |
| Codes | 9-bit, stored as 16-bit | 8-bit | 8-bit | 8-bit |
| Level-1 tiles | 130 MB | 92 MB | 72 MB | 58 MB |

How to choose:

- **Keep 2.5** when the dark structures you trace sit several steps below the background. In the test stack the
  darkest 1% of a frame (membranes, densities, stain) lay about 5 steps below the median at 2.5.
- **Lower it (1.5 or 2)** when they sit only a step or two below: a low-dose capture, a light stain. Each stored pixel
  then stays closer to the camera's counts, at the cost of larger tiles. Find the counts of a membrane and the
  cytoplasm beside it by opening one frame in IMOD (`3dmod`) or Fiji and compare their difference with the `step` column.
- **Raising it** only saves disk: it adds noise that tracing, registration and segmentation all see. Free disk in
  other ways first ([Free disk space inside a volume](free-disk-space-inside-a-volume.md)).

A section whose tiles show no measurable noise (overexposed or blank) is stored without loss, at step 1.

## 4. Try the settings on one section

1. Copy one stack into a trial capture folder and import it with the chosen settings:

   ```bash
   mkdir -p "$TRIAL/cap/0001" && cp "$CAP/0001/1.mrc" "$TRIAL/cap/0001/"
   nornir-build ImportMRC "$TRIAL/vol" "$TRIAL/cap" -CropTo 4080 -CrushK 2.5
   ```

2. The log names the step for each section; it matches the table:

   ```text
   Crushing section 1: sigma 92.8 counts, step 232, offset 0, 8-bit codes
   ```

   Import measures sigma on up to 16 frames, after evening out each frame's brightness, so it differs slightly from
   the script's four frames.

3. Check the tiles have the cropped size and every frame arrived
   ([Verify an MRC capture against its imported tiles](verify-an-mrc-capture-against-its-imported-tiles-before-archiving-it.md)).
4. Build the mosaic and read the overlap score:

   ```bash
   TEMBuild "$TRIAL/vol"
   python3 -c 'import json, sys; [print(f, round(json.load(open(f))["median_ncc"], 3)) for f in sys.argv[1:]]' "$TRIAL"/vol/TEM/*/TEM/Translated_Prune_TranslateReport.json
   ```

   To see what the crop gains, import the same stack into a second trial volume without `-CropTo`, build it and
   compare the scores. Then read the {term}`mosaic report` ([Read the mosaic report](read-the-mosaic-report.md)).

## 5. Import the capture

Import the whole capture with the settings you chose
([Import from DM4, MRC or a plain image folder](import-from-dm4-mrc-or-a-plain-image-folder.md)) and write them
down with the volume's records. Use the same settings for every later capture from this microscope, so all sections
of the volume are stored alike.

Changing a setting after the import:

- **`-CrushK`:** import again with the new value. Each section whose step changes is stored again; the log says
  `Crush mismatch: crush step 371 -> 232, ...`. A locked filter keeps its step.
- **`-CropTo`:** import again with the new value. Each section cut with another border is exported again, its tiles
  and its `Stage.mosaic`; the log says
  `Section 2: re-exporting the tiles and Stage.mosaic because the crop border changed from 0 to 8`. This holds for
  `Quantized` and for `-NoCrush` (`Raw8`) sections. A locked filter keeps its tiles, with the warning
  `Locked filter keeps tiles exported with a crop border of 0, not 8: <path>`.

Then rebuild everything built from those sections ([Re-run a build after a change](re-run-a-build-after-a-change.md)).
On an annotated volume, read
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first: a
crop moves every tile of the section.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `-CropTo 4080 cannot be reached symmetrically from a 4095 pixel frame` | The frame and the target differ by an odd number of pixels. | Choose a target that differs by an even number. |
| `-CropTo needs a square frame, not (<w>, <h>)` | The camera writes frames that are not square. | Leave `-CropTo` out and report the frame size to the Nornir maintainers. |
| `-CropTo must not be negative: <n>` | A negative value. | Give the target size in pixels. |
| `<n> of <m> sampled tiles have no measurable noise (overexposed, clipped or blank); ...` | Some sampled frames are blank or saturated. | Nothing, when the others are tissue. When all are, the section is stored at step 1; check the capture. |
| `MRC mode <n> is not a camera frame mode this script reads` | The stack holds floating-point or complex values, not camera counts. | Measure a stack straight from the camera. A floating-point stack quantizes to few grey levels: import it with `-NoCrush` instead, and choose no `-CrushK`. |
| `-CameraBpp 14 is not allowed with crush imports; it is only valid with -NoCrush. Crushed codes come from the measured noise and the raw counts, so a camera bit depth is unnecessary when crushing.` | `-CameraBpp` without `-NoCrush`. Quantizing never uses it. | Leave `-CameraBpp` out. |
