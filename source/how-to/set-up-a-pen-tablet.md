---
page-kind: how-to
sources:
  - "Viking-Net4.8 c6c6a2d72 (Annotation Preferences opens Advanced Settings for pen users until the barrel button is first pressed)"
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.cs (EnableMouseInPointer)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (WndProc pen messages, HandleSectionNumberOverlayPen)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.ButtonLayer.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/PenEventManager.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/TouchSupport.cs (PenFlags)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/BarrelButtonBinding.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (OnMouseMove middle-drag rotate, OnPenMove barrel cancel and eraser pan)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/DefaultCommand.cs (OnMouseDoubleClick: right or middle opens the menu)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/PenInputHelper.cs (OnPenLeaveRange, OnPenContact, OnPenLeaveContact, OnMouseMove middle erase, resume and completion distances)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceCurvesWithPenCommands.cs (OnPenMove)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationPaintCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Show Pen Action Buttons, Show Pen Input Window)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Forms/PenAnnotationViewForm.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs (ShowPenActionButtons)
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml (Barrel button)
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml.cs (CaptureBarrelButton)
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/StylusButtonCapture.cs
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialogViewModel.cs (BarrelButtonDescription)
  - Viking-Net4.8:VikingChangelog.md
---

# Set up a pen tablet for Viking

How to set up a pen tablet or pen display (for example a Wacom) so that Viking's pen tools work: the tablet driver,
the pen's buttons, and what each part of the pen does in Viking.

A pen draws outlines along membranes faster and more closely than a mouse. Viking reads the pen's tip, hover,
side (barrel) button and eraser separately; drawing itself is in
[Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md) and
[Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md).

## 1. Set up the tablet driver

1. Install the tablet maker's driver and open its settings (for a Wacom, **Wacom Tablet Properties**).
2. Keep **Windows Ink** on for Viking (Wacom: the **Use Windows Ink** box on the **Mapping** tab). Viking reads the
   pen through Windows pen input; with Windows Ink off, the pen reaches Viking as a mouse, and hover, the barrel
   button and the eraser don't work.
3. Leave the pen's lower side button at **Right Click** (the Windows default). Windows reports it as the barrel
   button.
4. Set the upper side button to **Middle Click**, if you want it for erasing and turning the view (see the table
   below).

Viking doesn't open the annotation menu from a pen button itself. The menu opens on the mouse double-click the tablet
driver sends: press a side button set to **Right Click** or **Middle Click** twice quickly while the pen hovers over
the annotation. A single press doesn't open it. So both the lower button left at **Right Click** and an upper button
set to **Middle Click** open the menu when double-pressed. This has not been tried with a pen; it comes from reading
Viking's code.

## 2. Tell Viking which button is the barrel button

1. Choose **Edit → Annotation Preferences**. Once you have used a pen, **Advanced Settings** opens already expanded
   until you first press the button you choose here; otherwise expand it.
2. Next to **Barrel button:**, click **Click your pen button...**. It reads `Press the pen button now...`.
3. Hold the pen over that button and press the side button you want to use.
4. Check the text beside **Barrel button:**: `Pen barrel button (Windows default)` or `Pen eraser button`. Some
   pens report their side button as the eraser; this step makes Viking use it either way.
5. Click **OK**.

If the text doesn't change, the button is not sent as a pen button: set it to **Right Click** in the tablet driver
and try again.

## 3. Try it

1. Open a volume and turn Pen Mode on (`*` on the keypad, or **Shift+8**).
2. Draw a loop around a cell with the pen tip, crossing its start, and lift the pen away from the tablet.
3. The choice buttons appear on the right. Hover over one: its result is previewed. Tap it to choose, or tap the
   red **X** to cancel.

Nothing is saved until you tap a choice. **Esc** also cancels.

## What each part of the pen does

| Pen input | In Viking |
| --- | --- |
| Tip, drag | Draws the stroke in Pen Mode; otherwise the same as a left-drag of the mouse. |
| Tip lifted, pen still hovering | Pauses the stroke. Touch down again near the stroke's end (within about 50 screen pixels) to continue it. |
| Pen lifted out of hover range | Finishes the stroke. Tapping the stroke itself also finishes it. |
| Hover over a button | Highlights the button; over a pen choice button, previews its result. |
| Tap | Presses a button drawn over the image (choices, red **X**, segmentation check and X). |
| Barrel button | Cancels a stroke you are drawing. In the segmentation paintbrush it works like **Shift**: paints what is not the cell, or erases. |
| Eraser end, drag | Across a stroke you are drawing: erases the stroke back to that point. Elsewhere: moves the view. It never presses buttons. |
| Side button set to **Right Click** or **Middle Click**, pressed twice quickly while hovering | Opens the menu of the annotation under the pen, the same as a right double-click of the mouse. A single press doesn't. (Not tried with a pen; taken from Viking's code.) |
| Middle button, drag | Across a stroke you are drawing: erases it back to that point. Elsewhere: **turns (rotates) the view**. |
| Tap a number in the section number column | Goes to that section (a missing number goes to the next section that exists). |

## Less common

**Hide the round choice buttons.** To tap the shape previews instead, clear **Annotation → Show Pen Action Buttons**.
The red **X** stays. This changes only what is drawn over the image; nothing in the tracing changes.

**A second window for a pen display.** **Annotation → Show Pen Input Window** opens a second viewer window on the current section, without menus or status
bar, so you can move it to a pen display and maximise it. It is titled **Pen Input** and opens at the main viewer's
position and zoom. Choose the menu item again to hide or show it.

## Troubleshooting

| Symptom | Cause | What to do |
| --- | --- | --- |
| The stroke doesn't finish when you lift the pen | Lifting only pauses it while the pen still hovers. | Lift the pen well away from the tablet, or tap the stroke. |
| Touching down again starts nothing, or draws nothing | The pen touched down far from the stroke's end, so Viking ignores that touch for the stroke. | Touch down on the end of the stroke. |
| The stroke vanishes when you press the side button | The barrel button cancels a stroke. | Draw again without pressing it; use the eraser end to correct. |
| The view is turned at an angle | A middle-button drag rotates the view. | Middle-drag the other way to turn it back. |
| Hover previews, the barrel button or the eraser do nothing | Windows Ink is off for the tablet. | Turn **Use Windows Ink** on (step 1). |
| Paintbrush ignores the side button | Viking listens to a different button. | Capture the button again (step 2). |
