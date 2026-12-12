---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/colorblind_check.py (models, panel layout, --out, the daltonlens import message)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (gate 8 Accessible; gate 6 Readable; Media)
  - connectomes-docs:.cursor/skills/docs-improve-loop/categories.md (Colour-blind-unfriendly UI)
  - connectomes-docs:media/manifest.json (cell-network/rc1_cell180_partners.png, stratification/rc1_CBb3_CBb4_CBb5_CBb6_strata.png)
  - connectomes-docs:media/scripts/nornir_contrast_figures.py (Okabe-Ito colours, line width and style as well as colour)
  - connectomes-docs:media/scripts/anim_common.py (magenta/green overlay instead of red/green)
  - "daltonlens 0.1.5 (PyPI, MIT): simulate.Simulator_Machado2009, Simulator_Brettel1997 and their docstrings"
  - "Machado GM, Oliveira MM, Fernandes LAF (2009). A physiologically-based model for simulation of color vision deficiency. IEEE Trans Vis Comput Graph 15(6):1291-1298"
  - "Brettel H, Viénot F, Mollon JD (1997). Computerized simulation of color appearance for dichromats. J Opt Soc Am A 14(10):2647-2655"
  - "Checked 2026-12-07: script run on the two figures above, sheets inspected"
---

# Check a figure for colour-blind readers

Make a sheet that shows a figure or screenshot as readers with each of the three kinds of dichromacy see it, and
check that the figure still says what it means.

The site's accessibility gate
([gates.md](https://github.com/jamesra/connectomes-docs/blob/main/.cursor/skills/docs-improve-loop/gates.md), gate 8)
asks two things of every figure, movie still and UI screenshot:

- **Colour never carries a meaning alone.** Classes, line kinds and markers also differ in shape, line style, label
  or panel.
- **It passes a colour-vision simulation** for deuteranopia, protanopia and tritanopia.

A figure that fails hides data from some readers: two synapse types or two cell classes that look the same are a
wrong reading of the circuit, not a cosmetic problem. `media/scripts/colorblind_check.py` makes the simulation.

## Make the sheet

1. **Install the simulator** in the Python you use for the media scripts (it brings NumPy and Pillow):

   ```bash
   pip install daltonlens
   ```

2. **Fetch the published figures**, if the figure you check is already on the site. They are not in git;
   `fetch_media.py` downloads them into `source/_static/figures/`:

   ```bash
   python scripts/fetch_media.py
   ```

3. **Run the check** on one or more PNG files. Put the output outside the repository:

   ```bash
   python media/scripts/colorblind_check.py source/_static/figures/cell-network/rc1_cell180_partners.png --out <folder>
   ```

   It prints the path of each sheet it writes, `<folder>/<name>_cvd.png`. Check a new figure before you upload it:
   give the script the file your figure script wrote.

4. **Look at the sheet.** The original is top left; the other panels show the image with no green cones
   (deuteranopia), no red cones (protanopia) and no blue cones (tritanopia). For every distinction the caption or
   legend asks the reader to make, find it in all four panels.

## What the sheet shows

```{figure} ../_static/figures/colorblind-check/rc1_cell180_partners_cvd.png
:alt: Four copies of the RC1 cell 180 partner diagram. In the original, inputs are orange dashed arrows, gap junctions green dotted lines and outputs blue solid arrows. With deuteranopia and protanopia the orange and green turn olive and grey; with tritanopia they turn pink and teal. In every copy the three kinds remain distinct by line style: dashed, dotted, solid.
:width: 100%

The partner diagram of RC1 cell 180 from [Analyze a cell network](../tutorials/analyze-a-cell-network.md), checked
with `python media/scripts/colorblind_check.py source/_static/figures/cell-network/rc1_cell180_partners.png --out <folder>`
on 2026-12-07. It passes: the colours shift, but dashed, dotted and solid lines still tell the three link kinds apart.
```

The same check on the stratification figure of
[Measure a cell's stratification profile](measure-a-cells-stratification-profile.md) also passes, for another
reason: with deuteranopia CBb5 and CBb6 both turn grey, but each class has its own panel with its name above it, so
no reader has to match a colour to a class.

A figure fails when two things the reader must tell apart become the same colour and nothing else separates them,
for example red and green dots for two classes in one scatter plot.

## Fix a figure that fails

Change the figure script, not the image, and check the new output again:

| Problem | Fix used on this site |
|---|---|
| Two classes or kinds differ only in colour | Add a second cue: line style or width (`nornir_contrast_figures.py`), marker shape, a direct label, or one panel per class. |
| Red against green | Use the Okabe-Ito colours (`nornir_contrast_figures.py`, `site_icons.py`) or a viridis-family map. |
| A two-colour overlay of two images | Magenta and green, not red and green (`anim_common.py`, `nornir_pipeline_figures.py`). |
| A UI screenshot (Viking, Pyre, the dashboard) fails | Don't recolour the screenshot. Report the tool's colours to the tool's owner as a colour-blind mode proposal (see "Colour-blind-unfriendly UI" in the docs loop's [categories.md](https://github.com/jamesra/connectomes-docs/blob/main/.cursor/skills/docs-improve-loop/categories.md)). |

## Which models it uses

Both come from the [DaltonLens](https://github.com/DaltonLens/DaltonLens-Python) package, which implements and
compares the published simulations:

- **Deuteranopia and protanopia:** Machado, Oliveira and Fernandes (2009), *A physiologically-based model for
  simulation of color vision deficiency*, IEEE TVCG 15(6):1291-1298, at full severity.
- **Tritanopia:** Brettel, Viénot and Mollon (1997), *Computerized simulation of color appearance for dichromats*,
  JOSA A 14(10):2647-2655. Machado's model is not accurate for tritanopia, so this panel uses Brettel's.

Full severity is the strongest case of each kind; the script has no severity option.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `colorblind_check: needs daltonlens; run: pip install daltonlens` | The package is not in this Python. | Step 1, in the same environment. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'source/_static/figures/...'` | The site's figures were not fetched, or the path differs from the manifest key. | Step 2; copy the key from `media/manifest.json`. |
| `TypeError: load_default() got an unexpected keyword argument 'size'` | Pillow older than 10.1. | `pip install -U pillow`. |
