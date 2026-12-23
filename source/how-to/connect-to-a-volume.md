---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking.UI.WPF/LoginWindow.xaml*
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/LoginControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/VolumeSelectionControl.xaml*
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/AnnotationServerSelectionControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/*.cs
  - Viking-Net4.8:Clients/WCFTokenInjector/TokenErrorHelper.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/UserCredentialsControl.cs (sign-in POST validates the server certificate)
  - "viking-net48:Clients/Viking.UI.WPF/ViewModels/VolumeSelectionViewModel.cs at c5829f385"
  - Viking-Net4.8:Clients/Common/VolumeUrls.cs
  - Viking-Net4.8:Clients/Viking/NGVV/VikingApplicationContext.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.Designer.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/AboutBox.cs
  - Viking-Net4.8:Clients/Viking/Viking/Program.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs
  - Viking-Net4.8:Documentation/source/Client/*.rst
---

# Connect to a volume and log in

How to log in to Viking, open a volume from the list or from your own address, and what to do when it fails.

Viking asks for these in one window, in order: log in, pick a {term}`volume`, pick an {term}`annotation server`
(only when there is more than one), pick a {term}`segmentation service`. Each step below names the buttons as they
appear.

What each choice means for your tracing: the volume fixes the images and how the sections are aligned to each other; the annotation server holds
the traced cells, synapses and gap junctions, so a different server shows a different set of annotations on the same images. The
segmentation service only supplies proposed outlines; it changes nothing you have traced.
## Log in

1. Start Viking ([Install Viking](install-viking.md) if you don't have it). The **Viking Login** window opens.
2. Type your **Username** and **Password**. Leave **Identity Server URL** (the address of the {term}`Identity server`, the server that checks your password)
   as it is unless the lab gave you a different address. Viking sends the password only to a sign-in server whose certificate is valid.
3. Tick **Remember my credentials** if you want Viking to fill them in next time. The password is kept encrypted for
   your Windows account only.
4. Click **Login**. To browse without an account, click **Anonymous** instead; you can view volumes that allow
   anonymous access but cannot annotate.

You need an account to annotate. Ask the volume's owner for one, or for a password reset.

## Open a volume from the list

1. After login the **Select Volume** page opens. **Available Volumes** lists the volumes your account may open, grouped
   by organization. **Recent Volumes** lists the ones you opened before; the most recent is already selected.
2. Click a volume. Its address appears under **Selected URL:** and its description below it.
3. Double-click it, or click **Select**. The status line shows "Validating volume endpoint..." and then "Requesting
   volume permissions...".
4. If the **Select Annotation Server** page appears, pick the server you were told to use (the default is marked
   "(default)") and click **Continue**.
5. On **Select Segmentation Service**, pick a service and click **Select**, or click **None** to work without
   segmentation (the page says: "Optional: a segmentation service outlines cells for you. Choose None to view and annotate by hand."). You can change it later with **Annotation → Select Segmentation Service…**.
6. A small window shows the download of the volume's section {term}`transform`s, then the main window opens on one
   whole section. On the first start of a new Viking version a **Viking Change Log: what's new in <version>** window opens over it; close it.

### What you'll see

Zoomed in on a labelled cell of RC1, the view looks like this (10 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Open RC1 movie: Viking opens RC1 on labelled cell bodies and zooms in on cell 180. Text version below." poster="../_static/figures/landing/open-rc1-poster.jpg">
  <source src="../_static/figures/viking-clips/open-rc1.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/open-rc1.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/open-rc1.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the view opens on a field of cell bodies in RC1, each traced cell filled with a colour and labelled
with its structure number ("C 180"). It zooms in on cell 180 until the membranes around it and the texture of its
nucleus are visible.

Press + and - (or the mouse's back and forward buttons) to move between sections at the same place (10 s):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Move between sections movie: plus and minus step through neighbouring sections at the same place. Text version below." poster="../_static/figures/viking-clips/move-between-sections-still.png">
  <source src="../_static/figures/viking-clips/move-between-sections.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/move-between-sections.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/move-between-sections.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: Viking steps up through seven serial sections of RC1, one per second, at the same place. The section
number on the left counts up. Cell 180 is drawn on some sections; on the others a smaller circle marks where it continues,
and the neighbouring cells change shape from section to section.

## Open a volume from its address (custom endpoint)

Use this for a volume that is not in **Available Volumes**, for example a test copy or a volume on another server.

1. On **Select Volume**, open **Advanced: Enter Volume URL Manually**. It opens by itself when you are not signed in (anonymous) or when the
   volume list could not be loaded.
2. Paste the address into **Volume URL:**. It must point to the volume's {term}`VikingXML` file, for example
   `https://<server>/<volume>/volume.vikingxml`. If the last part of the address has no dot, such as
   `https://<server>/<volume>` or `https://<server>/RC1.v2/`, Viking adds `/volume.vikingxml` for you. If the last part has
   a dot (`.../SliceToVolume.VikingXML`), the address is used exactly as typed.
3. Click **Select**, then go on from step 4 of the list above.

While **Volume URL:** has text in it, **Select** opens that address, not the volume selected in the list. Clear the
box to go back to the list.

The address is added to **Recent Volumes**, so next time you can double-click it there.

(connect-troubleshooting)=
## If it doesn't work

Copy the message text from the status line or the dialog. Messages appear in two places: the status line under the
page you are on, and a dialog box.

| Message | Cause | What to do |
|---|---|---|
| `Error: The identity server ({host}) did not respond in time. Check your network and VPN connection, then try again.` or `Error: Could not connect to the identity server ({host}) ({reason}). Check your network and VPN connection, then try again.` (on the login page) | The message names the server that failed: the Identity server (the login server) or, as `the volume host ({host})`, the server that holds the volume. "Did not respond in time" means it really timed out; "Could not connect" gives the reason Windows reported (refused, name not found). | Check that other web sites load and that your VPN is connected (refresh it if your volume needs one). If they do, the named server is down: report it (below), with the host name from the message. |
| `Login failed: Incorrect username or password, or the account may be locked or disabled.` | Wrong username or password, or the account is not active. | Retype the password (check Caps Lock). Still failing: ask the volume's owner for a reset. |
| `Invalid Identity Server URL` | The **Identity Server URL** box is empty or not a full address. | Restore the address the lab gave you, including `https://`. |
| `Cannot load volumes from server. Use manual entry or recent volumes.`, `Volume list unavailable. Please use manual entry or recent volumes.` or `No volumes available from server. Use manual entry or recent volumes.` | Viking could not get the volume list, or your account has no volumes yet. | Double-click a volume under **Recent Volumes**, or enter its address (custom endpoint, above). If you expected volumes, ask for access. |
| `Volume endpoint request timed out` | The server that holds the volume did not answer within 10 seconds. When every volume on one server does this, that server is down. | Try a volume on another server to confirm. Report the server as down (below); retry later. |
| `No volume at this address (404). Check the address in the volume list.` | The address is wrong, or the volume moved. | Check the address for typos. Select the volume from **Available Volumes** instead of an old recent entry. |
| `The volume server refused access ({401 or 403}). Sign in again; if it still fails, ask for access to this volume.` | The volume server did not accept your sign-in, or your account lacks access to this volume. | Sign in again; still refused: ask for access to the volume. |
| `The volume server answered {number} {status}. Check the address, or try again later.` | Any other status from the volume server. | Check the address; retry later. |
| `Unable to connect to volume endpoint: ...` | The server name does not resolve or refuses the connection. | Check the address and your network (VPN, if your volume needs one). |
| **Authentication Error** dialog: `Failed to authenticate to volume:` followed by `Name cannot begin with the '1' character, hexadecimal value 0x31. Line 2, position 351.` (the character and position vary) | The address answered, but not with a `.VikingXML` file: usually a web page, a folder listing or an error page. Viking tried to read it as XML. | Point **Volume URL:** at the `.VikingXML` file itself. Open the address in a web browser: it must show XML with a `<Volume` element near the top. |
| **Authentication Error** dialog: `Failed to authenticate to volume:` followed by `Volume element not found in XML` or `Volume name not found in XML` | The file is XML but not a valid `.VikingXML` volume description. | Use the correct file; ask the volume's owner. |
| **Authentication Error** dialog: `Failed to authenticate to volume:` with any other text | The Identity server refused permission for this volume, or could not be reached. | If the text mentions time or network, the Identity server is down. Otherwise your account may lack access to this volume: ask for it, and quote the text. |
| **Volume Load Failed** dialog: `Could not load the volume from: ...` | Login worked, but the volume's files could not be downloaded. | Viking closes. Start it again; if it repeats, report the volume's server (below). |
| **Transforms Missing** warning: `... section transforms (.stos) could not be loaded from the server ...` | Some section-to-section transforms did not download. Those sections are shown without their transform, so their images do not line up with their neighbours: a cell's profile can sit in the wrong place from one section to the next. Annotations cannot be saved on the sections the warning lists. | Close Viking and open the volume again; this usually fixes it. If it repeats, report it with the "First:" line from the warning. |
| **Viking** dialog: `Viking could not load annotations.` | The volume opened, but the annotation server refused or failed. | You can still view images. Report it as an annotation server problem (below) with the text from the dialog. |

## Reporting a problem

Include these in your report:

1. **The error text**, copied, not a screenshot. Windows dialogs copy their text with **Ctrl+C** while the dialog
   is in front.
2. **The Viking version**: **Help → Version Info** shows it ("Version 1.x.y.z"). **Help → Change Log** shows what
   changed in each version.
3. **The volume name and its address**: the address under **Selected URL:** on the **Select Volume** page (the
   copy button beside it puts it on the clipboard).
4. **Which part failed**:
   - the login (Identity server): the error appeared on the login page or mentions the identity server;
   - the volume: the error appeared on **Select Volume**, or as **Volume Load Failed** or **Transforms Missing**;
   - the annotation server: the volume's images show but annotations do not load or save.
5. **The Viking log**, if asked for: the newest file in `%LOCALAPPDATA%\Viking\Logs`.

Where to report:

- Problems with Viking, a volume or a server: tell the volume's owner.
- Mistakes on this page: [open a docs issue](https://github.com/jamesra/connectomes-docs/issues/new).

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
