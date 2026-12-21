---
page-kind: how-to
sources:
  - "Sam2Trainer:annotation-gallery/README.md"
  - "Sam2Trainer:annotation-gallery/server.py (review actions, refresh-location, error replies)"
  - "Sam2Trainer:annotation-gallery/score.py"
  - "Sam2Trainer:annotation-gallery/static/index.html (the Colour-blind checkbox)"
  - "Sam2Trainer:annotation-gallery/static/app.js (keyboard, viewer, Viking links)"
  - "Sam2Trainer:README.md (Gallery hostnames, certificate and access; Validation: Approved masks; manifest.jsonl questionableIds)"
  - "Sam2Trainer:sam2_segmentation_trainer/data/manifest.py (_index_manifest: questionableIds skipped)"
  - "Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml (data.approved_path, data.approved_weight)"
  - "Sam2Trainer:docs/validation_sets.md (Gold set)"
  - "Sam2Trainer:SegmentationServer/README.md (manual_trace)"
  - "connectomes-docs:media/scripts/gallery_review_callouts.py (the two annotated screenshots)"
  - "Checked 2026-12-21 in the TEM gallery on RC1: filter panel, card captions and viewer buttons as shown"
---

# Review masks in the segmentation gallery

Approve or reject the traced masks the segmentation model trains on, review the model's proposals for a whole
structure, and know what each action changes.

The gallery shows every traced annotation of a training set as a card: the electron micrograph crop with the
annotation's mask on top and its neighbours' masks beside it. The model learns from these masks
([How automatic segmentation works](../explanation/automatic-segmentation.md)), so a wrong trace teaches it a wrong
answer. Reviewing in the gallery never changes the annotation database.

There are TEM and SEM galleries, one per imaging type.

## Before you start

1. Ask the operator for the gallery's address (it is not published here).
2. Sign in with your Viking account. You see the volumes your account can read.
3. To approve, reject or refresh you need the **Annotate** permission on that volume (the operator can name another
   permission). Without it the gallery is read-only.

## Review the training masks

The numbers in the steps match the badges on the two screenshots below. Controls marked **!** act on many cards at
once; leave them alone while you learn.

```{figure} ../_static/figures/gallery-review/gallery-grid-callouts.png
:alt: The gallery page. Across the top, the filter panel. Badge 1 marks the Training set and Volume menus; badge 2 the View check boxes Approved, Rejected and Unknown; badge 3 the Split menu; three badges 4 mark the Structure, Location and Z filters; two badges 5 mark the Size buttons Huge, Large, Medium and Small and the Colour-blind check box. Three badges with an exclamation mark mark the Accept all and Reject all buttons, the Update all and Update visible buttons, and the Export, Repair pack and Import buttons. Below the panel, a grid of electron micrograph cards with a blue mask over the target cell and red masks over neighbours. On the first card, badge 6 marks the green tick in its top-left corner, badge 7 the red bin in its top-right corner, badge 8 the location link at the start of its caption, and badge 9 the circular-arrow button at the end of the caption.
:width: 100%

The gallery's filter panel and card grid (RC1 in the TEM gallery; the SEM gallery has the same controls).
```

1. Choose the **Training set** and the **Volume**. `current` is the set the trainer reads. A volume listed as
   `· review` lets you approve and reject; `· read` lets you only look.
2. Under **View**, leave only **Unknown** ticked to see the cards nobody has reviewed yet.
3. **Split** shows all cards, or only the validation or training cards. Judge validation cards just as strictly: the
   model scores itself on them.
4. Narrow the cards with the filters: **Structure** (cell ids or a label), **Location** (location ids) or **Z** (one
   section), and the others (type, tags, radius).
5. Pick a card **Size**. Tick **Colour-blind** if the red and yellow masks look alike to you.
6. The tick in a card's top-left corner approves it; 7. the bin in its top-right corner rejects it.
8. The `#<location id>` link at the start of the caption opens that location in Viking.
9. The circular-arrow button at the end of the caption is **Refresh mask**: it redraws the mask from the annotation
   database after you fix the outline in Viking.

Click a card to open it large:

```{figure} ../_static/figures/gallery-review/gallery-viewer-callouts.png
:alt: The card viewer over the dimmed gallery. A large micrograph crop in the middle with a blue mask and red neighbour masks. Badge 1 marks a large green tick button at the top left; badge 2 a red bin button at the top right, and badge 3 a circular-arrow button beside it; two badges 4 mark the left and right arrows at the sides of the image; badge 5 marks a block of key buttons at the bottom right: up arrow Approve, left arrow Previous, down arrow Reject, right arrow Next, Space Flip mask, N Negatives, Esc Close.
:width: 100%

The card viewer: 1 Approve, 2 Reject, 3 Refresh mask, 4 previous and next card, 5 the keyboard keys.
```

In the viewer the keys do the same as the buttons:

| Key | Does |
| --- | --- |
| **Up arrow** | Approve this card |
| **Down arrow** | Reject this card |
| **Left / Right arrow** | Previous / next card |
| **Space** | Hide or show the mask, to see the membrane under it |
| **N** | Hide or show the neighbours' masks |
| **R** | Retrace the outline with a pen (in a training set only shown, not saved; kept in the converter and gold sets) |
| **B** | Brush and eraser (gold sets) |
| **Ctrl+Z** | Undo the last approve or reject |
| **Esc** | Close the viewer |

On the grid, holding **Space** hides every mask.

**Colour-blind** turns the neighbours orange and stripes their overlap with the target orange and yellow, so it reads
by texture; the browser remembers the choice.

### What to approve

Approve a mask whose outline follows the cell's membrane and covers the whole cell profile in that crop. Reject one
that covers the wrong cell, merges two cells, misses a large part of the cell, or is drawn over damaged tissue. When
unsure, move on: a wrong approval teaches the model more harm than a skipped card.

### Fix a mask that is nearly right

The gallery does not save edits to a training mask. Fix the annotation instead, which also corrects the volume:

1. Click the card's `#<location id>` link (8). Viking opens at that location.
2. Correct the outline in Viking ([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)) and save.
3. Back in the gallery, press **Refresh mask** (9) on the card. It redraws the mask from the database.
4. Approve the card.

## What each action changes

| Action | In the training data | In the annotation database |
| --- | --- | --- |
| **Approve** | Listed in the volume's `approved.json`. Approved masks are scored as their own validation row and always join the per-epoch validation subset. Their training weight is the same as other masks by default. | Nothing |
| **Reject** | The mask is moved to `ignored/` and left out of training. A run that is going drops it at its next epoch. The mask also stops counting as a neighbour for the other cards in its crop. | Nothing |
| **Undo reject** (tick **Rejected** under **View**, then the **+** button on the card) | Back in training | Nothing |
| **Refresh mask** (arrow button) | Redraws this location's masks from the annotation database, then scores the model on it | Nothing |

Locations that carry Viking's **Questionable** tag (any value) are listed in the crop's `questionableIds`, and the
trainer leaves them out without anyone rejecting them; their cards still show. Remove the tag in Viking
([Label, tag and add notes](label-tag-and-note-a-structure.md)) and the location trains again after the next
`-Update` export ([Export a training set](export-a-training-set.md)).

A trace that is wrong in the database stays wrong in the next export. Fix it as in
[Fix a mask that is nearly right](#fix-a-mask-that-is-nearly-right); **Update all** picks up every location changed
since the last update.

## Read the SAM2 badge

After a refresh, a card shows a **SAM2** badge: the overlap (IoU) between the trace and what the current model
proposes from a circle inside the trace, and the model version that scored it. A low score means either a bad trace
or a cell the model finds hard. Look at both before rejecting. A very large cell is scored at a coarser level than
its crops, and the badge says so; its score reads low.

## Review proposals for a whole structure (converter)

The converter turns every annotation of one structure (circles, polygons, curves) into model proposals, one card each.

1. Open `/converter/` on the gallery's address.
2. Enter the structure id and press **Build structure**. Filter by annotation type or section range if you need to.
   A volume whose images the segmentation server cannot read is listed as `<name> (Missing local images)` and cannot
   be built.
3. Each card shows the proposal, with the current outline as a thin line. **Approve** the good ones and **Reject** the
   rest. Press **R** to retrace a proposal that is nearly right.
4. **Download approved** gives the approved outlines as a JSON-lines file.

What it changes: nothing in the annotation database (there is no database writer yet). A retraced outline is stored on
the segmentation server as that location's manual trace, so Viking proposes your trace instead of the model's until the
location is edited. The card's Viking link asks Viking to show the proposal when it opens.

## Build a gold set

A gold set is a fixed, randomly drawn sample of locations whose masks a person checks, used to measure every model
the same way. Open `/gold/`, **Draw sample**, touch up each card with **R** or **B** and approve it. Rejecting a card
leaves it out; **Draw replacement** adds the next location in the seeded order. Nothing in the training set or the
database changes. How gold sets are used in training:
[validation_sets.md](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/docs/validation_sets.md).

## Troubleshooting

| Message | Cause | What to do |
| --- | --- | --- |
| **No volumes to show** | Your sign-in lists no volumes in this training set. A sign-in keeps the volumes it saw at sign-in. | Click **Sign in again**. If the volume is still missing, ask for Read permission on it. |
| `review required` | Approve, reject, refresh or **Update all** without review permission. | Ask for the **Annotate** permission on that volume. |
| `login required` | The sign-in expired. | Sign in again. |
| `identity unavailable` | The gallery could not reach the Identity server. | Try again later; tell the operator if it lasts. |
| `review rights are needed on every volume in the sample` | A gold sample spans a volume you cannot review. | Draw the sample over volumes you can review, or ask for permission. |
| A volume shows `(Missing local images)` in the converter | The segmentation server does not read that volume's images. | Ask the operator; the converter cannot build there. |
| A fixed trace still looks wrong on its card | The card is drawn from the last export. | Press **Refresh mask** on the card. |
