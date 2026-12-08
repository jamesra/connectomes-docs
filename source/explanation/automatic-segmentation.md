---
page-kind: explanation
sources:
  - "Sam2Trainer:SegmentationServer/README.md"
  - "Sam2Trainer:SegmentationServer/prompt_providers/README.md"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/identity_client.py"
  - "Sam2Trainer:README.md (Prompts in training, Validation)"
  - "Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml"
  - "Sam2Trainer:docs/overall_training_plan.md (Goals)"
  - "Sam2Trainer:docs/status.md (Runs, checked 2026-11-16)"
  - "Sam2Trainer:docs/training_plan_assessment.md (Baselines on the v4 z-slab validation split, 2026-10-14)"
  - "Sam2Trainer:docs/circle_seed_trust_eval.md (Result: v5.4, 2026-10-25)"
  - "Sam2Trainer:docs/publication_notes.md"
  - "Sam2Trainer:.cursor/rules/naming-conventions.mdc"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/AutoCirclePolygonizeController.cs (RunBatch)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationViewportSession.Location.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationMaskPolygonizer.cs"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml"
---

# How automatic segmentation works

What happens between placing a circle in Viking and seeing a proposed outline, what the fine-tuned model learned, how
accurate it is, and why a person still accepts every outline.

How to use it in Viking: [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md).

## SAM2 in one paragraph

{term}`SAM2` (Segment Anything Model 2, Meta; Ravi et al. 2024) is an image segmentation model that takes a picture
and a *prompt* and returns a mask of the object the prompt points at. A prompt can be clicks inside or outside the
object, a box, or a rough mask. SAM2 runs in two stages: an image encoder turns a 1024 x 1024 picture into a
feature map once, and a small mask decoder turns that map plus a prompt into a mask, much faster than the encoder. The
segmentation server keeps the encoded tiles, so a second prompt on the same tiles is fast. SAM2 does not know what a
neuron is; it finds the region the prompt points at, bounded by what look like edges.

## From a prompt to an outline

```{mermaid}
flowchart TB
    accTitle: From a prompt to an outline
    accDescr: The annotator draws a circle, paint or polygon prompt. The server reads tiles at mosaic scale, downsample 1, runs SAM2 window by window while the walk grows the mask, Viking turns the mask into a contour and clips other cells, and the annotator accepts, corrects or rejects it.
    A["Annotator: circle,<br/>paint or polygon"] --> S["Server: tiles at<br/>mosaic, downsample 1"]
    S --> W["SAM2 per window;<br/>the walk grows the mask"]
    W --> C["Viking contours it,<br/>clips other cells"]
    C --> H["Annotator accepts,<br/>corrects or rejects"]
```

Summary: the annotator's mark becomes a prompt, the server runs SAM2 window by window, and Viking turns the answer into
a polygon that is saved only when the annotator accepts it.

1. **The prompt.** A circle on a cell is sent as its centre and true radius: the model was trained to read a circle as
   "this disc is inside the cell" plus a click at its centre. Paint is sent as a bitmap of what is the cell and what is
   not. A polygon you resegment is sent as an outline to correct: the model may move every pixel of it.
2. **Who builds the prompt.** For automatic proposals on circles, when the server reads the volume's images itself,
   Viking sends only the location number and the server builds the prompt from the saved annotation
   (`SegmentLocation`). Every client then gets the same prompt, and the same cached answer, for the same location.
   Otherwise Viking builds the prompt and uploads the tiles the server asks for.
3. **The tiles.** The server works on 1024 x 1024 tiles of the section's {term}`mosaic`, at {term}`downsample` 1 (full
   resolution). See {ref}`why-mosaic-space-at-full-resolution`.
4. **The walk.** A cell is often larger than one 1024-pixel window. The server predicts in the window that sees most
   of the prompt, then follows the mask across window edges into overlapping windows, each one prompted with what its
   neighbours found, until the mask stops at membranes. The answers are blended so that the window that sees a pixel
   nearest its centre decides it.
5. **The answer.** The server returns SAM2's logits (a score per 4 x 4 pixels: positive inside, negative outside), not a
   polygon. Viking draws the outline where the score crosses the threshold, then clips it against outlines of other
   cells already saved on that section: existing outlines win.
6. **The decision.** The proposal is drawn over the image. Nothing is written to the annotation database until the
   annotator accepts it.

(why-mosaic-space-at-full-resolution)=

## Why mosaic space at full resolution

Annotations are stored in {term}`mosaic space`, the coordinates of each section's own assembled image. The volume
coordinates are computed from them through the section's registration, which can change when a section is
re-registered. Segmenting in mosaic space means a proposal lines up with the same pixels the annotation is stored
against, whatever the volume transform does later.

Full resolution (downsample 1) is where membranes are sharpest: a membrane is a few pixels wide at about 2 nm per
pixel, and at coarser levels thin processes and membranes blur together. One fixed level also means one cached answer
per location, whatever zoom the annotator happens to be at. Viking pauses automatic proposals when you zoom out past
**Max Auto-Segment Downsample**
(see Troubleshooting in [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md#troubleshooting)).

The protocol also has a volume space, for prompts that cross sections later; the server reads tiles itself only in
mosaic space.

## The neighbour rule

The prompt also says what the object is *not*: the outlines and circles of neighbouring cells on the same section are
sent as negative regions. A saved annotation counts as a neighbour when:

- it is a circle, polygon or curve polygon;
- its structure is a Cell, or a child type of Cell;
- it is not the cell being segmented, nor one of that cell's own child structures;
- it lies within one tile of the cell's tiles.

Circles count less toward their rim: annotators' circles are often larger than the cell, so only their inner part is
trusted as "not this cell". The same rule built the training data, so the model learned to stop at a neighbour's
outline. The more of a cell's neighbours are already traced, the less a proposal can leak into them.

## What the fine-tuning changed

Out of the box, SAM2 was trained on photographs and videos, not electron micrographs. Our model starts from SAM2.1
(Hiera large) and is fine-tuned on the traced outlines of four retinal TEM volumes (RC1, RC2, RPC1, RPC2). What it was
taught:

- **Annotator prompts.** Each training sample is prompted the ways annotators prompt in Viking: circles (accurate,
  off-centre, smaller, or crossing the cell edge), clicks, boxes, the outline carried from a neighbouring section, a
  shrunk part of the cell, and outlines that need correcting. A model trained only on clicks would not know what to
  do with a circle.
- **Neighbours as negatives.** Every other annotation in the tile is "not this cell", as in the neighbour rule above.
- **Edge tolerance.** Good traces run about 20 nm (about 9 pixels) from the membrane, with excursions of 65-110 nm.
  The training down-weights pixels near the traced edge so the model is not taught that noise.
- **Merges cost more.** Predicting pixels deep inside a neighbouring cell carries three times the normal penalty,
  because a merge corrupts connectivity and a slightly wrong edge does not.

The model is class-agnostic: it segments the region you point at and does not label it. Structure types come from the
annotator.

Models are named `v<VERSION>.<EPOCH>`, for example `v5.7`: run 5 after training pass 7 (counted from 0). The training
data has its own numbers (set `v3`, set `v4`), so "model v5" and "set v3" are different things. Viking's **Select
Segmentation Service** dialog shows the model each service runs. The numbers below are for `v5.7`, the best pass
of run 5; the [dev box](../reference/host-layout.md#dev-box)'s service runs `v5.10`, the last pass of the same run.

(what-accuracy-to-expect)=

## What accuracy to expect

The goal (Sam2Trainer training plan, 2026-10-13): capture at least 97.5% of each cell's interior **without merging into
a neighbour**. Edge placement within a few tens of nanometres matters less than merges and splits.

The measures, all ignoring a 10-pixel band around the traced edge (the trace's own uncertainty):

| Measure | What it is | Better |
| --- | --- | --- |
| Core recall | Share of the cell's interior (10 px or more inside the trace) that the proposal covers | Higher |
| At target | Share of cells with core recall of 97.5% or more | Higher |
| Merge rate | Share of cells whose proposal covers 5% or more of one neighbour's interior | Lower |
| Spill | Proposal area more than 10 px outside the trace, as a fraction of the cell's area | Lower |
| Fragmented | Share of cells whose proposal falls into more pieces than the trace | Lower |
| IoU | Overlap of proposal and trace, divided by their union | Higher |

Measured results, each on held-out sections (whole sections the model never trained on), prompted with a circle
inscribed in the traced outline:

| Model | Measured | Validation set | Core recall | At target | Merge rate | Spill | Fragmented | IoU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SAM2.1-L, not fine-tuned | 2026-10-14 | v4 split, 18,348 cells | 0.534 | 12% | 2.1% | 0.105 | 45% | |
| v5.4 | 2026-10-25 | v5 split, 26,494 cells | 0.979 | 70.7% | 0.02% | 0.032 | 6.1% | 0.895 |
| v5.7 (best epoch of run v5) | run ended 2026-10-31 | v5 split, per-epoch subset | 0.973 | | 0.0% | 0.026 | 4.2% | 0.894 |

The rows are on different validation splits, so compare their size, not their last digit. Sources: Sam2Trainer
`docs/training_plan_assessment.md`, `docs/circle_seed_trust_eval.md` and `docs/status.md`.

What the numbers mean for tracing:

- **About 7 in 10 meet the target.** With an accurate circle about 7 in 10 cells reach 97.5% core recall; the rest
  miss some interior. Check every proposal.
- **Oversized circles spill.** The same model given circles 1.2 to 2 times too large drops to IoU 0.763, with five times
  the spill and about 28 times the merge rate (v5.4, 2026-10-25). Draw circles inside the cell.
- **Smaller, off-centre circles miss more.** Annotator-like circles give core recall 0.966 and 61% at target (v5.4).
- **Large cells.** A cell wider than one window is grown across windows (above); scores for very large cells measured
  in the gallery are taken at a coarser level and read lower than these.
- **Only TEM.** These numbers are for the TEM model on the four training volumes. The SEM model has no published
  measurement yet.

```{figure} ../_static/figures/viking-clips/segment-vs-trace.png
:alt: Three rows of RC1 electron micrographs. Left, the hand-traced cell in colour with Viking's labels; right, the same view with a blue brush mark and the red outline SAM2 proposes from it. The cell body and dendrite outlines follow the membrane; the rod bipolar terminal outline misses its upper branch and the tip of its right arm. Sections are in the text version below.

Three RC1 cells, each traced by hand years before SAM2 (left), and the outline model `v5.10` proposes from one brush
mark painted inside the same cell (the closed outline in the right-hand column, drawn in red around the brush
mark). The cell body and the dendrite follow the traced membrane; the rod
bipolar terminal's proposal leaves out its upper branch and the tip of its right arm, the kind of miss the annotator
corrects before accepting. Recorded in Viking; nothing was saved.
```

Text version: the top row is an AII amacrine cell body (cell 410, section 70), the middle row a rod bipolar axon terminal (cell 10897, section 224) and the bottom row a ganglion cell dendrite (cell 29198, section 267).

## Why a person accepts each proposal

Accuracy comes first: every outline in the database is used to measure cells and to place synapses and gap junctions
on them. A proposal is a guess about one cell on one section. It can merge into a neighbour that nobody has traced
yet, stop short at a faint membrane, or follow the wrong branch where two processes touch. The measured rates are on
held-out sections of the training volumes; a new volume, a damaged section or an unusual cell can do worse. One
merge accepted unchecked joins two cells' circuits.

So the model proposes and the annotator decides:

- Nothing is saved until you accept it.
- A proposal never links locations, assigns a structure type or marks a synapse. Those are the annotator's.
- Existing outlines win over a proposal where they overlap.
- Accepted outlines feed later training runs, so careful acceptance improves the next model too
  ([Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md)).

## Where to go next

| To | Page |
| --- | --- |
| Use segmentation in Viking | [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md) |
| Review training masks and proposals | [Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md) |
| Train and evaluate a model | [Train a segmentation model](../how-to/train-a-segmentation-model.md) |
| Deploy a model to a server | [Segmentation deployment](../reference/viking/server/deployment/segmentation.rst) |
| Server protocol and options | [SegmentationServer README](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/SegmentationServer/README.md) |

## Citation

Ravi N et al. (2024) SAM 2: Segment Anything in Images and Videos. arXiv:2408.00714.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
