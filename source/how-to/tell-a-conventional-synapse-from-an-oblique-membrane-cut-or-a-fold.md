---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "connectomes-docs:media/scripts/synapse_or_artifact_figures.py (the three strips: volume-oriented views fitted from OData circles, Viking's Auto contrast)"
  - "connectomes-docs:media/scripts/small_structure_figures.py (fit_section, render)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (S Conventional, B BC Conventional Synapse, U Annotate Unknown Structure, Shift+Q, Shift+U)"
  - "RC1 fallback settings:http://rogue1.codepharm.net/RABBIT/WebAnnotationUserSettings.xml (S, B, U, Shift+Q and Shift+U as in the repository file; fetched 2026-12-06)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs (Plus and Minus skip section numbers the volume lacks)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (no section 206; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structure 96012 Locations on 228-239; Structures 59789 and 59790 with Notes; circles near each view; 2026-12-06)"
  - "Papers:24016532.pdf (Marc et al. 2013: conventional synapses, vesicles docked at a membrane density)"
---

# Tell a conventional synapse from an oblique membrane cut or a fold

How to decide whether a dark stretch of membrane is a conventional synapse, a membrane cut at a slant, or a fold in
the section, before you mark a synapse there.

Why it matters: a conventional synapse has no ribbon, so its only signs are a dark membrane and the vesicles beside
it. A membrane that runs at a slant through the 70 nm section, or a crease where the section folded over on itself,
also looks dark. A synapse marked on either one adds a connection the tissue doesn't have, and every network export
and connectivity analysis built on the two cells counts it.

The keys for zooming, contrast and stepping through sections are in
[Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md). What a conventional
synapse looks like on one section is in [Recognise structures in the tissue](../explanation/recognise-structures.md),
"Conventional synapse". The images below are RC1, drawn in the registered volume's orientation as Viking shows
them; the yellow ticks point at the same place on every section.

## 1. Step through the sections

1. Put the pointer on the dark stretch and step two or three sections each way with **Plus** and **Minus**, and back.
2. Hold **Space** on each section, so the annotations don't cover the membrane.
3. Zoom out once (mouse wheel towards you) and look at how far the dark band reaches.

## 2. Compare what you see

| Sign | Conventional synapse | Oblique membrane cut | Fold |
|---|---|---|---|
| The membrane | Two sharp membranes with a narrow cleft; one stretch darker and thicker | A grey band wider than a membrane, with no sharp edge and no cleft | A smooth black or dark grey band, darker than any membrane |
| Vesicles | Small round vesicles crowd against the dark stretch on one side | None gathered at the band; vesicles may lie near it at random | None; the band covers whatever is under it |
| Where it runs | Along one membrane, between two cells | Along one membrane, at the edge of a process | Straight across several cells, ignoring their membranes; often tens of micrometres long |
| Adjacent sections | The dark stretch and the vesicles stay in the same place for several sections | One or two sections; on the next the same membrane is sharp and has moved sideways | One section only; the neighbours show the tissue without it |

A synapse needs every sign in its column. One sign alone (a dark stretch, or vesicles near a membrane) is not enough.

## The conventional synapse

```{image} ../_static/figures/synapse-or-artifact/synapse-sections.jpg
:alt: Six electron micrographs of the same place on RC1 sections 229 to 234, in two rows of three, yellow ticks pointing at the centre. On every section a membrane runs diagonally from upper left to lower right through the centre; along it the membrane is dark and thickened, and small round vesicles crowd against it. The dark stretch and the vesicles stay in the same place from section to section.
:target: ../_static/figures/synapse-or-artifact/synapse-sections.jpg
```

Conventional synapse 96012 of amacrine cell 96011 onto cell 180, sections 229 to 234 (it is marked on 228 to 239).
To open it in Viking, press **F12** (**Go to Location ID**) and enter `1318029`. On every section the same stretch of
membrane is dark and the vesicles crowd against it. The line slides a little from section to section, as a membrane
does when it is cut at a steep angle.

% check: odata Locations(1318029)
```json
{"ID": 1318029, "ParentID": 96012, "Z": 232}
```

## An oblique membrane cut

```{image} ../_static/figures/synapse-or-artifact/oblique-sections.jpg
:alt: Six electron micrographs of the same place on RC1 sections 231 to 236, in two rows of three, yellow ticks pointing at the centre. On section 233, labelled annotated, the centre holds a diffuse grey smudge with no sharp membrane, no cleft and no vesicles gathered at it; on 234 a fainter smudge. On 231, 232, 235 and 236 the same place shows a process full of vesicles, outlined by sharp membranes.
:target: ../_static/figures/synapse-or-artifact/oblique-sections.jpg
```

Here the membrane at the end of a vesicle-filled process runs almost parallel to the section on 233, so the section
holds a slab of membrane seen from above: a grey smudge with no edge. On 231, 232, 235 and 236 the membranes round
the process are sharp. A gap junction pair (59789 on cell 593, 59790 on cell 180) was placed on 233. Its notes
record that a later recapture of the spot with a tilted specimen stage found it "too oblique, no obvious density",
so it stayed unconfirmed. Press **F12** and enter `1326501` to see it.

% check: odata Locations(1326501)
```json
{"ID": 1326501, "ParentID": 59789, "Z": 233}
```

A synapse that is real can also turn oblique at one of its ends. Conventional synapse 96012 above becomes a broad
grey band on 236 to 238, where its membrane bends towards the plane of the section. Carry a synapse onto such
sections only when the sharp-cut sections next to them show it ([Trace a synapse that spans several
sections](trace-a-synapse-that-spans-several-sections.md)); don't start one on an oblique section alone.

## A fold

```{image} ../_static/figures/synapse-or-artifact/fold-sections.jpg
:alt: Three electron micrographs of the same place on RC1 sections 204, 205 and 207, side by side, yellow ticks pointing at the centre. On 205, labelled fold, a smooth black band under a micrometre wide runs from top to bottom straight through several neurites, ignoring their membranes, and the tissue on 205 looks paler. On 204 and 207 the same neurites show with no band.
:target: ../_static/figures/synapse-or-artifact/fold-sections.jpg
```

Section 205, with its neighbours 204 and 207 (RC1 has no section 206, so **=** steps from 205 to 207). Where
the section folded over on itself, the electron beam passes through two or more layers of tissue, so the band is
darker than any membrane. It runs straight through several neurites, and on the neighbouring sections the same
neurites are whole. Zoomed out, this fold runs for tens of micrometres; a larger fold on the same section crosses
the whole tissue.

## 3. Mark it

| You decided | What to do |
|---|---|
| A conventional synapse | Mark both halves on every section where it shows, with the type your volume uses for it (RC1: **S** on an amacrine or other non-bipolar cell, **B** on a bipolar cell; [Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)), and the partner half ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)) |
| An oblique membrane cut | Mark nothing. Trace the cells as usual; judge the membrane from the sections where it is sharp |
| A fold | Mark nothing on it. If it covers a process you are tracing, trace across it from the next good section ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)) |
| A contact you still can't place | Mark it as Unknown, or mark your best guess and tag it Questionable, with a note ([When to use Unknown Structure, the Questionable tag or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)) |

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| A dark stretch with vesicles on one section, nothing on the next | The neighbour is damaged, or the synapse is small and cut on one section only | Check the next good section each way; if you still can't tell, mark it Unknown with a note |
| The dark band crosses several cells on many sections in a row | A defect that spans several sections, or sections that don't line up | [Report a bad section or registration](report-a-bad-section.md) |
| A fold or band covers the end of a process you are tracing | The tissue goes on but can't be seen | Trace across it; if you lose the process, mark the end **Untraceable** ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)) |
| The grey smudge stays when you change the contrast | Contrast changes only the display, not what the section holds | Judge from the neighbouring sections, not the contrast |

## How these images were made

[`media/scripts/synapse_or_artifact_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/synapse_or_artifact_figures.py)
reads circles near each view from RC1's public OData service, fits each section's map from volume to section
coordinates from them, and samples the section's tiles from RC1's public tile server in Viking's default contrast. It
only reads annotations.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
