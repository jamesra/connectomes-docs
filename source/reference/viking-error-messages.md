---
page-kind: reference
sources:
  - "viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs at 42aea291e"
  - Viking-Net4.8:Clients/Viking/**/*.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/**/*.cs
  - Viking-Net4.8:Clients/VolumeModel/*.cs
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Viking error and warning messages

The messages the Viking client (the WCF client, branch `Net4.8`) shows in dialogs and status lines, grouped by area,
each with its cause and what to do.

Text in `{braces}` is a value Viking fills in (a name, an ID, the server's own error text). Messages that appear
in a dialog are marked **dialog** with the dialog's title; the others appear on a status line. A message that a
how-to page already explains has a one-line row here that links to it. These are not listed at all:

- Login, volume list, volume address, **Authentication Error**, **Volume Load Failed**, **Transforms Missing**,
  **Viking could not load annotations**: [Connect to a volume and log in](../how-to/connect-to-a-volume.md).
- Pen Mode: [Draw and correct cell outlines with Pen Mode](../how-to/draw-outlines-pen-and-segmentation.md).
- Auto-segment proposals, **Segment skipped**, **No segmentation service is selected**:
  [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md).

When you report a message, copy its text (Ctrl+C in a dialog) and add the Viking version from **Help → Version Info**.

## Login and volumes

| Message | Cause | What to do |
|---|---|---|
| `Authenticating to {Identity Server URL}...`, `Login successful!` | Progress, not an error. | Wait. |
| `Error: {text}` under the login page | Login could not finish; the text is the network or server reason (for example the {term}`Identity server` did not respond). | See the table in [Connect to a volume and log in](../how-to/connect-to-a-volume.md). |
| `The launch link could not be used (unreadable token); please sign in.` | Viking was started from a link (for example from a web page) whose sign-in token could not be read. | Type your username and password. |
| **Viking** dialog: `Sign-in completed, but the access token could not be read. Annotation loading will fail.` | The Identity server accepted the login but sent a token Viking cannot parse. | Sign in again. If it repeats, update Viking, then report it. |
| `Error: Volume URL is not available. Please enter URL manually.` or `Error: Volume URL is empty` | The chosen volume has no address, or the manual address box is empty. | Paste the volume's `.VikingXML` address into **Volume URL:**. |
| `Volume list unavailable. Please use manual entry or recent volumes.` | The volume list could not be fetched. | Use **Recent Volumes** or the manual address. |
| `Cannot load segmentation services from server. Use manual entry or recent services.`, `Segmentation service list unavailable. ...`, `No segmentation services available. ...` | Viking could not get the list of segmentation services, or your account has none. | Pick **None** to work without segmentation, or enter a service address given to you. |
| `You are not signed in, so Viking cannot list the segmentation services. Restart Viking and log in, or type a service address under "Advanced: Enter Segmentation Service Endpoint Manually".` (segmentation service page). | You are not signed in, or the token expired. | Restart Viking and sign in, or type a service address. |
| `Segmentation service endpoint is not available. Please enter one manually.` | The chosen service has no address. | Choose another service or type its address. |
| `No annotation servers were listed for this volume.` | The volume lists no annotation server. | You can view images only. Ask the volume's owner. |
| `Failed to copy URL: {reason}` and `Failed to copy endpoint: {reason}` | Another program held the Windows clipboard. | Click the copy button again. |
| **Volume Load Failed** dialog: `Could not load the volume from: {URL} ... Reason: {text}` | See [Connect to a volume](../how-to/connect-to-a-volume.md#connect-troubleshooting). | |
| **Loading Error** dialog: `Error loading volume: {text}` | The volume's files could not be read. Viking closes. | Start Viking again; if it repeats, see [Connect to a volume](../how-to/connect-to-a-volume.md#connect-troubleshooting). |
| **Volume Load Failed** dialog, reason: `Could not find the "path" attribute in this volume's description (VikingXML), so Viking does not know where the volume's images are. The volume's description is probably out of date; ask the person who manages this volume to update it.` | The `.VikingXML` file lacks a path Viking needs. | Ask the volume's owner to update the `.VikingXML` file. |
| **Error** dialog: `The name of each directory in a volume must start with a number indicating which section the directory contains.` | A section folder in the volume has a name without a section number. | Report the folder named in the dialog to the volume's owner. |
| **Update Available** dialog: `A new version of Viking ({new version}) is available.` | A newer release is published. | Click **Yes** to install; Viking closes and restarts. |
| **Update Error** dialog: `Viking could not download the update. Viking keeps running the version you have. Check your network connection and restart Viking to try again. ...` or `Viking could not install the update. Please restart Viking yourself. The update will be applied on the next launch. ...`, each followed by `Details:` and the technical text. | The update download or install failed. | Follow the text. Press **Copy** and send it to the Viking developers if it keeps failing. |
| **Could not load module: {name}** dialog: `Viking could not start its "{name}" part, so the tools that part provides will be missing. OK = Run Viking without it. Cancel = Close Viking. ...`. | A Viking extension failed to load. | Click **OK** to continue without it, restart Viking, and reinstall Viking if it repeats. Report the text under `Details:`. |
| **Viking error** dialog: `Viking could not set up some of its right-click menus. Restart Viking; ...`. | A provider for the viewer's annotation menu (opened by a right double-click) failed to start; Viking removed it. | Restart Viking; report the `Details:` text if it repeats. |

## Annotation and linking

| Message | Cause | What to do |
|---|---|---|
| **Change not saved** banner (editing an existing annotation: yellow, with **Retry**, **Details** and **Dismiss**; Viking sends the change again with each save) or dialog (a new structure or linked location, an undo): `The server did not confirm this change, so it was probably not saved. Check your network connection, then make the change again. ...` followed by `Details:` and the exception. | A save did not reach the annotation server, or the reply was lost. Viking puts the annotation back as the server has it. | Check the network, reload the section and see whether the change is there. Repeat it if not. If it fails again, press Ctrl+C and report the text ([Find which of your edits did not save](../how-to/find-which-of-your-edits-did-not-save.md)). |
| **Unsaved changes** dialog when you close Viking: `{n} changes could not be saved. Close anyway and lose them?` | Some changes still did not save after one more try. | **No** keeps Viking open; check the network and close again. **Yes** loses them. |
| Red line with `Cannot link: {reason}` beside it, and on release the **Link refused** dialog: `No link was made: {reason}.` | The Link command refuses a target. Reasons: `a structure cannot be linked to itself`, `these structures are already linked`, `#{ID} is a parent of the other structure, and a structure cannot be linked to its parents`, `both annotations belong to one structure on one section; link them across sections`, `these annotations are already linked`. | Fix the cause; see [Refusals](structure-types-and-links.md#refusals). |
| Red line with `Cannot be the parent: {reason}` beside it while choosing a parent, and on click the **Parent refused** dialog: `That structure cannot be the parent: {reason}.` | The structure under the mouse has the wrong type to be the parent. Reasons: `a structure cannot be its own parent`, `#{ID} is inside this structure, and a structure cannot go under its own child`, `a {child type} goes under a {parent types}, not a {type}`. | Click a structure of the type named, usually the cell. See [Parent and child](structure-types-and-links.md). |
| **Link deleted, not re-created** dialog: `The link from structure {A} to {B} was deleted, but the server did not confirm the new link, so it was probably not created. Check whether the link is still shown. If it is not, draw it again.` **Link not changed** dialog: `The server did not confirm the change, so the link from structure {A} to {B} was probably not {flipped / made one-way / made bidirectional}. Check your network connection, then try again.` Each is followed by `Details:` and the exception. | **Flip Direction** or **Bidirectional** on a structure link deletes the link and draws it again. | The first: draw the link again if it is gone. The second: nothing changed; retry. |
| **Recoverable Error** dialog: `Could not create link between locations.` or `... between structures.` followed by the server's reasons | The server refused the link (for example it already exists, or the structures may not be linked). | Read the reasons under the first line. They come from the database. |
| **Recoverable Error** dialog: `The new linked location must be on a different section. Location links cannot be linked on the same section.` | You started a linked location on the section you are already on. | Move to another section first. For a long thin shape on one section, draw a polygon. |
| **Recoverable Error** dialog: `The chosen point is outside mappable volume space, location not created` | The point is outside the area the section's transform covers. | Click inside the tissue image. |
| **Merge error** dialog: `The server did not merge structure #{MergeID} into #{KeepID}.` and **Split error** dialog: `The server did not split the structure at the link between locations #{KeepLocID} and #{MergeLocID}.` Each continues with what to check and `Server's reason: {text}`. | The server refused to merge or split the structures. | Merge: check both structure IDs. Split: check that the two locations are linked to each other. Check that you are connected, then read the server's reason. |
| **Merge Structures** dialog: `Structures #{KeepID} and #{MergeID} are both linked to #{ID}, .... The server cannot merge them while #{MergeID} has its own copy of those links. Delete #{MergeID}'s link to each of them, then merge again.` | Both structures link to the same partners in the same direction; the database allows one link per pair, so the server would refuse the merge. | Delete the merged structure's link to each partner named, then merge again ([Find and clean up duplicate synapse halves](../how-to/find-and-clean-up-duplicate-synapse-halves.md), step 1). |
| **Delete structure** dialog (warning): `{structure} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | You tried to delete another user's structure without Review access. | Ask a reviewer of this volume to delete it (the message says so). |
| **Delete location** dialog (warning): `This is the last location of {structure}; deleting it would delete the structure. {structure} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | You deleted the only location of another user's structure without Review access; that would delete the structure. | As above. See [Move or delete an annotation another annotator made](../how-to/move-or-delete-an-annotation-another-annotator-made.md), step 4. |
| **Delete structure** dialog (question): `Delete {structure} and its {n} locations? This permanently erases ... It cannot be undone.` | Confirmation, not an error. | **No** is the default button. Click **Yes** only when sure. |
| **Merge polygons** dialog: `The new outline overlaps another polygon of this structure (location {ID}). Merge them into one?` | A change type or redraw made an outline overlap another polygon of the same structure. | **Yes** merges them; **No** keeps both. |
| **Go to Location ID** dialog: `Location ID {ID} was not found in volume {volume}. ...` | See [Share a location](../how-to/share-a-location.md), Troubleshooting. | |
| **Go to Location ID** dialog: `Location ID {ID} could not be loaded in volume {volume} because the annotation service denied access. ...` | See [Share a location](../how-to/share-a-location.md), Troubleshooting. | |
| **Structure not found** dialog: `There is no structure #{ID} in this volume. ...` | See [Find a cell](../how-to/find-a-cell.md#find-a-cell-open-structure). | |
| **Go to Structure** dialog: `Structure {ID} has no locations to go to.` | The structure has no locations yet. | Nothing to show; delete it if it is stray. |
| **Go to Structure** dialog: `Could not go to structure {ID}: this annotation server has no OData service to find its locations.` (also `Could not load location {L} of structure {ID}.` and `Could not go to structure {ID}: {reason}.`) | The server answering for this volume cannot list locations, or the request failed. | Report the server and the reason. |
| Status line: `This annotation server has no OData service to list {things} from.` | The structure or location list needs the server's OData service, which this server lacks. | Report the server. |
| Status line: `Could not load the {things}: {reason}.` or `Loaded {n} {things}, then the rest failed: {reason}.` | The list loaded only in part. | Use the retry offered beside the message. |
| **Could not save outline** dialog: `Viking did not save this outline. This happens when the outline crosses itself, or when some of its points lie where this section is not aligned to the volume.` then `Details: {reason}`. | The outline's shape could not be stored. | Redraw the outline so it does not cross itself and stays on the aligned part of the section. |
| **Error** dialog: `Failed to update location shape: {reason}` | A shape edit could not be mapped back to the mosaic or saved. | Undo the edit and retry it; report the reason if it repeats. |
| **Convert to Polygon** dialog: `There is no open section viewer to convert in.` or `This circle could not be mapped onto the volume.` | The circle is outside the area the section's transform covers, or no section is open. | Open a section view, or work on a circle inside the tissue. |
| Status line: `The overlap was not assigned: {reason}` and the messages `That cell is not part of this overlap.`, `The other outline cannot be mapped on this section, so it was not changed.`, `The overlap covers all of structure {ID} here, so nothing would be left of it. Delete that annotation instead.` | **Give overlap to** could not change the other cell's outline. | Follow the message; the last one says to delete that annotation. |
| **Update Volume Positions** dialogs: `Open a volume before updating volume positions.`, `The volume's default transform ({name}) is not loaded, so volume positions cannot be updated. Reopen the volume once it loads.`, `No sections to update.`, `The status bar is already showing another task.`, `A volume position correction is already running. Cancel it and start a new one?` | The command was started in a state it cannot run in. | Do what the message says. `Volume position update failed.` (with the reason) reports a failed run: report it. |
| **Could not save annotation** dialog: `{n} of {m} points of the {shape}, the first at ({x}, {y}), lie outside the region this section's transform maps, so it cannot be saved in section coordinates. Move those points onto the aligned tissue and try again.` followed by `The annotation keeps its previous shape.` | You moved a point or the whole shape where the section's registration has no mapping. | Move those points onto the aligned tissue and try again. |
| Status line, when annotations load: `The server denied access: {detail}. Sign in again; if it still fails, ask for access to this volume.` (long details are cut; the next step is always at the end) | Your sign-in expired, or your account lacks access to this volume. | Sign in again; if it still fails, ask for access and quote the detail. |
| **Review Changes** feed: `The review feed could not load recent changes from the server ({reason}), so it shows only changes made since. Check the connection and press Apply to try again.` | The feed's request for recent changes failed. Changes from the sections you view still arrive. | Check the connection, then press **Apply**. See [Watch others' edits with the review feed](../how-to/watch-others-edits-with-the-review-feed.md). |

## Segmentation

The segmentation messages for proposals and the paintbrush are in
[Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md). Those below come from
the right double-click menu and the mask editor.

| Message | Cause | What to do |
|---|---|---|
| **Select Segmentation Service** dialog: `A signed-in bearer token is required to list segmentation services. Sign in again, then retry.` | You started Viking without signing in (or the token is gone). | Restart Viking and sign in with your account. |
| **Select Segmentation Service** dialog: `The Identity Server URL for this session is unknown. Sign in again, then retry.` | The session did not record the login server. | Restart Viking and sign in. |
| Status line: `Segment returned an empty mask — try another point.` | The server found nothing around the point. | Click on the cell body, or use the paintbrush. |
| Status line: `Segment skipped: image upload failed.` or `... mosaic tiles were not ready.` | Tiles had not loaded, or the upload failed. | Wait for the section's tiles, then try again. |
| Status line: `Segment skipped: no segmentation service is available.` | No service is chosen or reachable. | Choose one under **Annotation → Select Segmentation Service…**. |
| Status line: `Segment failed.` or `Segment failed: {reason}` | The server returned an error. | Retry; report the reason if it repeats. |
| **No Polygon Selected** dialog: `No polygon selected. Please click inside a segmented polygon to finalize.` | Finalize was pressed with no proposal under the pointer. | Click inside the proposed outline. |
| **Invalid Polygon** dialog: `Invalid polygon (less than 3 points).` | The proposal has too few points to be a polygon. | Segment again, or draw the outline with the pen. |
| **Error** or **Error Creating Annotation** dialog: `Error creating annotation: {reason}`, `Could not create polygon: {reason}` | The outline could not be turned into an annotation. | Retry; report the reason if it repeats. |
| **Error** dialog: `Failed to launch segmentation: {reason}` or `Failed to segment the edited mask: {reason}` | The segmentation server rejected or could not take the request. | Check the service under **Annotation → Select Segmentation Service…**; retry. |
| **Segment** dialogs: `There is no open section viewer to segment in.`, `This circle could not be mapped onto the volume.` | No section is open, or the circle is outside the mappable area. | Open a section; use a circle inside the tissue. |
| **Edit mask** dialog: `The edited mask is empty, so there is nothing to segment from.` | You erased the whole mask. | Paint some mask first. |
| **Edit mask** dialog: `There is no segmentation service to send the edited mask to.` | No service is chosen. | Choose one, then retry. |
| **Edit mask** dialog: `This polygon is too small to make a mask.` or `This polygon could not be mapped onto the volume.` | The polygon is smaller than a mask, or lies off the mappable area. | Zoom in and use the paintbrush instead. |
| **Edit mask** dialog: `The edited mask spans {n} tiles. The segmentation server accepts a mask of at most 256 tiles (about 16384 pixels across).` | The mask is bigger than the server's limit. | Paint a smaller area, or split the cell into parts. |
| **Paint mask** dialog: `This proposal has no outline to paint from.` or `Failed to open the mask painter: {reason}` | The proposal has no shape yet, or the painter failed. | Accept the proposal first, or retry. |

## Export, screenshots and cache

Exporting annotations is a separate tool, not part of the client: see
[Export annotations](../how-to/export-annotations.md).

| Message | Cause | What to do |
|---|---|---|
| **Export Tiles** dialog: `Could not export tiles: {reason}`; **Export frames** dialog: `Could not export frames: {reason}` | See [Make figures from a volume](../how-to/capture-images-and-frames.md), Troubleshooting. | |
| **Frame list** dialog: `Row {n} of the frame list could not be read: ...` | See [Make figures from a volume](../how-to/capture-images-and-frames.md), Troubleshooting. | |
| **Error** dialog: `There is no section # {Z} in the volume.` | The section number is outside the volume. | Use a number that exists. |
| **Screen capture** dialog: `Could not save the screenshot: {reason}` | See [Make figures from a volume](../how-to/capture-images-and-frames.md), Troubleshooting. | |
| **No section selected** dialog: `Please select a section or press cancel.` | OK pressed with no section chosen. | Pick a section. |
| **Contrast** dialog: `The channel on screen is not a quantized channel that Viking can adjust. Pick a quantized channel under Section → Channel, then try again.` | See [View molecular channels](../how-to/view-molecular-channels.md#molecular-channels-troubleshooting). | |
| Status line: `Image cache could not be fully cleared.`, with the dialog **Exception clearing cache**: `An exception occurred deleting the cache at {path} ... You may continue to use Viking` | A cache file was in use. | Close other Viking windows, then clear it again; or delete the folder named in the dialog. |

## Settings, bookmarks and graphics

| Message | Cause | What to do |
|---|---|---|
| **Property Sheet** dialog: `Unable to save changes: {reason}` | A settings or properties change could not be saved. | Read the reason; the usual cause is a read-only folder or file. |
| **Set scale** dialog: `"{unit}" is not a unit of measure Viking knows. Pick one from the list, for example nm or um (case matters: mm is millimetres, Mm megametres).` | The unit typed into the scale box is not valid. | Pick a unit from the list. |
| **Change Log** dialog: `The change log could not be read from {path}: {reason}` | The change log file is missing from the install. | Reinstall Viking. |
| Bookmarks: `I could not read your bookmark.xml file, so I moved it to: {path} ...` | The bookmarks file is damaged. Viking set it aside. | The dialog says how to recover it: replace the `xmlns` attribute on `root` with `http://tempuri.org/BookmarkSchema.xsd`. |
| **Bookmarks** dialog: `Viking could not save your bookmarks, so the last change is not saved. Check that the disk is not full and that the bookmark file is not open in another program, then try again. ...` with the file path and `Details: {reason}`. | The bookmark file could not be written. | Follow the text; check the file and the folder's permissions. |
| **Bookmarks** dialog: `Could not read the bookmark file {path}: {reason}` and, depending on where you opened it, `Nothing was imported; your bookmarks and the file are unchanged.` or `The file was not opened and was not changed.` | The file is not valid bookmark XML. | Nothing was changed; export again from the source, or open a different file. |
| **Import settings** dialog: `Viking could not import the settings from {path}: {reason}` followed by `Nothing was changed; your current settings stay in use.` or `Some settings may already be imported. Restart Viking to use them, or import the file again.` | The file is not a Viking settings export, or a newer Viking made it. | Follow the second sentence; export again from a Viking of the same or an older version. |
| **Bookmarks** dialog: `Viking could not keep a backup copy of your bookmarks before saving them. Your bookmarks are still saved.`. | The backup copy made before a save could not be written. | Nothing is lost. For your own backup, right-click the bookmark folder and choose **Export > XML...**. |
| **Bookmarks** dialog: `Viking saved your bookmarks but then could not find the saved file, so the last change was not saved and the previous bookmarks were put back.`. | The bookmark file vanished during a save. | Right-click the bookmark folder and choose **Export > XML...** to keep a copy. Report it if it repeats. |
| **GPU device removed** window, a report with the graphics driver's text | Windows reset the graphics driver while Viking was drawing. Viking saves the report and shows it once. | Restart Viking. Update the graphics driver. If it repeats, report the saved report file. |
| **Graphics card not supported** dialog: `Viking cannot draw images on this computer: its main graphics card does not support the 3D graphics (DirectX) features Viking needs. Update the graphics card driver ... On a remote desktop or virtual machine, run Viking on a computer with its own graphics card instead.`. | The computer's default graphics card is too old, or Windows picked the wrong one. | Update the driver. If the computer has two graphics cards, choose the faster one for Viking in Windows graphics settings. |
| **Viking error** window: `Viking hit an unexpected error. You can keep working, but save your work soon; if Viking misbehaves, restart it. Please press Copy and send the text to the Viking developers with a note of what you were doing.` then `Details:` and a stack trace. | A program error Viking did not expect. | Press **Copy**, save your work, restart Viking if it misbehaves, and report the text. |
