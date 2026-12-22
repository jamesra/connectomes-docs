---
page-kind: reference
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/Properties/Settings.Designer.cs (DefaultSettingValue of each Viewer Preferences setting)
  - Viking-Net4.8:Clients/Viking/NGVV/Properties/Settings.Extensions.cs (UpgradeIfNeeded)
  - Viking-Net4.8:Clients/Viking.UI.WPF/Forms/ViewerPreferencesDialog.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/Forms/ViewerPreferencesDialogViewModel.cs (ranges, ResetToDefaults)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SectionNumberOverlayEnabledSetting)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.LocationLinks.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Segmentation.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (AnnotationSettings)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (NumSectionsInMemory)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Annotation Preferences menu item)
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AutoPolygonizeShimmerStyle.cs
  - Viking-Net4.8:Clients/WebAnnotationModel/Objects/StructureObj.cs (ColorForId: stable ID hash; ColorBlindPalette, d6c3f372f, 59d93d644)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/SectionShimSettings.cs
  - Viking-Net4.8:Clients/MonogameXNAGraphicsShared/Views/LabelView.cs (MaximumScreenFraction 1/12)
---

# Viewer and Annotation Preferences

Every setting in Viking's **Edit → Viewer Preferences** and **Edit → Annotation Preferences** windows: its default,
its range and what it changes.

Both windows change how Viking draws, loads and draws new shapes on your computer. None of these settings changes the
tissue images or annotations already saved; the pen and segmentation settings shape the outlines you save from then on.
Other annotators don't see your choices. They are saved for your
Windows account and kept when Viking updates.

The defaults below are what a new Viking install starts with, and what **Reset to Defaults** gives.

Both windows preview slider changes at once. **Apply** saves without closing, **OK** saves and closes, **Cancel** puts
back what you had when the window opened (or at the last **Apply**). Click a slider, then use the arrow keys to move it
one step.

## Viewer Preferences

**Edit → Viewer Preferences**: the section number column and image loading.

### Section Number Overlay

The column of {term}`section` numbers at the edge of the view. Missing sections are drawn in red there
([Recognise damaged and missing sections](../how-to/recognise-damaged-and-missing-sections-while-tracing.md)).

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Enable Section Number Overlay** | On; off for a plain image stack (a volume with no registration) | On, off | Shows the column. Viking keeps one choice for registered volumes and one for image stacks. |
| **Sections Above/Below** | 4 | 1 to 50 | How many section numbers are shown above and below the current one. More numbers are drawn smaller. |
| **Animation Acceleration** | 1 | 0.1 to 100 | How fast the column scrolls to a new section, in screen heights per second². Higher is snappier. |
| **Opacity** | 1 | 0 to 1 | Opacity of the numbers: 0 invisible, 1 opaque. |
| **Min opacity (non-center)** | 0.3 | 0 to 0.8 | Opacity of the numbers furthest from the current section. |
| **Center Magnification** | 3 | 1 to 4 | How much larger the current section's number is drawn. |
| **Display Edge** | Left | Left, Right | Which edge of the view holds the column. |

### Image Loading (Performance)

How Viking fetches image tiles. The defaults suit most computers; change them only if loading is slow or the view
stutters while tiles arrive.

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Load textures for adjacent sections when changing section** | On | On, off | Preloads the images of the sections above and below while Viking is idle, so **=** and **-** show images sooner. Turn off on a computer with a slow processor or little graphics memory. Annotations on adjacent sections load either way. |
| **Image Loading Window (ms)** | 30 | 5 to 200 | How long Viking spends adding loaded images each frame. Shorter keeps the view responsive; longer fills the screen sooner. |
| **Min images loaded per window** | 3 | 1 to 100 | Images added each frame even when the window is used up. Slow processors may load faster with more. |
| **Update loading priorities (ms)** | 500 | 200 to 10000 | How often Viking re-sorts the queue so the tiles on screen load first. Too often slows the view; too rarely delays the tiles you look at after moving. |
| **Max Concurrent Texture Requests** | 0 (Auto) | 0 to 32 | Image downloads at once. Auto sets it from the tile size: 32 for 256 × 256 tiles, 16 for 512 × 512, 8 for 1024 × 1024. Too many slows every download. **Default** sets it back to Auto. |

### Animation PID Controller (Advanced)

The controller that animates the section number column. Leave these alone unless the column overshoots or crawls.

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Proportional Gain (P)** | 500 | 0.1 to 3000 | How strongly the column moves toward the new section. |
| **Integral Gain (I)** | 0.01 | 0 to 100 | Removes a small lasting offset. |
| **Derivative Gain (D)** | 300 | 1 to 10000 | Damps overshoot and wobble. |
| **Velocity Threshold** | 0.01 | 0.001 to 0.1 | Below this speed (screen heights per second) the animation counts as finished. |
| **Position Threshold** | 0.01 | 0.001 to 0.1 | Within this distance (screen heights) of the target the animation counts as finished. |

## Annotation Preferences

**Edit → Annotation Preferences**: how annotations are loaded, drawn and segmented. The window has five parts:
Basic Settings, Visuals, Section Corrections, Advanced Settings and Segmentation.

### Basic Settings

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Sections in Memory** | 10 | 1 to 100 | How many sections' annotations stay loaded around the current one. At least 3 for smooth stepping. |
| **Concurrent Section Loads** | 5 | 1 to 50 | Sections whose annotations load at the same time. Higher loads faster and uses more bandwidth. |
| **Default Line Width** | 24 | 1 to 100 | Width, in volume pixels, of new closed curves. |

### Visuals

Text:

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Location Text Scale** | 5 | 0.1 to 50 | Size of annotation labels (structure number, tags). Raise it on a high-resolution screen. Labels grow with zoom only until a line of text is 1/12 of the view's height, so close zoom still shows the tissue. |
| **Reference Text Scale** | 2.5 | 0.1 to 50 | Size of the labels of annotations on adjacent sections. |
| **Outline annotation text** | On | On, off | A thin outline around label text, so it stays readable over light and dark tissue. |
| **Outline colors** | Black text, white outline | Black text, white outline; White text, black outline | The two colours of outlined text. Text in another colour (for example an unverified terminal's orange) keeps it. |
| **Label rotation** | 0.5 | 0 (Never) to 1 (Freely) | How readily a polygon's label tilts to run along a long, thin cell. Never keeps every label level. |

Annotations. "With parent" means a structure that belongs to another, such as a {term}`synapse` on a cell;
"parentless" means a cell or other top-level structure ({term}`structure`).

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Polygon Opacity (Parentless)** | 0.5 | 0 to 1 | Fill opacity of polygons of top-level structures. Lower it to see membranes under a traced cell. |
| **Polygon Opacity (With Parent)** | 0.33 | 0 to 1 | Fill opacity of polygons of child structures. |
| **Circle Opacity (Parentless)** | 0.5 | 0 to 1 | Opacity of circles of top-level structures. |
| **Circle Opacity (With Parent)** | 1 | 0 to 1 | Opacity of circles of child structures. |
| **Adjacent Section Radius** | 0.5 | 0.1 to 2 | Size of the annotations shown from the sections above and below, relative to their true size. |
| **Smallest Rendered Size** | 8 | 0.5 to the page width | On-screen diameter, in screen pixels, below which an annotation is not drawn. The circle under the slider shows the size. |
| **Curve Display Points** | 3 | 2 to 20 | Points drawn between control points of a curve. More is smoother and slower to draw and edit. |

Control points:

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Polygon Point Radius** | 8 | 1 to the page width | Radius, in screen pixels, of the control points on polygons. |
| **Polygon Point Opacity** | 0.75 | 0 to 1 | Opacity of those control points. |
| **Hide polygon points in pen mode** | On | On, off | Hides the control points while Pen Mode is on ([Draw outlines](../how-to/draw-outlines-pen-and-segmentation.md)). |
| **Show hide (closed eye) buttons on annotations** | On | On, off | The small eye icon on each annotation; click it to hide that annotation for a while, as **Del** does. |
| **Segmentation Point Radius** | 8 | 1 to the page width | Radius, in screen pixels, of segmentation prompt points. |

Location links (the lines between {term}`location`s on different sections, see {term}`location link`):

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Link waist width (pixels)** | 8 | 2 to 32 | Screen width of the narrowest part of a link. |
| **Draw links under location markers** | Off | On, off | Also draws each link as a round end under its two locations. |
| **Link visibility (%)** | 60 | 10 to 100 | How strongly links are drawn when the mouse is not over them. The middle of a link fades out; point at it to see all of it. |
| **Label link ends with the linked location ID** | On | On, off | While the mouse is over a link, shows the location number at the other end, with an up or down arrow for its section. |

Cell colours:

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Colour-blind cell colours (Okabe-Ito)** | Off | On, off | Colours each cell with one of seven colours that stay easy to tell apart with red-green colour blindness, instead of a colour from the whole range. With seven colours, two neighbouring cells can share one. Either way a cell keeps its colour from session to session. |

Auto-segmentation:

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Shimmer new auto-segmentations** | On | On, off | A short shimmer over each new proposal when it appears. |
| **Shimmer brightness** | 0.6 | 0.1 to 1 | How bright the shimmer is. |
| **Shimmer duration (ms)** | 750 | 250 to 1000 | How long it lasts. |
| **Shimmer style** | Random | Sweep, Ripple (drop of water), Random | Sweep is a band across the proposal; Ripple is rings from the centre; Random picks one each time. |

### Section Corrections

Used only when the open annotated volume has a correction service ({term}`correction set`). The service shifts each
section's image to line up with its neighbours. The shift is not accurate when zoomed out, so it fades in as you zoom
in. Annotations move with the image and are always saved at their true position. The **Corrections:** item in the
status bar shows the state; click it to turn corrections on or off.

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Apply section corrections** | On | On, off | Shifts the images by the correction service's offsets. |
| **Show the correction offset (nm) in the status bar** | Off | On, off | Adds the current section's shift, in nanometres, after **Corrections: On**. |
| **Start fading in at downsample** | 8 | 0.25 to 256 | At this {term}`downsample` and above, no shift is applied. Must be larger than the next value. |
| **Fully applied at downsample** | 4 | 0.25 to 256 | At this downsample and below, the full shift is applied. |

### Advanced Settings

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Jump Zoom Downsample** | 4 | 1 to 64 | Zoom when Viking jumps to a location (for example from a list or **F12**). Higher zooms out further. |
| **Hide annotation time (seconds)** | 30 | 1 to 600 | How long **Del** hides the annotation or link under the mouse. **Insert** brings it back early. |
| **Fade out when hiding (ms, 0 = instant)** | 500 | 0 to 1000 | How long a hidden annotation takes to fade out. |
| **Pen Simplify Threshold** | 3 | 1 to 100 | How far, in volume pixels, a pen outline may drift from your stroke. Pen strokes never use more than 2. Smaller follows the stroke more closely, with more points. |
| **Minimum Radius** | 0.5 | 0.1 to 10 | Smallest radius, in volume pixels, a new circle may have. |
| **Barrel button** | Barrel | Any pen button | Which pen button Viking treats as the barrel button. Click **Click your pen button...**, then press the button with the pen over it ([Set up a pen tablet](../how-to/set-up-a-pen-tablet.md)). |
| **Segmentation Minimum Width (nm)** | 10 | 0 to 100 | Parts of a SAM2 mask narrower than this are cut before the outline is traced, so a thin bridge no longer joins a cell to its neighbour. A membrane is at least 7 to 10 nm thick. 0 keeps everything. |
| **Segmentation Smoothing** | 0.5 | 0 to 2 | Blur applied to the {term}`SAM2` result before the outline is traced. Higher removes tiny holes and zigzags but pushes the line outward and can merge thin necks. |

### Segmentation

How SAM2 results become outlines ([How automatic segmentation works](../explanation/automatic-segmentation.md)).

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Drop Holes Smaller Than** | 3% | 0 to 25% | Holes smaller than this share of the segmented area are filled. 0 keeps every hole. |
| **Edge Cleanup Radius** | 8 | 0 to 32 | Screen-pixel radius for closing the mask before tracing: fills thin notches without shrinking the outline. 0 shows the server's mask as sent. |
| **SAM2 Mask Threshold** | 0.5 | -5 to 5 | How sure SAM2 must be to call a pixel part of the cell. Raise it to shrink every mask, lower it to grow them. (SAM2's own default is 0.) Re-segments the view. |
| **Refine with mask_input (second SAM2 pass)** | Off | On, off | Sends each first result back to SAM2 and predicts again. Re-segments the view. |
| **Segment linked annotations** | On | On, off | After you drag a linked annotation onto the next section, SAM2 refines its outline; pen buttons accept, cancel or skip. Off places the dragged polygon as it is. |
| **Snap contours to image edges** | On | On, off | Moves the outline onto the nearest strong bright-to-dark edge, so it sits on the membrane. Where there is no clear edge, the line stays. |
| **Auto Polygonize Min Size** | 40 nm | 0 to 2000 nm | Circles with a smaller radius are not sent for automatic segmentation. 0 sends every eligible circle. |
| **Max Auto-Segment Downsample** | 2 | 1 to 6 | Automatic segmentation runs only at this downsample or closer. |
| **Auto polygonize circles in view** | Off | On, off | When the view is idle, sends each circle fully on screen to the segmentation service and shows the result as a proposal. |
| **Overlay returned masks (debug)** | Off | On, off | Shows SAM2's raw mask under each proposal. Uses more graphics memory. |
| **Hide segmentation rings** | Off | On, off | Hides the proposal outline while masks are shown. Only with masks on. |
| **Show foreground and background points (debug)** | Off | On, off | Draws the blue foreground points sent with each automatic segmentation request. |

Auto-Segmentation Buttons (the accept and hide buttons inside each proposal,
[Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md)):

| Setting | Default | Range | What it changes |
|---|---|---|---|
| **Show accept and hide buttons on proposals** | On | On, off | A circle with a check (accept) and a square with an X (hide) in each proposal. Click once, wait for the **?**, then click the **?**. |
| **Button size at 1x (px)** | 56 | 16 to 128 | Button size at downsample 1. |
| **Smallest clickable button (px)** | 12 | 6 to 32 | Below this size the buttons are not drawn. |
| **Button opacity** | 0.75 | 0.3 to 1 | Opacity of the buttons. |
| **Delay before ? (ms)** | 300 | 0 to 2000 | Wait after the first click before the **?** appears. At 0 the **?** shows as soon as you release the first click, so a quick double-click accepts. |
| **Cancel unconfirmed click after (s)** | 2 | 1 to 15 | Time to click the **?** before the click is cancelled. |

## Related

- [Keyboard shortcuts](viking/client/shortcuts.md).
- [Change channels and contrast while tracing](../how-to/change-channels-and-contrast-while-tracing.md): what you
  see under the annotations.
