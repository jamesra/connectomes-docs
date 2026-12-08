---
page-kind: how-to
sources:
  - connectomes-docs:media/manifest.json (alt of every figure; intro/intro-still.jpg, small-structure/contrast-default.jpg, structure-gallery/ribbon-synapse-tissue.jpg, organelle-gallery/dense-core-vesicle-tissue.jpg, cell-network/rc1_cell410_partners.png)
  - connectomes-docs:source/_ext/pagekind.py (check_alt_text: an image without alt text stops the build)
  - connectomes-docs:media/scripts/intro_movie.py (intro-still.jpg: chapter 2, frame 1; its alt)
  - connectomes-docs:media/scripts/viking_clips/clips/intro-annotation.yaml (cell 410, sections 70 to 76)
  - connectomes-docs:media/scripts/structure_gallery.py (NM_PER_PIXEL 2.176, 720 px panels, 250 nm scale bar on the Tissue panel, ribbon synapse at downsample 1.0)
  - connectomes-docs:media/scripts/small_structure_figures.py (ZOOM_IN_DS 0.4, section 238, scale bar)
  - connectomes-docs:source/explanation/recognise-structures.md (image directive with :alt:)
  - connectomes-docs:source/tutorials/analyze-a-cell-network.md (shortened alt of the cell 410 diagram; counts in the page's tables)
  - connectomes-docs:source/how-to/add-or-replace-a-scripted-figure-on-this-site.md (manifest entry and figure directive)
  - "W3C WAI images tutorial, complex images: https://www.w3.org/WAI/tutorials/images/complex/"
  - "Checked 2026-12-07: alt texts of the built site compared with the manifest by a script; the images above opened and their scale bars measured"
---

# Write alt text and a text version for a tissue figure

Write the alt text of a figure from a volume so that a scientist who can't see it learns what a sighted reader learns:
what the image is, where in which volume, at what scale, what is marked, and what to notice.

A screen reader reads the alt text in place of the image. A reader who can't see an electron micrograph can't measure
it or check a label, so the alt text is their only evidence. Every image needs one: the build stops with
`image '<file>' has no alt text` when it is missing ([Add or replace a scripted figure on this
site](add-or-replace-a-scripted-figure-on-this-site.md) shows where it goes).

## What a scientist needs from the alt text

Write these, in this order, and leave out any that the image doesn't have:

| Part | Example | Why |
|---|---|---|
| What kind of image | "Electron micrograph", "Viking view", "Bar chart", "Six electron micrographs in two rows" | The reader knows what to expect before the details. |
| Volume and section | "RC1 section 238", "RC1 sections 229 to 234" | The reader can open the same place in Viking and check it. |
| Scale | "a field about 1.6 micrometres across", "about 130 nanometres across", "250 nm scale bar" | Size tells a vesicle from a nucleus; without it the description has no scale. |
| What is marked, and how | "labelled C 410", "a green line on the ribbon (ribbon synapse R 6056 on cell 180)", "yellow ticks pointing at the centre" | Structure and cell IDs let the reader look them up. Name each colour's meaning and, where the figure has one, its non-colour cue (line style, shape). |
| What to notice | "the dark stretch and the vesicles stay in the same place from section to section" | The point the figure makes on this page. |

Leave out what the caption or the paragraph next to the image already says; the screen reader reads those as well.
Write units in words ("micrometres", "nanometres"), as most of the site's alt texts do, so that every screen reader reads them the same way; the µ sign
is read differently by different readers.

## How long

- **A micrograph or a Viking view:** one to three sentences, about 150 to 350 characters. A listener can't skim alt
  text or jump within it, so every word should carry evidence.
- **A plot, a diagram or a figure with numbers:** say what is plotted against what and the shape that matters, in about
  300 to 400 characters. Put the numbers in a text version on the page (next section) and end the alt text with
  "Values in the table below." or similar.
- **A pair of images** (tissue, then annotated): the second alt text can start "The same view with ..." and give only
  what the annotations add, as long as the two images sit next to each other on every page that uses them.

## Write a text version when the alt text can't hold it

A text version is a paragraph, a list or a table right after the figure, visible to every reader. Write one when the
figure carries numbers a reader would want to quote, compares many panels, or is a movie. Start it with "Text version:"
so that readers find it, as [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md) does for its movie.
A table is better than a paragraph for numbers: a screen reader can move through it by row and column.

[Analyse cell 180's connections in Python](../tutorials/analyze-a-cell-network.md) does this for the diagram of cell 410's partners:
the manifest's alt text lists every count, over a thousand characters; the page's alt text names the groups and line
styles only, and the counts are in the page's tables.

## Examples rewritten from the site's figures

**A Viking view without volume, section or scale** (`intro/intro-still.jpg`, the landing page's movie poster):

- Before: "The cell body of AII amacrine cell 410 filled with its traced outline, labelled C 410."
- After: "Viking view of RC1 section 70: the cell body of AII amacrine cell 410, about 8 micrometres across (5
  micrometre scale bar), filled in purple over the electron micrograph and labelled C 410 and GAC Aii; neighbouring
  processes carry their own labels. Caption: Annotators trace its outline on every section."

**A close-up without volume, section or scale** (`small-structure/contrast-default.jpg`):

- Before: "Zoomed-in electron micrograph at Viking's default contrast: the dense-core vesicle in the middle and the
  membranes around it."
- After: "Electron micrograph, RC1 section 238, a field about 0.6 micrometres across (250 nm scale bar), at Viking's
  default contrast: a dense-core vesicle about 130 nanometres across, its core black, in the middle of a small
  process bounded by its membrane."

**A good alt text missing only the scale** (`structure-gallery/ribbon-synapse-tissue.jpg`):

- Before: "Electron micrograph, RC1 section 250: a bipolar cell axon terminal with a dark bar, the synaptic ribbon,
  standing at the membrane and ringed by small round vesicles; two smaller processes across the membrane below it,
  each with a dark thickening on its membrane."
- After: the same, with "a field about 1.6 micrometres across (250 nm scale bar)" after "section 250".

**One to copy** (`organelle-gallery/dense-core-vesicle-tissue.jpg`), every part in 179 characters: "Electron micrograph,
RC1 section 238, in an AII amacrine cell process: one round vesicle about 130 nanometres across with a very dark
core, larger than the clear vesicles near it."

## Find the scale of a figure

1. If the figure has a scale bar, give its length, and measure the structure against it.
2. If not, compute the field width from the figure script: image width in pixels × the view's downsample × the
   volume's pixel size. For RC1 the scripts use 2.176 nm per pixel (`NM_PER_PIXEL` in
   `media/scripts/structure_gallery.py`). A 720 pixel panel at downsample 1 is about 1.6 micrometres across; at
   downsample 0.4, about 0.6 micrometres.
3. Round to one or two figures and write "about".

## Put the text in both places

The figure's `alt` in `media/manifest.json` is the default text for that file. The `:alt:` of the image on the page is
what the reader hears. Write the full description in the manifest, then copy it to the page; shorten the page's copy
only when the page holds the details in a text version, as in the cell 410 example.

To list the alt texts of the figures on your built page and their lengths, open the page, press F12, and run in the
Console:

% check: skip runs in a browser's developer console, not in Python or a shell
```javascript
[...document.querySelectorAll('article img')].map(i => [i.src.split('/').pop(), i.alt.length, i.alt])
```

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `image '<file>' has no alt text` stops the build | A figure or image directive without `:alt:` | Add the alt text (this page). |
| The screen reader reads the file name | The alt text is empty on a raw-HTML `<img>` | Add `alt="..."` to the tag. |
| The alt text repeats the caption word for word | Both were written from the same draft | Keep what the image shows in the alt text and what it means in the caption. |
| A listener can't tell two figures apart | Both start "Electron micrograph of RC1" and differ only at the end | Put the difference (section, structure, label) in the first sentence. |
| The alt text says "red" and "green" only | Colour carries the meaning | Name what each colour means and the non-colour cue; check the figure with [Check a figure for colour-blind readers](check-a-figure-for-colour-blind-readers.md). |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
