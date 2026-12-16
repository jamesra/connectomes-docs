---
page-kind: how-to
sources:
  - agent-hub:review-kit/README.md
  - agent-hub:review-kit/schema/types/*.json
  - agent-hub:review-kit/web/*.js
  - agent-hub:review-kit/web/types/*.js
  - agent-hub:review-kit/web/app.css
  - nornir:.cursor/skills/review-service-questions/SKILL.md
  - nornir:.cursor/skills/rescue-damaged-section/SKILL.md
  - nornir:.cursor/skills/repair-section-registration/SKILL.md
---

# Answer volume review questions

Answer the review site's questions about tile placement, mosaic choice and section registration, and know what each
answer changes in the Nornir build.

Nornir repair sessions post a question when the automatic step can't decide: where a tile goes, which layout is
right, whether a section is registered to its neighbour. Your answer becomes a fixed offset, a cut, a removed tile or
a hand registration in the next build. Background on mosaics and `.stos` files:
[From tissue to circuit](../explanation/tissue-to-circuit.md).

## Before you start

1. Open the review site (ask the volume's operator for the address; it is internal only).
2. In the left pane, **By type** lists open questions per type; **review →** opens them one after another.
   **By volume** lists them by volume and by the session that asked.
3. On a question page, read the line under the prompt. It names the question id, the type, the volume and sections,
   and the **transform the answer decides**, for example `mosaic Translated_Prune.mosaic` or a `.stos` pair. That
   tells you whether you are fixing one section's mosaic or the registration between two sections.
4. Write anything that qualifies your answer in the **Note** box. The note is kept word for word and is sent back
   with every answer, not only with **Unsure**; the session reads it as an instruction.

Every answer is kept and the latest one wins. To change one, open **↶ Last answer** in the header, or
**Recent answers**, and answer again. **Skip →** on the `/next` pager leaves a question open; open questions never
expire.

## Does an answer move annotations?

Viking stores each annotation in its section's mosaic coordinates.

- **Mosaic questions** (one section) change nothing in the volume until the session installs the repaired mosaic.
  The install moves that section's annotations onto the new mosaic (a tile-coordinate remap) in the same step. Only
  the section named in the question is affected.
- **Section-pair questions** (`.stos`) do not move annotations within their section. They change where the section
  sits in the volume, so the annotations' volume positions change after the volume transforms are rebuilt.
- **Policy questions** (`choose_one`, for example deleting unused candidate mosaics) say in their description what
  they touch. If the description does not say whether an installed mosaic changes, answer **Other** and ask.

## Question types

Each type below lists every answer it offers; there are no others. If none fits, use the type's note answer
(**Unsure**, **Needs work…** or **Other**) and say what you would need.

### Place or register two images (`image_translation_transform`, `image_rigid_transform`)

The two types share one screen and one set of answers. **Place a tile: translation only** (`image_translation_transform`)
is for mosaic tiles: you can only move B. **Register two sections** (`image_rigid_transform`) is for slice-to-slice
registration: you can also rotate and scale B.

**Shows:** image A and image B on one stage. In a mosaic question A is the tile or body already placed and B is a
tile or rigid fragment to place. In a section-pair question A is the control section and B the mapped section.

**Decide:** drag B until the tissue lines up. With the colour overlay on (default), A is magenta and B green; where
they match the tissue turns grey, and any offset shows magenta and green fringes. Use the arrow pad or keys for small
steps, **Hold: hide B** to see what is under B, and the **B opacity** slider. If the question has versions (candidate
offsets), flicker them or use **One view per version**.

| Answer | What it changes |
|---|---|
| **Save placement** | B's offset in A's frame. The session may nudge it by up to about 3 screen pixels to the best-scoring position and reports by how much. Mosaic: a fixed offset for those two tiles (a `ManualOffsets.csv` row that Translate weights 10 times a measured one) or a rigid move of B's tiles in the section's translated mosaic; Translate and refine then rebuild the section's mosaics. Section pair: becomes the pair's hand-made `.stos`, which overrides the computed one. |
| **_version_ is right** | As **Save placement**, with that version's offset. |
| **All versions wrong** | No offset is recorded. Drag B yourself and use **Save placement** if you can see the answer. |
| **No overlap** | The two images share no tissue. Mosaic: Translate drops the measured offset between them. |
| **Remove green tile(s) from the mosaic** | B's tiles are left out of the mosaic and never asked about again. When A is a single tile, **Remove magenta tile from the mosaic** and **Remove both tiles from the mosaic** are offered too. |
| **Magenta mosaic not aligned** / **Green mosaic not aligned** / **Neither mosaic is aligned** | That side's own tiles don't line up with each other. Shown only for a side with several tiles. The session splits that mosaic and re-translates it first, retries the automatic placement, and asks again only if that fails. |
| **Unsure** (note required) | Also saves where B is now, so your note can refer to it ("top-left edge is right here"). Asked again later. |

**Mark bad seams: tap them** adds red rings to any answer. Each ring tells the session the join between the tiles
there is wrong and must be cut.

Tile placement questions are drawn from the rigid translated layout. If the subject line names a Grid mosaic for a
tile placement, answer **Unsure** and say so: a warped layout can't show where a rigid tile belongs.

### Fix how the layout's fragments are merged (`layout_merge`)

**Shows:** a section's layout split into rigid fragments (groups of tiles that are right among themselves). The
largest fragment is usually fixed. A dashed yellow ring marks the tile that raised the question.

**Decide:** tap a fragment to select it (outlined in green; the others magenta) and drag it. The line under the view names the selected fragment and its position. Ctrl/Shift-click or **Multi-select**
moves several together; **Group selected (G)** keeps pieces together from now on. **Remove selected** marks a damaged
fragment with a red X drawn across it; the line under the view lists the removed fragments. **Start from** picks a version as the starting layout.

| Answer | What it changes |
|---|---|
| **Save layout** | Every moved fragment's tiles move rigidly in the section's translated mosaic; your groups become one fragment; removed fragments' tiles are left out. The session turns the answer into `ManualOffsets.csv` rows for the tile pairs where a fragment you moved (or a group you made with **Group selected**) overlaps another fragment, scores each row by how well the two images match, and warns you in its reply when a pair scores poorly. A movable fragment you leave where the question put it is confirmed there, but its rows are written only where its overlaps score well. Answering the same question again replaces its earlier rows. Then refine rebuilds the section's mosaics. |
| **_version_ is right** | That version's layout is used. Movable fragments it does not move count as left in place: joined only where their overlaps score well. |
| **No overlap** | No movable fragment shares tissue with the fixed fragment or with another fragment. They stay where they are, nothing is joined, and the question is not asked again. Fragments you marked with **Remove selected** and bad seams you marked still count. |
| **Unsure** (note required) | Also saves the pieces as placed. |

**Mark bad seams (M)** works as in the two placement types.

### Approve a result (`approve_images`)

**Shows:** two or more frames (for example the installed mosaic and a repair, or candidate places for one tile),
shown by **Flicker**, **Side by side** or **One at a time**, with shared pan and zoom. Some questions add a metrics
table and shapes the session drew over a frame (for example circles on seams that got worse); **Show overlay** hides
them.

**Decide:** compare the frames. Each frame has its own colour on the view border, its chip, its corner label and any
answer that picks it.

| Answer | Offered | What it changes |
|---|---|---|
| **Approve** / **Reject** | always | The session goes ahead with, or drops, what the question proposed (often installing a repaired mosaic, which then remaps that section's annotations). |
| **Needs work…** (note required) | always | Goes back to the session with your note, and with any marks and cut lines you drew. |
| **Cut at marks and redo** | always | First use **Mark wrong seams: tap them** or **Cut line: tap points** (**End line** finishes a line). Each marked join is cut and the pieces are repaired again (translate, relax, refine). |
| **Close-up** | always | Tap a spot; the session posts a closer view under the question, which stays open. |
| A candidate's own label (for example a "repair place") | candidate questions | That candidate is used. |
| **Mis-merge: partly right in each** | candidate questions | The tile fits partly in each place, so the tiles underneath are merged wrongly. Mark the wrong seams first. When the question knows its seams, you then place the two tiles of each marked seam yourself; otherwise the session asks one `image_overlap` per seam. |
| **Show more candidates** | candidate questions | The session asks again with the next candidates; this one stays open. |
| **None fits** / **None fits: place it myself** | candidate questions | With "place it myself", the tile opens on its neighbours to drag into place, and the answer is saved as **Placed it myself**. |

### Which tiles to keep (`prune`)

**Shows:** the section's tiles over the layout, and a histogram of prune scores when the tiles have scores.

**Decide:** pick a preset, or drag the slider (tiles scoring below the yellow line are pruned; the text under the slider gives the same cutoff in numbers, for example `<score name> ≥ 400`), then tap tiles to
toggle them by hand. **Clear hand toggles** undoes the taps.

| Answer | What it changes |
|---|---|
| **Save tile set** | Becomes the section's prune result; the mosaic is rebuilt from it. |
| **Unsure** (note required) | Goes back to the session. |

### Choose one (`choose_one`)

For decisions with no picture to judge. The options are the question's own, or **Yes** and **No**. **Other…** needs a
note. A condition goes in the note ("yes, if a copy exists").

### Hand work (`task`)

Work to do yourself, for example registering a section pair in Pyre. **Open in Pyre** loads the pair (Pyre 1.8.16 or
later); in Pyre, **File > Submit to Review** sends the `.stos` back, and the session installs it as that pair's
hand-made `.stos`. Mark each item done, skipped or saved, then **Save progress** (keeps it open) or **All done**.

## Reading the overlay

| Where | Mark | Means |
|---|---|---|
| Placement types, colour overlay on | magenta (`#ff00ff`) | image A; on screen this reads as purple |
| | green (`#00ff00`) | image B |
| | grey | A and B match |
| | magenta and green fringes | A and B are offset |
| Placement types, colour overlay off | blue outline | image A |
| | orange outline | image B |
| `layout_merge` | green outline / magenta | selected fragment / the others |
| | X drawn across a fragment | fragment marked for removal |
| | dashed yellow ring | the tile the question is about |
| | dashed tile outlines / solid tile outlines | the base layout / the new layouts (when the question names the roles) |
| Placement types, `layout_merge`, `approve_images` | solid red ring with a black edge | a bad seam you marked |
| `approve_images` | border, chip and label colour, and the label's name written on the view | which frame is showing: gold, cyan, white, red, violet, tan, grey, pink, in order; the border is dashed after 8 |
| | cyan line with a dot at each point you tapped | a cut line you drew |
| | thick red line between two tile centres | a join that will be cut |
| | red ring sized to the area | the close-up spot |
| | other shapes | the session's overlay (default yellow, solid); a red shape is dashed; tap a shape for its label |
| `prune` | blue, solid outline | kept tile |
| | orange, shaded, dashed outline | pruned tile |
| | thick yellow outline | toggled by hand |
| | histogram: blue bars on top, orange hatched bars below | kept / pruned tiles in each score bin |

In the colour-blind mode (below) the colours in this table change as the page describes there; the shapes stay.

**Which transform each layer uses.** In mosaic questions both images are rendered from the section's rigid
translated layout, so each tile is one rigid piece. A Grid (refined) layout warps tiles and makes a rigid placement
look partly wrong. In section-pair questions A is the control section's assembled image and B the mapped section's,
placed by the pair's current `.stos`.

**Colour vision.** The **Colour-blind** checkbox in the page header switches every red/green and magenta/green pair to
blue, orange and vermillion; the browser remembers it, and changing it reloads the page. Colour names in the answer buttons and,
for tile-overlap and layout-merge questions, in the prompt and its description follow the palette you chose; the
role letters **A** and **B** never change. The magenta-and-green overlay stays distinguishable for red-green colour blindness (it shows as
blue and yellow), and **Hold: hide B**, the opacity slider, flicker and **A on top** / **B on top** give a check that
needs no colour. Cues that use colour also differ in another way:

- **Prune:** kept tiles are blue and pruned tiles orange; pruned tiles are shaded with a dashed outline, and pruned
  histogram bars are hatched.
- **Overlay shapes** a session draws: a red shape (usually worse) is dashed, other colours solid. Tap a shape to read
  its label.
- **Seams:** tension runs light to dark, and the highest bin is also hatched; tap a seam for its tension in pixels.
  A threshold cut is a thin cyan X, a hand cut a thick white X. An undecided suspect has a dashed ring, a decided
  one a solid ring.
- **Merging layouts:** the base layout's tile outlines are dashed, the new layouts' solid.

## Troubleshooting

| Problem | Cause | What to do |
|---|---|---|
| An image is all white or all black | The display window doesn't suit this image. In `approve_images` and in versions views, all frames share one window, so one bright section can wash out another. | Press **Auto**, then drag that row's **min** and **max** sliders (below min shows black, above max white). Untick **Auto gamma** to compare at gamma 1. If the image is still blank at min 0 and max 255, the image itself is bad: answer **Needs work…** or **Unsure** and ask for contrast-stretched images. |
| A bright spot or uneven brightness inside each tile | The tiles were imported without the brightness correction. | Don't judge seams on it; answer with a note asking for re-imported images. |
| A black area where a tile should be | Fragments and tiles are transparent outside their tissue; a missing or empty tile shows as stage black. | If the tile holds no tissue, use the **Remove … from the mosaic** answer. Otherwise answer **Unsure** with a note. |
| A tile outline with no image (prune) | That tile's image was not supplied. | Toggle by score only, or answer **Unsure**. |
| "could not load …" or "This question's view failed: …" | An image link no longer answers. | **Skip →** and tell the operator the question id. |
| "… needs a note" | That answer requires a note. | Write the note, then press the answer again. |
| The question needs a tile-by-tile view, a mis-merge answer or a prune slider it doesn't have | The session picked the wrong type. | Answer with the type's note answer and name the type you need (`image_overlap` for one seam, `layout_merge` for a few fragments, `prune` for tile sets). |
