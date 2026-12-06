---
page-kind: reference
sources:
  - Viking-Net4.8:Clients/Viking/**/*.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/**/*.cs
  - Viking-Net4.8:Clients/VolumeModel/*.cs
---

# Viking error and warning messages

The messages the Viking client (the WCF client, branch `Net4.8`) shows in dialogs and status lines, grouped by area,
each with its cause and what to do.

Text in `{braces}` is a value Viking fills in (a name, an ID, the server's own error text). Messages that appear
in a dialog are marked **dialog** with the dialog's title; the others appear on a status line. Login, volume and
server messages that the how-to pages already explain are not repeated here:

- Login, volume list, volume address, **Authentication Error**, **Volume Load Failed**, **Transforms Missing**,
  **Viking could not load annotations**: [Connect to a volume and log in](../how-to/connect-to-a-volume.md).
- Pen Mode, auto-segment proposals, **Segment skipped**, **No segmentation service is selected**:
  [Draw outlines with the pen and segmentation](../how-to/draw-outlines-pen-and-segmentation.md).

When you report a message, copy its text (Ctrl+C in a dialog) and add the Viking version from **Help → Version Info**.

## Login and volumes

| Message | Cause | What to do |
|---|---|---|
| `Authenticating to {Identity Server URL}...`, `Login successful!` | Progress, not an error. | Wait. |
| `Error: {text}` under the login page | Login could not finish; the text is the network or server reason (for example the Identity server did not respond). | See the table in [Connect to a volume and log in](../how-to/connect-to-a-volume.md). |
| `The launch link could not be used (unreadable token); please sign in.` | Viking was started from a link (for example from a web page) whose sign-in token could not be read. | Type your username and password. |
| **Viking** dialog: `Sign-in completed, but the access token could not be read. Annotation loading will fail.` | The Identity server accepted the login but sent a token Viking cannot parse. | Sign in again. If it repeats, update Viking, then report it. |
| `Error: Volume URL is not available. Please enter URL manually.` or `Error: Volume URL is empty` | The chosen volume has no address, or the manual address box is empty. | Paste the volume's `.VikingXML` address into **Volume URL:**. |
| `Volume list unavailable. Please use manual entry or recent volumes.` | The volume list could not be fetched. | Use **Recent Volumes** or the manual address. |
| `Cannot load segmentation services from server. Use manual entry or recent services.`, `Segmentation service list unavailable. ...`, `No segmentation services available. ...` | Viking could not get the list of segmentation services, or your account has none. | Pick **None** to work without segmentation, or enter a service address given to you. |
| `No authentication token available` (segmentation service page) | You are not signed in, or the token expired. | Restart Viking and sign in. |
| `Segmentation service endpoint is not available. Please enter one manually.` | The chosen service has no address. | Choose another service or type its address. |
| `No annotation servers were listed for this volume.` | The volume lists no annotation server. | You can view images only. Ask the volume's owner. |
| `Failed to copy URL: {reason}` and `Failed to copy endpoint: {reason}` | Another program held the Windows clipboard. | Click the copy button again. |
| **Volume Load Failed** dialog: `Could not load the volume from: {URL} ... Reason: {text}`, and **Loading Error**: `Error loading volume: {text}` | The volume's files could not be read. Viking closes. | Read the **Reason** line, then see [Connect to a volume and log in](../how-to/connect-to-a-volume.md). |
| **Error** dialog: `Could locate path attribute for volume. Chances are the XML definitation for this volume has not been updated.` | The `.VikingXML` file lacks a path Viking needs (the text has typos in the program). | Ask the volume's owner to update the `.VikingXML` file. |
| **Error** dialog: `The name of each directory in a volume must start with a number indicating which section the directory contains.` | A section folder in the volume has a name without a section number. | Report the folder named in the dialog to the volume's owner. |
| **Update Available** dialog: `A new version of Viking ({new version}) is available.` | A newer release is published. | Click **Yes** to install; Viking closes and restarts. |
| **Update Error** dialog: `Error downloading update: {text}` or `Error applying update: {text} Please restart the application manually. The update will be applied on the next launch.` | The update download or install failed. | Restart Viking. If it repeats, install the current version from the site where you got Viking. |
| `Could not load module: {name}` (dialog) | A Viking extension named in the text failed to load. | Reinstall Viking; report it with the name. |

## Annotation and linking

| Message | Cause | What to do |
|---|---|---|
| **Client <-> Server Error** dialog: `Server did not send proper response to save request. The change was probably not saved.` followed by the exception | A save did not reach the annotation server, or the reply was lost. | Reload the section and check whether the change is there. Repeat it if not. If it repeats, report the exception text. |
| **Recoverable Error** dialog: `Could not create link between locations.` or `... between structures.` followed by the server's reasons | The server refused the link (for example it already exists, or the structures may not be linked). | Read the reasons under the first line. They come from the database. |
| **Recoverable Error** dialog: `The new linked location must be on a different section. Location links cannot be linked on the same section.` | You started a linked location on the section you are already on. | Move to another section first. For a long thin shape on one section, draw a polygon. |
| **Recoverable Error** dialog: `The chosen point is outside mappable volume space, location not created` | The point is outside the area the section's transform covers. | Click inside the tissue image. |
| **Merge error** and **Split error** dialogs (text is the server's own message) | The server refused to merge or split the structures. | Read the message; it names the reason. Check both IDs and your access. |
| **Delete structure** dialog (warning): `{structure} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume.` | You tried to delete another user's structure without Review access. | Ask a reviewer to delete it, or ask for Review access. |
| **Delete structure** dialog (question): `Delete {structure} and its {n} locations? This permanently erases ... It cannot be undone.` | Confirmation, not an error. | **No** is the default button. Click **Yes** only when sure. |
| **Merge polygons** dialog: `The new outline overlaps another polygon of this structure (location {ID}). Merge them into one?` | A change type or redraw made an outline overlap another polygon of the same structure. | **Yes** merges them; **No** keeps both. |
| **Goto Location** dialog: `Location ID {ID} was not found in volume {volume}. Structure and Location IDs are numbered per volume.` | The ID does not exist in this volume. | Check the volume. The same number in another volume is a different location. |
| **Goto Location** dialog: `Location ID {ID} could not be loaded in volume {volume} because the annotation service denied access. The ID may still exist.` | Your account may not read that location. | Ask for access. |
| **Error** dialog: `No structure found with that ID` | The structure ID does not exist. | Check the number. |
| **Go to Structure** dialog: `Structure {ID} has no locations to go to.` | The structure has no locations yet. | Nothing to show; delete it if it is stray. |
| **Go to Structure** dialog: `Could not go to structure {ID}: this annotation server has no OData service to find its locations.` (also `Could not load location {L} of structure {ID}.` and `Could not go to structure {ID}: {reason}.`) | The server answering for this volume cannot list locations, or the request failed. | Report the server and the reason. |
| Status line: `This annotation server has no OData service to list {things} from.` | The structure or location list needs the server's OData service, which this server lacks. | Report the server. |
| Status line: `Could not load the {things}: {reason}.` or `Loaded {n} {things}, then the rest failed: {reason}.` | The list loaded only in part. | Use the retry offered beside the message. |
| **Could not save Polygon** dialog (text is the reason) | The polygon's shape could not be stored (the text gives the reason). | Redraw the outline. The text names the problem. |
| **Error** dialog: `Failed to update location shape: {reason}` | A shape edit could not be mapped back to the mosaic or saved. | Undo the edit and retry it; report the reason if it repeats. |
| **Convert to Polygon** dialog: `There is no open section viewer to convert in.` or `This circle could not be mapped onto the volume.` | The circle is outside the area the section's transform covers, or no section is open. | Open a section view, or work on a circle inside the tissue. |
| Status line: `The overlap was not assigned: {reason}` and the messages `That cell is not part of this overlap.`, `The other outline cannot be mapped on this section, so it was not changed.`, `The overlap covers all of structure {ID} here, so nothing would be left of it. Delete that annotation instead.` | **Give overlap to** could not change the other cell's outline. | Follow the message; the last one says to delete that annotation. |
| **Update Volume Positions** dialogs: `Open a volume before updating volume positions.`, `The volume's default transform ({name}) is not loaded, so volume positions cannot be updated. Reopen the volume once it loads.`, `No sections to update.`, `The status bar is already showing another task.`, `A volume position correction is already running. Cancel it and start a new one?` | The command was started in a state it cannot run in. | Do what the message says. `Volume position update failed.` (with the reason) reports a failed run: report it. |

## Segmentation

The segmentation messages for proposals and the paintbrush are in
[Draw outlines with the pen and segmentation](../how-to/draw-outlines-pen-and-segmentation.md). Those below come from
the right-click menu and the mask editor.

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
| **Export Tiles** dialog: `Could not export tiles: {reason}` and **Export frames**: `Could not export frames: {reason}` | The destination folder could not be written (permissions, full disk) or the tiles could not be read. | Pick another folder with free space. |
| **Error** dialog: `There is no section # {Z} in the volume.` | The section number is outside the volume. | Use a number that exists. |
| **Screen capture** dialog: `Could not save the screenshot: {reason}` | The target file could not be written. | Choose another folder or file name. |
| **Error** dialog: `Error creating meta-data file for screen capture: ...` | The screenshot's side file could not be written. | Choose a folder you may write to. |
| **No section selected** dialog: `Please select a section or press cancel.` | OK pressed with no section chosen. | Pick a section. |
| **Contrast** dialog: `The channel on screen is not a crushed channel that Viking can adjust.` | The contrast editor works only on channels Viking can adjust, and this one is not. | Switch to a different channel. |
| Status line: `Image cache could not be fully cleared.`, with the dialog **Exception clearing cache**: `An exception occurred deleting the cache at {path} ... You may continue to use Viking` | A cache file was in use. | Close other Viking windows, then clear it again; or delete the folder named in the dialog. |

## Settings, bookmarks and graphics

| Message | Cause | What to do |
|---|---|---|
| **Property Sheet** dialog: `Unable to save changes: {reason}` | A settings or properties change could not be saved. | Read the reason; the usual cause is a read-only folder or file. |
| **Set scale** dialog: `"{unit}" is not a unit of measure Viking knows. Pick one from the list, for example nm or um (case matters: mm is millimetres, Mm megametres).` | The unit typed into the scale box is not valid. | Pick a unit from the list. |
| **Change Log** dialog: `The change log could not be read from {path}: {reason}` | The change log file is missing from the install. | Reinstall Viking. |
| Bookmarks: `I could not read your bookmark.xml file, so I moved it to: {path} ...` | The bookmarks file is damaged. Viking set it aside. | The dialog says how to recover it: replace the `xmlns` attribute on `root` with `http://tempuri.org/BookmarkSchema.xsd`. |
| Bookmarks: `An exception occurred saving the bookmark file: {reason}`; `Could not parse bookmark XML: {reason}`; `Could not parse provided XML File: {reason}` | The bookmark file could not be written, or an imported file is not valid. | Check the file and the folder's permissions. |
| Bookmarks: `For some reason Viking can't find: {file} ... The last change was not saved.` | The bookmark file vanished during a save. | Use **Export → XML** on the bookmarks tab to keep a copy. |
| **GPU device removed** window, a report with the graphics driver's text | Windows reset the graphics driver while Viking was drawing. Viking saves the report and shows it once. | Restart Viking. Update the graphics driver. If it repeats, report the saved report file. |
| `Default graphics adapter does not support XNA` | The computer's default graphics card is too old, or Windows picked the wrong one. | Choose the faster graphics card for Viking in Windows graphics settings. |
| **Unhandled exception** window with a stack trace | A program error Viking did not expect. | Copy the text, restart Viking and report it. |

## Regenerate the raw list

The list of strings in the code, with file and line, comes from a script. Run it after the client changes and compare
with this page:

```text
python media/scripts/viking_error_strings.py > viking_error_strings.md
```

It needs only the Python standard library and reads `D:\src\git\Viking-Net4.8\Clients` (`--root` changes that). It
lists every string passed to `MessageBox.Show`, `ErrorDialog.Show`, `ShowTransientStatus`, `SetStatus`,
`SetViewModelStatusMessage`, `LogAndShowOnce` and `StatusMessage =`, except inside `#if DEBUG`.
