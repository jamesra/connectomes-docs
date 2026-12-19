---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/colorblind_check.py (models, sheet layout, --out, loads any image Pillow opens)
  - connectomes-docs:scripts/fetch_media.py
  - connectomes-docs:media/manifest.json (viking-clips/autopoly-proposals-still.png, viking-clips/hide-overlays-still.png, pyre-correction/01-wrong-pair.jpg)
  - connectomes-docs:.cursor/skills/docs-improve-loop/categories.md (Colour-blind-unfriendly UI)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/ProposalButtonAtlas.cs (AcceptColor, HideColor, EyeColor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/ProposalButtonsView.cs (check in a circle, X in a square)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationCommand.cs (ForegroundPromptColor, background points Color.Red)
  - Viking-Net4.8:Clients/WebAnnotationModel/Objects/StructureObj.cs (ColorForId, RandomColor)
  - nornir:nornir-pyre/pyre/views/composite_display.py (COMPOSITE_SOURCE_CHANNEL_MIX, COMPOSITE_TARGET_CHANNEL_MIX, legend colours)
  - nornir:nornir-pyre/pyre/gl_engine/draw_helpers.py (mesh line colour); Point.png texture (yellow control-point ring)
  - "nornir-pyre 621a494 (Colour-blind display setting, user changelog 1.8.17)"
  - "Checked 2026-12-07: script run on the three screenshots above, sheets inspected; colours simulated with daltonlens 0.1.5"
---

# Check a Viking or Pyre screenshot for colour-blind readers

Simulate how a reader with each kind of dichromacy sees a published Viking or Pyre screenshot, decide whether the
tool's colours hide anything they need, and report a tool problem to the tool's owner.

This page applies [Check a figure for colour-blind readers](check-a-figure-for-colour-blind-readers.md) to
screenshots of the tools. Read that page first: it covers installing the simulator, the models and the sheet layout.
What differs for a screenshot is what you check and what you do when it fails. A scripted figure is fixed in its
script; a tool's colours are fixed in the tool, so a failing screenshot becomes a proposal to the tool's owner, not
an edited image.

## 1. Pick a screenshot that is already published

Use a screenshot listed in `media/manifest.json`. Those show only volumes on
[Example volumes](../reference/example-volumes.md) and no private host names. Don't take a new screenshot for this
check.

- Viking stills are under `viking-clips/`, named `<clip>-still.png` (the poster frame of each clip).
- Pyre stills are under `pyre-correction/` (`01-wrong-pair.jpg` and the frames after it).

Choose a frame that shows the colours you want to check: overlays with several cells, buttons, prompt points, the
two-section composite.

## 2. Fetch it and run the check

1. Fetch the published media (they are not in git):

   ```bash
   python scripts/fetch_media.py
   ```

2. Run the check on the screenshot. The script takes any image Pillow opens, `.jpg` included. Put the output
   outside the repository:

   ```bash
   python media/scripts/colorblind_check.py source/_static/figures/viking-clips/autopoly-proposals-still.png --out <folder>
   ```

   It prints the path of the sheet, `<folder>/autopoly-proposals-still_cvd.png`.

## 3. Read the sheet

For each thing the tool asks the user to tell apart, find it in all four panels and ask: is there a cue besides
hue (a shape, a symbol, a label, a line style, a clear difference in lightness)?

| In the tool | What to check | Passes when |
|---|---|---|
| Buttons that do opposite things (accept, hide, cancel) | The two buttons in the deuteranopia and protanopia panels | They differ in shape or symbol, not only in fill |
| Cell overlays (Viking) | Neighbouring cells | Each still carries its label; the overlay stays visible against the grey tissue |
| Prompt points (Viking segmentation) | Foreground and background points | They stay different in every panel |
| Two-section overlay (Pyre Composite) | Where one section lies over the other | The two sections keep two clearly different hues in every panel |
| Small marks (control points, pen strokes) | The mark against the colour under it | The mark stays visible where it sits on an overlay |

<!-- media wanted: the CVD sheet of viking-clips/autopoly-proposals-still.png (made by colorblind_check.py on
2026-12-07, manifest entry in the round-22 report) as a figure under "What the checks found", alt text: four copies of
RC1 section 181 with proposed outlines; the green check and red X buttons turn the same olive with deuteranopia and
protanopia but keep their circle-with-check and square-with-X shapes. -->

## What the checks found (2026-12-07)

These results show what a pass and a near-fail look like; repeat the check after the tool's colours change.

- **Viking, proposed outlines** (`viking-clips/autopoly-proposals-still.png`). The accept button (green) and the
  hide button (red) become the same olive with deuteranopia and protanopia. It still passes: accept is a circle with
  a white check and hide is a rounded square with a black X, so the shape carries the meaning. The code says this
  is on purpose (`ProposalButtonsView.cs`).
- **Viking, cell overlays** (`viking-clips/hide-overlays-still.png`). The magenta and teal discs turn blue and grey
  with deuteranopia and protanopia. Cells stay identifiable because each one has its ID and label drawn on it.
  Overlay colours come from each structure's stored colour, or else from a hash of its ID
  (`StructureObj.ColorForId`), so two neighbours can get similar hues for any reader; the label is the cue to rely
  on. **Edit → Annotation Preferences → Visuals → Colour-blind cell colours (Okabe-Ito)** (off by default) limits
  the hash colours to seven Okabe-Ito colours.
- **Pyre, Composite window** (`pyre-correction/01-wrong-pair.jpg`). Source in magenta and target in green turn
  blue and yellow with deuteranopia and protanopia, and red and cyan with tritanopia: the doubled membranes of a
  misregistered pair stay visible to every reader. The yellow control-point circles are the weak spot: over the
  target-only area they sit yellow on yellow with deuteranopia and protanopia and are hard to find.
  **Registration → Transform Settings → Point / Mesh → Colour-blind display** (off by default) draws them
  as white rings with a black outline, which stand apart from both overlays for all three kinds.

## 4. Report a failing tool

Don't recolour or retouch the screenshot: that would show readers a tool they won't see. Instead:

1. Note the screenshot, the panel, and the two things that merge.
2. Find where the tool sets those colours (search the repository for the colour or the view's name).
3. Send the owner a proposal for a colour-blind mode that leaves the default unchanged for others: an Okabe-Ito or
   viridis-family palette setting, a shape, symbol or label cue alongside the colour, or a contrasting outline.
   James approved a colour-blind mode in every tool; the proposal goes to the owner, not to James as a question
   (see "Colour-blind-unfriendly UI" in the docs loop's
   [categories.md](https://github.com/jamesra/connectomes-docs/blob/main/.cursor/skills/docs-improve-loop/categories.md)).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `colorblind_check: needs daltonlens; run: pip install daltonlens` | The package is not in this Python. | `pip install daltonlens` in the same environment. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'source/_static/figures/...'` | The media were not fetched, or the path differs from the manifest key. | Step 2.1; copy the key from `media/manifest.json`. |
| The sheet's panels are small and the buttons are hard to see | The script scales any screenshot wider than 1000 px down to 1000 px per panel. | Crop the screenshot to the area you check first (a copy outside the repository), then run the check on the crop. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)) and RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
