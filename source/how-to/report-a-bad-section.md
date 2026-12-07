---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (KeyTable Ctrl+C and Z, CopyPositionToClipboard, menuVolumeTransforms, menuColorizeTiles)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Volume, Section and Commands menus)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.CorrectionShim.cs (Corrections: status bar item)
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/TileView.cs (TileColor)
  - Viking-Net4.8:Clients/Viking/NGVV/Util/Util.cs (CoordinatesToCopyPaste)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/ScreenCaptureCommand.cs
  - "connectomes-docs:source/how-to/share-a-location.md"
  - "connectomes-docs:source/how-to/connect-to-a-volume.md (Reporting a problem)"
  - "connectomes-docs:source/how-to/answer-review-questions.md"
---

# Report a bad section or registration from Viking

How to record a damaged section, a tile error or a misregistered section you meet while tracing, so the volume's
operator can find it and fix it.

A misregistered section moves a neurite away from where it continues on the next section. A tracer who links across
it may join two different cells, and every synapse after that point is counted for the wrong cell. A report with an
exact position lets the operator fix the registration and check the links that cross it.

## Decide what you are reporting

Compare the section with the ones above and below (**-**, **+**). The signs of folds, tears and missing images are
in [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).

| What you see | Report it as |
|---|---|
| A torn, folded, stained or black part of one section | Damaged section |
| Inside one section, a straight seam where the tissue jumps, is doubled or is cut off | Tile (mosaic) error |
| The whole field, or one region, shifted or turned against the neighbouring sections | Registration error |
| A section number drawn in red in the section number column | Nothing: a missing section is already known |

To check for a tile error, choose **Section → Colorize Tiles**: each tile is tinted its own colour, so a seam that
lines up with a tile edge is a tile error. Choose it again to turn it off.

## Record the spot

1. Go to the section and point the mouse at the middle of the problem.
2. Press **Ctrl+C**. Viking copies the position, for example `X: 64047.3	Y: 51000.9	Z: 3	DS: 2.00`. Paste it into
   your message. [Share a location](share-a-location.md) explains the numbers.
3. For a registration error, also step to the neighbouring section on the side of the jump (**+** or **-**), point at
   the same structure there and press **Ctrl+C** again. The two positions show the operator how far it moved.
4. If a traced structure crosses the problem, copy the location number of one of its locations on the bad section, as
   in [Share a location](share-a-location.md) ("Share a location number"). A location number stays with the
   annotation even if the section is later moved.
5. Take a picture: press **Z** (**Commands → Capture Screen**) and drag a rectangle around the problem, or use
   Windows' **Win+Shift+S**. For a registration error, take one picture on each of the two sections at the same place
   and zoom. [Make figures from a volume](capture-images-and-frames.md) explains **Capture Screen**.

## Record the view

The operator needs these to see what you saw:

1. **Volume name**, and the address under **Selected URL:** on the **Select Volume** page.
2. **Transform**: open **Volume → Transform** and note the ticked name. **None** shows each section unregistered.
3. **Corrections**: the **Corrections:** item in the status bar (**On**, **Off** or **None**). If it says **On**,
   click it to turn corrections off and look again; click it again to turn them back on. Say whether the problem is
   there with corrections on, off, or both.
4. **Viking version**: **Help → Version Info**.

## Send the report

Send one message per problem to the volume's operator (the person who builds or maintains the volume), in the lab's
Slack unless your lab has told you another route. A message looks like this:

```text
Volume: RC1 (Selected URL from the Select Volume page)
Problem: registration error, section 185 shifted against 184
Position on 185: X: 62890.0  Y: 49338.0  Z: 185  DS: 1.00
Position on 184: X: 62910.0  Y: 49360.0  Z: 184  DS: 1.00
Location ID: (from step 4, with the cell number)
Transform: (ticked name from Volume -> Transform)
Corrections: On; the shift is there with corrections off too
Viking: (from Help -> Version Info)
Pictures: attached (185 and 184, same view)
```

The numbers show the format only; they are not a known error in RC1.

Don't link a cell across a registration error until the operator answers: the link may join two cells. Across a
damaged section, carry the cell as in
[Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md) and say in the
cell's notes which sections you skipped.

## What happens next

The operator decides what to do ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)):
mark the section damaged, rebuild its mosaic, or correct the registration
([Correct a registration in Pyre](correct-a-registration-in-pyre.md)). When the automatic repair can't decide, a
question goes to the review site, and annotators may be asked to answer it
([Answer volume review questions](answer-review-questions.md)). A rebuilt mosaic or registration carries the
annotations with the tissue; you don't move them yourself.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| The pasted position uses a decimal comma | Viking before 1.2.157 ([not yet released](install-viking.md#viking-versions)) follows your Windows region settings | Send it as it is and say so, or update Viking |
| **Corrections: None** | The annotation context has no correction service | Nothing; report what you see |
| The problem goes away when you turn **Corrections** off | The correction service shifts that section | Report both views; the correction may be the cause |
| **Volume → Transform** lists only **None** | The volume is a plain image stack with no registration | Report damaged sections and tile errors only |
