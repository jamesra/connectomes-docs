---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cmp_intensity.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - Viking-Net4.8:Clients/VolumeModel/Section.cs
  - Viking-Net4.8:Clients/VolumeModel/TileGridMapping.cs
  - Viking-Net4.8:Clients/VolumeModel/TileGridMappingBase.cs
  - Viking-Net4.8:Clients/VolumeModel/TileGridToVolumeMapping.cs
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (<Section Path>, <Tileset name path>, <Level Downsample GridDimX GridDimY>, <Scale>; 2026-12-06)"
  - "RC1 tiles:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/<channel>/VikingTEM/Tileset/<level>/X<col>_Y<row>.png (2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations X, Y, VolumeX, VolumeY, Z, Radius of labelled cells on the CMP sections; Scale(); 2026-12-06)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: CMP sections every 30 sections and capstones; display processing; isodata and K-means classes)"
  - "Papers:27447117.pdf (Lauritzen et al. 2016, J Comp Neurol: every RC1 neuron with a soma classified by its molecular signature)"
---

# Export molecular (CMP) channel intensities per cell

Write, for each RC1 cell you name, the strength of each molecular ({term}`CMP`) channel inside its soma, as a table
you can use as evidence for the cell's type. The script reads the public channel tiles and OData service; no account
and no Viking.

## What the numbers are

RC1 has a light-microscope section probed for one small molecule about every 30 sections, and a capstone at each end
probed for several (Anderson et al. 2011). Which molecule is on which section is in the table of [View the
molecular channels](view-molecular-channels.md), "Which RC1 sections carry colour"; section 131 also has a taurine
channel that Viking does not draw by default, and the script samples it too. A soma about 10 µm across crosses
several of these sections, so most cells with a soma in the volume can be sampled on two to five channels.

For every cell, on every CMP section its soma crosses, the script:

1. takes the cell's largest location on that section (its soma profile), if its radius is at least 2 µm;
2. reads the channel's tiles under a disc of 0.6 times that radius around the location's centre: the core of the
   soma, away from its membrane and from the blur of the optical image (one pixel is about 70 nm);
3. averages those pixels (`Mean`, 0 to 255) and ranks the mean against every tissue pixel of the same section and
   channel (`Percentile`).

Use `Percentile`, and compare cells **within one channel**. The optical images were contrast-stretched and
sharpened for display, section by section (Anderson et al. 2011), so a raw grey value says nothing about a
concentration, and 150 on one section is not 150 on another. A percentile says how this soma ranks among the
section's tissue: a cell rich in GABA ranks near the top of a GABA section. Somata are usually brighter than the
neuropil around them, so a middling percentile is not "negative": read it against other classes, as in the figure
below.

## Get the table for a few cells

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas pillow matplotlib
   ```

2. Download {download}`cmp_intensity.py <../../media/scripts/cmp_intensity.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it with the cell numbers, here two AII amacrine cells, two rod bipolar cells and two GABAergic amacrine
   cells:

   % check: run
   ```console
   python cmp_intensity.py --cells 476 514 264 349 115 174 --out .
   ```

   It downloads the volume file, the soma locations and the tiles it needs (under a minute), prints one row per cell
   and writes `rc1_cmp_samples.csv` (one row per cell, section and channel) and `rc1_cmp_cells.csv` (one row per
   cell, the median percentile of each channel over its sections).

On 2026-12-06 the AII cells ranked about 75 on glycine (section 30) and about 30 on GABA (sections 58 and 61); the
GABAergic amacrine cells (`yAC`) about 90 on GABA; the rod bipolar cells below 40 on both. That is the textbook
signature of each class: AII cells are glycinergic, `yAC` cells GABAergic, bipolar cells carry glutamate
([Webvision](https://www.webvision.pitt.edu/)).

For a whole class, give its label instead (repeat `--label` for several) and add `--figure`:

% check: skip runs for about 15 minutes over about 1,200 cells; the figure below shows its output
```console
python cmp_intensity.py --label "GAC Aii" --label RodBC --label yAC --label "yAC Ai" --label GAC --label CBa --label GC --out . --figure
```

```{figure} ../_static/figures/cmp-intensity/rc1_cmp_cells.png
:alt: Four strip plots stacked top to bottom, one per channel (AGB, GABA, glycine, taurine), sharing a horizontal axis of soma percentile. Each plot has one row per cell label with one marker per cell; every label keeps its colour and marker shape in all plots. Labels separate by channel, for example yAC high in GABA and ganglion cells lowest in taurine. Numbers in the text version below.
:width: 90%

The soma percentile of each sampled cell, per channel and label, from
`cmp_intensity.py --label "GAC Aii" --label RodBC --label yAC --label "yAC Ai" --label GAC --label CBa --label GC
--figure` (RC1 tiles and OData, 2026-12-06). Channels sampled on only one class (glutamate, glutamine, aspartate:
ganglion cells on section 371) are in the table, not drawn.
```

Text version: Four strip plots stacked top to bottom, one per channel (AGB, GABA, glycine, taurine), sharing a horizontal axis of soma percentile from 0 to 100. Each plot has one row per label (yAC Ai, yAC, RodBC, GC, GAC Aii, GAC, CBa) with one marker per cell; each label keeps its colour and marker shape in every plot. In the GABA plot the yAC and yAC Ai cells sit together between about 70 and 95, the ganglion cells spread from 30 to 90, and every other label lies mostly below 65. In the glycine plot the GAC and GAC Aii cells sit mostly between 70 and 93, the rod bipolar cells between 3 and 35, and the others in between. In the AGB plot the ganglion cells and CBa cells sit high, from 60 to 92, and the yAC Ai cells low, from 18 to 50. In the taurine plot the ganglion cells sit lowest, from 5 to 15.

The labels separate as their names say: `yAC` and `yAC Ai` (γ+, GABAergic) rank high on GABA, `GAC` and `GAC Aii`
(G+, glycinergic) high on glycine (Anderson et al. 2011). A few cells sit far from the rest of their label, for
example AII cells below 40 on glycine. Open those in Viking: the label may be wrong, the soma location may be off,
or the cell may be the exception worth a look.

`--label` keeps the label exactly as typed. The OData service ignores case, so its query for `CBa` also returns the
cell labelled `Cba`; the script leaves that cell out. Add `--label Cba` to take it too.

## Read the table

`rc1_cmp_samples.csv`:

| Column | Means |
|---|---|
| `Cell` | Cell ID, as in Viking ([Find a cell](find-a-cell.md)) |
| `Location` | The soma location sampled; open it in Viking to see the circle that was used |
| `Section` | The CMP section |
| `Channel` | The molecule: `GABA`, `Glycine`, `Glutamate`, `Glutamine`, `Taurine`, `Aspartate`, or `AGB` (an activity marker: it enters neurons through open channels) |
| `Radius_um` | Radius of the soma location |
| `Pixels` | Pixels averaged (about 70 nm each) |
| `Mean` | Mean grey value, 0 to 255; display units, not comparable across sections |
| `Percentile` | Rank of `Mean` among the section's tissue pixels, 0 to 100 |

`rc1_cmp_cells.csv` has one row per cell: `Label`, the `Sections` sampled, and one column per channel with the
median `Percentile` over the cell's sections. A blank means the soma did not cross a section with that channel.

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from cmp_intensity import cmp_samples

samples = cmp_samples([476, 115])
print(samples[["Cell", "Section", "Channel", "Percentile"]])
```

`cmp_samples(cells, min_radius_um=2.0, core=0.6)` returns the samples table. `--min-radius` and `--core` set the
same two numbers on the command line.

## How the sampling finds the soma

Each CMP section's channel images are served as a tile pyramid listed in the volume file
(`SliceToVolume.VikingXML`) as a `<Tileset>` of that section. A tile's address is the volume folder, the section's
`Path`, the tileset's `path`, the level and the tile's column and row:

```text
https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/0058/GABA/VikingTEM/Tileset/032/X007_Y007.png
```

The tiles are 256 pixels square; at level 32 one pixel covers 32 pixels of the section's mosaic. They are in the
section's own **mosaic** space: Viking warps them into the volume with the section's volume transform, exactly as it
warps the electron micrographs. A location's `X` and `Y` (mosaic space) therefore fall on the right spot in the
channel image with no transform; its `VolumeX` and `VolumeY` do not (on section 184 they are a median 15 µm
away). Checked on 2026-12-06 by correlating the soma positions of GABAergic and other labelled cells with the GABA,
glycine and AGB images of sections 184, 30 and 90: the match peaked at zero offset in mosaic coordinates and was
absent in volume coordinates.

## What you cannot get from the public data

- **Glutamate, glutamine and aspartate in the inner nuclear layer.** These channels exist only on the capstone
  sections. Section 0 (all six channels) is an optical section with no electron micrograph and almost no annotations; Viking shows it over section 1 by warping it through section 0's own transform, which the script does
  not reproduce. Section 371 is in the ganglion cell layer. So bipolar and amacrine cell somata have GABA, glycine,
  AGB and taurine only.
- **Processes.** The CMP sections in the middle of the volume (152 to 277) cross the inner plexiform layer: mostly
  processes, few somata. Their
  profiles are a few pixels wide at 70 nm per pixel, so a mean over them mixes in the neighbours. The script skips
  locations under `--min-radius`; lowering it below about 1 µm gives numbers you should not trust.
- **Concentrations.** The served images are 8-bit display images, contrast-stretched and sharpened. The raw optical
  data and the classification the lab made from them (isodata and K-means clustering of the channel values,
  Anderson et al. 2011; Lauritzen et al. 2016) are not public; the paper says the raw optical data are available
  on request.
- **Cells whose soma is outside the volume or not drawn.** A cell needs a location of at least `--min-radius` on a
  CMP section. A cell whose soma lies above the first section or below the last has none.

## Limits

- **Registration.** In the check above the channel images matched the annotations to within about 300 nm, far
  below a soma's radius. The 0.6 core keeps the disc inside the soma.
- **Outlines are treated as circles.** A soma drawn as an outline is sampled with a disc of the radius of a circle
  of the same area, around its centre. For a strongly non-round soma, check the `Location` in Viking.
- **Type evidence, not a type.** A channel ranks a cell; it does not label it. Combine it with shape and partners,
  and keep the evidence that defines a type apart from the evidence that tests it ([Clustering cells into types,
  and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).

Record the date and the cells you queried ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `none of the <n> cells has a soma profile of radius >= 2 µm on a CMP section` | No soma location crosses a CMP section | Check the cell's sections in Viking; a cell with its soma outside the volume cannot be sampled |
| `error: give --cells or --label` | No cells named | Give cell IDs after `--cells` or a label after `--label` |
| A cell is missing from `rc1_cmp_cells.csv` | Its soma does not cross a CMP section, or its locations there are smaller than `--min-radius` | Expected; see above |
| `ModuleNotFoundError: No module named 'compare_cell_class'` | The shared script is not in the folder | Download both scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The tile or OData server is busy | Run again; tiles already read are not kept between runs |

## References

- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
  CMP sections in RC1, their display processing, and the molecular classes.
- Lauritzen JS, Sigulinsky CL, Anderson JR, et al. (2016) Rod-cone crossover connectome of mammalian bipolar
  cells. *Journal of Comparative Neurology*. [doi:10.1002/cne.24084](https://doi.org/10.1002/cne.24084). Every
  RC1 neuron with a soma classified by its molecular signature.
