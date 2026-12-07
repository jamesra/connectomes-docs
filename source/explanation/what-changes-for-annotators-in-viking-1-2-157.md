---
page-kind: explanation
sources:
  - "Viking-Net4.8:VikingChangelog.md (1.2.153 to 1.2.157 sections, at 3ff86f30f, 2026-12-06; Review Changes bullet from 3b8d0dbb4; scaled and mirrored registrations bullet from eb4591bf9)"
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.cs (window title with the version)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.Designer.cs (Help menu: Version Info, Change Log)
  - Viking-Net4.8:Clients/Viking/Viking/Viking.csproj (ApplicationVersion 1.2.157.0)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Change Parent...)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Export > Motifs > To Tulip Format)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Setup Channels..., Capture Screen, Export Frames)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/ScreenshotForm.Designer.cs (Scale bar as a separate transparent file)
  - "Viking-Net4.8 dd98fbd22 (user data to %APPDATA%\\Viking, File > Export/Import settings), fa5be4d5c (Split keeps the end with more locations), f7807d5d7 (Shortcut warning), 365c359f9 (circle move/resize undo, last-location delete rights); VikingChangelog.md 1.2.157 bullets"
---

# What changes for annotators in Viking 1.2.157

What you will see and what to do differently when Viking 1.2.157 reaches you. **1.2.157 is not released yet**: these
changes are in the code but in no installer. The [Viking change log](../reference/viking/client/changelog.md) is the
full list; this page picks the parts that change how you trace, view and share, and links the page that shows each.

## Which version you run

- The Viking window title ends in the version: `<volume> — Viking 1.2.152.0`. **Help → Version Info** shows it too.
- **Help → Change Log** lists what each version changed. Viking also shows it once, as "What's new in Viking
  *version*", the first time a new version starts.
- [Viking versions](../how-to/install-viking.md#viking-versions) lists the signed release, the Viking Test build and
  the next version.

Changes reach [Viking Test](../how-to/install-viking.md) first and the signed Viking at a later release.
If you run the signed Viking, the next release also brings the Viking Test changes listed at the
[end of this page](#already-in-viking-test).

## Tracing

- **Change Parent...** moves a synapse half (or any child structure) to another cell. Right double-click one of
  its annotations, choose **Change Parent...**, click the new parent. Its annotations, links and notes stay. You no
  longer delete and place it again: [Fix a synapse half on the wrong cell or of the wrong
  type](../how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md).
- **Select Parent Structure** accepts only a parent of the right type. The line turns red over a structure that
  cannot be the parent, with the reason beside it: [Place a structure type that has no
  key](../how-to/place-a-structure-type-that-has-no-key.md).
- **Links say why they are refused.** While you drag a link, the line turns red over an annotation it cannot link to,
  with the reason (same structure, already linked, or a parent of the other). A refused link between a synapse and
  a glial adjacency usually means one of them sits under the wrong parent: [Find and fix common tracing
  mistakes](../how-to/find-and-fix-common-tracing-mistakes.md).
- **Flip Direction** and **Bidirectional** say when the link was deleted but not drawn again. Draw it again by hand.
- **Merge Structures** names the shared partners when both structures link to the same one, and says to delete the
  merged structure's link to each: [Find and clean up duplicate synapse
  halves](../how-to/find-and-clean-up-duplicate-synapse-halves.md).
- **Split from a link keeps the bigger part.** The **Split Structures** window fills **Keep ID:** with the end of the
  link that has more locations, so splitting a small wrong branch off a cell usually needs no **Flip**. Check the
  numbers before you click **Split**: [Fix a cell traced into its neighbour](../how-to/split-or-merge-a-cell.md).
- **Shortcuts that cannot work say so.** A key whose action names a misspelt annotation type, or one a shortcut
  cannot place, shows a **Shortcut** warning instead of placing a circle or nothing. Tell whoever looks after the
  volume's shortcuts file: [How a volume's shortcuts file is served and
  updated](how-a-volumes-usersettings-xml-is-served-and-updated.md).
- **Ctrl+Z undoes Shift+X** (Terminal on or off): [Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md).
- **Ctrl+Z undoes moving or resizing a circle**, as it already did for moving an outline. Before, a circle had to be
  dragged back by hand: [Undo an edit or get back a deleted
  annotation](../how-to/undo-an-edit-or-get-back-a-deleted-annotation.md).
- **Deleting a structure's last location needs the right to delete the structure.** That delete removes the structure
  too, so unless you are its **Last Editor** or have Review rights, Viking refuses with "This is the last location of
  ...; deleting it would delete the structure." Deleting any other location or a link still saves at once, without a
  question: [Move or delete an annotation another annotator
  made](../how-to/move-or-delete-an-annotation-another-annotator-made.md).
- **Pen Mode buttons name what they act on**: "Link 345950 and 345970", "Convert <ID> to line", each link offered
  once, and **Linked location** over a circle's arrow from the adjacent section: [Draw
  outlines](../how-to/draw-outlines-pen-and-segmentation.md).
- **Segmentation paint and foreground points are blue**, not green, and the paint is drawn above the proposed outline.
  A refused request shows the server's own reason: [Choose a segmentation
  service](../how-to/choose-a-segmentation-service.md).
- **Switching the volume or section transform cancels an annotation you are still drawing**, as **Esc** does. Finish
  the annotation before you switch. Changing the channel does not cancel it.
- **Links to the sections above and below no longer go missing** after you step away and come back. Before, some
  cells drew their neighbours' outlines in full and their labels turned orange as if the cell ended there; that was
  a drawing fault, not an end of the cell.

## Saving in the right place

- **A missing section transform now blocks saves on every section registered through it**, not only on its own
  section. The **Transforms Missing** warning lists them. Reopen the volume; it usually loads the transform:
  [Connect to a volume](../how-to/connect-to-a-volume.md).
- **Restored registrations reach every computer.** After operators roll a registration back, Viking checks the
  contents instead of file dates, and the first open after the update is slower while it rebuilds its cache:
  [Check annotators' Viking caches after a registration
  change](../how-to/check-annotators-viking-caches-after-a-registration-change.md).
- **Windows set to a decimal comma** (German, French, ...) now reads registrations and the volume's scale correctly.
- **Scaled and mirrored registrations open.** A section Nornir registered with a rigid fit that also scales or is
  mirrored used to be left unaligned, or stopped the volume loading; Viking now places it exactly as Nornir does.
  Legendre registrations are still not read, and the log names the section left unaligned:
  [Transform files across the repositories](transform-files-across-the-repositories.md).
- **The volume opens in the same transform every time**: the declared default, else the first group listed:
  [Choose the volume transform](../how-to/choose-the-volume-transform.md).

## Viewing

- **Section → Setup Channels...** works again, and a single molecular channel (GABA, for example) draws that channel:
  [View molecular channels](../how-to/view-molecular-channels.md).
- **Section → Channel** offers a channel with one mosaic again, and a section's own channels survive saving its
  General page: [Make one section look different](../how-to/make-one-section-look-different.md).
- **Shared shortcuts update for every volume.** On RC1 and other volumes that use the shared shortcuts file, a changed
  file now reaches you: [How a volume's shortcuts file is served and
  updated](how-a-volumes-usersettings-xml-is-served-and-updated.md).
- **Labels stop growing** at 1/12 of the view's height, so close zoom shows the tissue.
- **Lists sort by value**: dates as dates, IDs as numbers. The locations list labels its Modified column as UTC:
  [Locations and Child Structures tab columns](../reference/locations-and-child-structures-columns.md).
- **Reset to Defaults** in the preferences gives a new install's values: [Viewer and Annotation
  Preferences](../reference/viewer-and-annotation-preferences.md).
- **The image cache trims only images**; before, it could delete bookmarks and section settings:
  [Viking's local files](../reference/vikings-local-files.md).
- **Review Changes: a cell number shows that cell only.** Typing `12` in **Structure ID or label** used to show live
  edits of cells 1234, 3120 and so on, but older edits of cell 12 only. A number now matches the cell number exactly
  for both; labels still match by part: [Watch others' edits with the review
  feed](../how-to/watch-others-edits-with-the-review-feed.md).

## Figures, positions and bookmarks

- **Ctrl+Shift+C** copies the view, with annotations and scale bar, as an image to paste.
- **Capture Screen** and **Export Frames** have **Scale bar** and **Scale bar as a separate transparent file**, and
  always draw the picture again. **Export Frames** takes a pasted **Ctrl+C** position: [Make figures from a
  volume](../how-to/capture-images-and-frames.md).
- **Ctrl+C** copies the position with a decimal point whatever your number format, ready for a `viking://open` link:
  [Share a location](../how-to/share-a-location.md).
- **Export → HTML...** on a bookmark folder writes links that open Viking. A volume without a scale shows lengths in pixels until
  **Measurement → Set Scale**: [Bookmarks and measuring](../how-to/bookmarks-and-measuring.md).
- **Export → Motifs → To Tulip Format** downloads the file again: [Export
  annotations](../how-to/export-annotations.md).
- **Bookmarks, section settings and contrast survive an uninstall.** They move out of the install folder and image
  cache, by themselves, the first time 1.2.157 starts. Nothing to do; where they are now: [Viking's local
  files](../reference/vikings-local-files.md#your-own-files).
- **File → Export settings... and Import settings...** take your preferences, bookmarks, section settings and
  contrast to another computer in one `.zip`. Import asks first, then restarts Viking: [Move your Viking bookmarks and
  settings to a new computer](../how-to/move-viking-to-a-new-computer.md).

## When something goes wrong

- **Error messages say what happened and what to do**, with the technical details below to copy:
  [Viking error messages](../reference/viking-error-messages.md).
- **The session log keeps the error details** and its last lines when Viking is closed by force. Attach the newest
  log from `%LOCALAPPDATA%\Viking\Logs` to a bug report. Viking now deletes old logs and keeps the newest.
- **Sign-in sends your password only to a server with a valid certificate.**

(already-in-viking-test)=
## Already in Viking Test, new to the signed release

The signed release is 1.2.152; Viking Test builds 1.2.153 to 1.2.156 carry these, and the next signed release brings
them to everyone:

- **Hide one annotation with its eye icon** (or **Del**); it fades out. The open eye at the top left brings every
  hidden annotation back: [Hide and show structure types](../how-to/hide-and-show-structure-types.md), "The eye in the tab, and the eyes in the view".
- **Segment with the pen**, and an eye button on each proposed segmentation: [Draw
  outlines](../how-to/draw-outlines-pen-and-segmentation.md).
- **Buttons on the image** take the click only for themselves, and light up under the mouse or pen.
- **Rebuilt images show up without clearing the image cache**, and **Clear Image Cache** no longer freezes Viking:
  [Clear Viking's image cache](../how-to/clear-vikings-image-cache.md).
- **Mouse over annotations no longer freezes Viking** for a second or two.
