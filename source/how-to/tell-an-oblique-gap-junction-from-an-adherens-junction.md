---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "connectomes-docs:media/scripts/gap_junction_or_adherens_figures.py (the two strips: volume-oriented views fitted from OData circles, Viking's Auto contrast)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (G Annotate Gap Junction, A Annotate Adherens, Ctrl+A Annotate Peri GJ Adherens, U Annotate Unknown Structure, Shift+Q)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs (Plus and Minus step to the next section the volume has)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures 53818, 53826, 66308, 66309 with Notes, Locations and StructureLinks; Structures 593, 5649, 180, 5283 Labels; Structures with Notes containing 'recapture': Gap Junction and Adherens outcomes; 2026-12-06)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: gap junction cut perpendicular is one thin dense band, membranes pinch, no extracellular space; adherens feathery densities with a wider, more uniform, denser extracellular space; indistinguishable at oblique angles; oblique densities annotated as gap junction candidates until reimaging; gap junctions often flanked by adherens)"
---

# Tell an oblique gap junction from an adherens junction

How to decide whether a dark contact between two cells is a gap junction or an adherens junction when the section
cuts it at a slant, and what to mark when you can't tell.

Why it matters: a {term}`gap junction` couples two cells electrically, both ways; an adherens junction only holds
them together and carries no signal. An adherens junction marked as a gap junction adds a coupling the tissue doesn't
have to every coupling network built from the two cells; a gap junction marked as an adherens drops one. Cut straight
across, the two look different. Cut at a slant, they look the same in RC1's images
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).

What each looks like when cut straight across is in [Recognise structures in the tissue](../explanation/recognise-structures.md),
"Gap junction" and "Adherens". The keys for zooming, contrast and stepping through sections are in
[Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md). Placing and linking the
two halves is in [Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md).

## 1. Find a section that cuts the contact straight across

1. Put the pointer on the contact and step through every section where it shows with **Plus** and **Minus**, and one
   section beyond each end.
2. Hold **Space** on each section, so the annotations don't cover the membranes.
3. On each section, look at the two membranes just beside the contact. Where both are thin, sharp lines, the section
   cuts the contact nearly straight across. Where they are grey and wide, it cuts them at a slant, and so does the
   contact.

Judge the contact only on the straight-cut sections. A contact cut at a slant on every section can't be decided from
the images; go to step 3.

## 2. Compare, on a straight-cut section

| Sign | Gap junction | Adherens junction | Cut at a slant (either) |
|---|---|---|---|
| Between the cells | No space: the two membranes pinch together into one thin dark band | A clear gap, wider, more even and darker than the space between the cells beside the contact | Not visible |
| On the membranes | Thin and even; sometimes a faint density in the cytoplasm under it | Feathery dark material of varying thickness, the same or different on the two sides | A fuzzy grey or dark smudge wider than a membrane, with no sharp edge |
| Vesicles | None gathered at it | None gathered at it | None gathered at it |

Vesicles crowded against one side mean a chemical synapse, not either of these
([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
The two often sit side by side: a gap junction is often flanked by adherens junctions, sometimes on the same
sections, and each is marked as its own pair.

## 3. Mark it

| You decided | What to do |
|---|---|
| Gap junction (one straight-cut section shows the pinched single band) | **G** on both cells, on every section where the contact shows, and one two-way link ([Trace a gap-junction partner](trace-a-gap-junction-partner-from-start-to-finish.md)) |
| Adherens junction (a straight-cut section shows the gap) | **A**, or the adherens type your volume uses, on both cells, linked ([Trace a gap-junction partner](trace-a-gap-junction-partner-from-start-to-finish.md), step 6) |
| Can't tell: slanted on every section | Follow your project's rule, and write in the notes of both halves that the contact is oblique on every section, with the sections. In the RC1 study of ON cone bipolar cells, such densities between bipolar cells and AII amacrine cells were marked as gap junctions and treated as candidates until a tilted re-imaging settled them ([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)). If your project has no rule, mark your best guess and tag it Questionable (**Shift+Q**), or mark it Unknown (**U**) ([When to use Unknown Structure, the Questionable tag or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)), and ask your lab lead |

Only a re-imaging of the section at higher magnification with the specimen tilted, so the contact is seen edge-on,
settles a contact that is slanted on every section. In RC1 the result of each re-imaging is written in the notes of
both halves, for example "Gap junction id confirmed" or "Adherens id confirmed", with the tilt angle. If a re-imaging
shows the other type, replace both halves and the link
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Replace a half of the wrong type").

## Two contacts that look alike

The images below are RC1, drawn in the registered volume's orientation as Viking shows them; the yellow ticks point
at the same place on every section, and the sections where the contact is annotated carry its key letter. Both
contacts are slanted on every annotated section. A tilted re-imaging found that the first is a gap junction and the
second an adherens junction.

### A gap junction cut at a slant

```{image} ../_static/figures/gap-junction-or-adherens/oblique-gap-junction.jpg
:alt: Six electron micrographs of the same place on RC1 sections 246 to 251, in two rows of three, yellow ticks pointing at the centre. Two vesicle-filled processes meet along a membrane that runs from left to right. On 247, 248 and 249, labelled G, a stretch of that membrane at the centre is dark and thickened, without a visible gap between the two cells; on 250 and 251 the membrane and its dark stretch lie above the centre, broader and fuzzier; on 246 the membrane is thin.
:target: ../_static/figures/gap-junction-or-adherens/oblique-gap-junction.jpg
```

Gap junction 53818 on cell 593 and 53826 on cell 5649, both `CBb5` ON cone bipolar cells, sections 247 to 251.
The contact is a dark, thickened stretch of membrane with no sharp edges; no section shows the single thin band of a
straight-cut gap junction. Its notes record that a re-imaging tilted by 40 to 45 degrees confirmed it. Press **F12**
(**Go to Location ID**) and enter `732157` to see it on section 248.

% check: odata Locations(732157)
```json
{"ID": 732157, "ParentID": 53818, "Z": 248}
```

### An adherens junction cut at a slant

```{image} ../_static/figures/gap-junction-or-adherens/oblique-adherens.jpg
:alt: Six electron micrographs of the same place on RC1 sections 236 to 241, in two rows of three, yellow ticks pointing at the centre. On 238, 239 and 240, labelled A, a fuzzy dark patch sits on the membrane where two processes meet, with no sharp edges and no visible gap between the cells; on 236, 237 and 241 the membranes at the centre are thin.
:target: ../_static/figures/gap-junction-or-adherens/oblique-adherens.jpg
```

Adherens 66308 on cell 180 (`CBb6`) and 66309 on cell 5283 (`CBbwf`), sections 238 to 240. Here too the contact is a
fuzzy dark patch, and no section shows the gap between the cells. Its notes record two re-imagings, tilted by 45 to 55
degrees, that confirmed an adherens junction. Press **F12** and enter `846776` to see it on section 239.

% check: odata Locations(846776)
```json
{"ID": 846776, "ParentID": 66308, "Z": 239}
```

On these sections the two contacts can't be told apart. Neither should be marked as decided from the images alone:
both were recorded as candidates and settled by the re-imaging.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| The contact is a single thin dark band on one section and a smudge on the next | The membrane turns from straight-cut to slanted | Judge from the straight-cut section; carry the halves onto the slanted sections where the contact goes on |
| A dark band crosses several cells, ignoring their membranes | A fold, not a contact | [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md) |
| The neighbouring section is hazy or has black specks | Dirt or stain precipitate | Judge from the next good section ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)) |
| Raising the contrast makes the smudge look like one band | Contrast changes only the display; a slanted membrane stays a slab of membrane | Judge on the straight-cut sections, at the default contrast |

## How these images were made

[`media/scripts/gap_junction_or_adherens_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/gap_junction_or_adherens_figures.py)
reads the two pairs and the circles near each view from RC1's public OData service, fits each section's map from
volume to section coordinates from the circles, and samples the section's tiles from RC1's public tile server in
Viking's default contrast. It only reads annotations.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
