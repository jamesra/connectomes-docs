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

1. Choose the **Training set** and the **Volume** at the top. `current` is the set the trainer reads.
2. Under **View**, leave **Unknown** ticked to see the cards nobody has reviewed yet.
3. Narrow the cards with the filters (structure type, label, section, radius, location ids), and pick a card size.
4. Click a card to open it large. In the viewer:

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

   On the grid, the card's own **Approve** and **Reject** buttons do the same, and holding **Space** hides every mask.
5. If the red neighbour masks and the yellow overlap look alike to you, tick **Colour-blind** (in the same controls as
   **Hue** and **Visibility**). Neighbours turn orange and the overlap with the target is striped orange and yellow,
   so it reads by texture; the browser remembers the choice.
6. Approve a mask whose outline follows the cell's membrane and covers the whole cell profile in that crop. Reject one
   that covers the wrong cell, merges two cells, misses a large part of the cell, or is drawn over damaged tissue.
7. To see the cell in context, click its `#<location id>` link on the card. Viking opens at that location.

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

A trace that is wrong in the database stays wrong in the next export. Fix it in Viking
([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)), then press **Refresh mask** on its card, or
**Update all** to pick up every location changed since the last update.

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
