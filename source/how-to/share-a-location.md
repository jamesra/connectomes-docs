---
page-kind: how-to
sources:
  - viking-net48:Clients/Viking/LocalBookmarks/FolderUIObj.cs at 1a5191e21
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.cs
  - Viking-Net4.8:Clients/Viking/NGVV/Util/Util.cs
  - Viking-Net4.8:Clients/Viking/NGVV/VikingDeepLinkParser.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.cs
  - Viking-Net4.8:Clients/Viking/Viking/Program.cs
  - Viking-Net4.8:Clients/Viking/Viking/VikingProtocolRegistration.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/**
  - Viking-Net4.8:VikingChangelog.md
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/VikingLaunchController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/VikingLaunchCodeService.cs
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Locations (location 5520 of cell 180)"
  - "connectomes-docs:media/scripts/viking_clips/clips/go-to-a-position.yaml"
  - viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
  - viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs at 1a5191e21
---

# Share a location in a volume

How to send a collaborator to the spot you are looking at in a volume: as a position they paste into Viking, as a
{term}`location` number, as {term}`bookmarks <bookmark>`, or as a link that opens Viking there.

Positions and location numbers belong to one {term}`volume`. Say which volume (for example RC1) every time you share
one; your collaborator must open the same volume ([Connect to a volume](connect-to-a-volume.md)).

| Method | Best for | Needs |
|---|---|---|
| Copy the position (Ctrl+C, then Ctrl+G) | One spot, sent in chat or email | Viking on the receiving PC |
| Location number (F12) | An annotated spot: a synapse, a gap junction, a point on a cell | Viking on the receiving PC |
| Bookmarks (Export XML) | A list of spots with names and comments | Viking on the receiving PC |
| `viking://` link | One click from the chat to the spot | Viking on the receiving PC |

## Copy the position you are looking at

1. Point the mouse at the spot in the viewer. The status bar shows the position under the mouse.
2. Press **Ctrl+C**. Viking copies the position as text, for example:

   ```text
   X: 64047.3	Y: 51000.9	Z: 3	DS: 2.00
   ```

   X and Y are in {term}`volume space`, Z is the {term}`section` number, and DS is the zoom ({term}`downsample`).
   The numbers always use a decimal point.
3. Paste the text into your message, with the volume name.

To open a position someone sent you:

1. Copy their text (all four numbers, in order).
2. In Viking, press **Ctrl+G**, or choose **Commands → Go to X, Y, Z**. The **Go to X, Y, Z** box opens with X, Y, Z
   and Downsample.
3. Press **Ctrl+V** in the box. Viking fills the four fields from the pasted text, in order; labels such as `X:` are
   ignored.
4. Click **Go**.

The view moves to that section, place and zoom. The movie shows the **Go to X, Y, Z** box filled in, then the jump
(7 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Go to a position movie: X, Y, Z and downsample are filled in the Go to X, Y, Z box and the view moves to RC1 section 185 at that point. Text version below." poster="../_static/figures/viking-clips/go-to-a-position-still.png">
  <source src="../_static/figures/viking-clips/go-to-a-position.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/go-to-a-position.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/go-to-a-position.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the view starts zoomed out on section 100 of RC1, with many labelled cell bodies. The **Go to X, Y, Z**
box opens with X 62890, Y 49338, Z 185 and Downsample 1 filled in. After **Go**, the view shows section 185 at
downsample 1, close in on a ribbon synapse at the edge of cell 180 (label "C 180"), with cells 94622 and 6169 beside
it.

## Share a location number

Every annotation point has a location number. It is the most exact way to point at a synapse or gap junction, because
the number follows the annotation if it is moved.

1. Right double-click the annotation (or middle double-click it, e.g. with a pen side button set to **Middle Click**)
   and choose **Copy Location ID: {number}**. Viking copies the number.
2. Send the number and the volume name.

To open it: press **F12**, or choose **Annotation → Go to Location ID**. Type the number in the **Enter Location ID** box
and press Enter or click **Go** (the box stays open for the next number), or click **OK** to jump and close it ([Find a cell](find-a-cell.md) covers the same box for structures).

## Keep and share bookmarks

Bookmarks are named, saved positions, kept per volume on your PC. They are listed on the **Bookmarks** tab next to the
**Sections** tab, and drawn in the viewer as stars.

Make and organise bookmarks as in [bookmarks and measuring](bookmarks-and-measuring.md).

Send bookmarks to a collaborator:

1. Right-click the folder to share and choose **Export → XML...**. Save the file.
2. Send the file, with the volume name.

Open bookmarks someone sent you:

1. On the **Bookmarks** tab, right-click empty space and choose **Open Bookmark File as a Separate List...**, or drag the `.xml` file onto the
   tab.
2. The file appears as its own list. Viking saves changes to that list back into that file, not into your own
   bookmarks. To stop showing it, right-click its top folder and choose **Remove**; the file is not deleted.

To copy someone's bookmarks into your own list instead, right-click one of your folders and choose **Import Bookmark File into This Folder...**. **Open Bookmark File as a Separate List...** keeps the file as its own list; **Import Bookmark File into This Folder...** copies its bookmarks into that folder of your list.

**Export → HTML...** writes a web page listing each bookmark's name, position and comment. Each
name is a `viking://` link (below) that opens the spot.

## Send a link that opens Viking

Viking registers the `viking://` link type for your Windows account each time it starts. A link has this form:

```text
viking://open?volumeName=RC1&location=5520
viking://open?volumeName=RC1&location=64047,51001,3,2
```

- `volumeName` is the volume's name as listed in Viking's **Select Volume** page.
- `location` is a location number, or `X,Y,Z` with an optional fourth number for the downsample. Use whole numbers:
  a comma inside a number breaks the list. A location number wins over coordinates.

Location 5520 is a point on cell 180 in RC1, on section 3.

To open a link: paste it into the Windows **Run** box (**Win+R**) or a browser's address bar and allow it to open
Viking. Chat apps and email programs may not make `viking://` text clickable.

What happens:

- Viking already has that volume open: the open Viking goes to the spot.
- Otherwise: a new Viking starts with the volume chosen. Sign in (or click **Anonymous** for a public volume such as
  RC1), and Viking opens the volume at the spot.

**Viking Test** registers `viking-test://` instead, so it never takes over links meant for Viking. Write
`viking-test://open?...` to open a spot in Viking Test.

### From the Identity website

The Identity website (where you manage your account) has an **Open in Viking** button on each volume's page. It signs
you in through the website and opens Viking on that volume without the login window. A volume with several copies
under one name, such as RC1, opens in the Viking that has that exact copy open.

The same route can carry a spot. Add this path to the Identity website's address:

```text
/VikingLaunch/CreateCode?volumeName=RC1&location=5520
```

The collaborator needs an account on the Identity website with access to the volume; the website asks them to sign in
first.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| **Go to Location ID** box: `Location ID {number} was not found in volume {volume}.` and `Structure and Location IDs are numbered per volume.` | The number belongs to another volume, or the annotation was deleted. | Open the volume it came from. Ask the sender which volume they meant. |
| **Go to Location ID** box: `Location ID {number} could not be loaded in volume {volume} because the annotation service denied access.` | Your account (or Anonymous) may not read this volume's annotations. | Sign in with an account that has access, or ask for access. |
| Login window: `The launch link could not be used ({reason}); please sign in.` | An **Open in Viking** link's one-use code expired (it lasts 5 minutes), was already used, or the Identity server could not be reached. | Sign in in that window; Viking still opens the volume. Click **Open in Viking** again for a fresh code. |
| **Go** stays disabled in the **Enter Location ID** box | The number is not in the open volume. | Check the volume and the number. |
| Clicking or running a `viking://` link does nothing, or Windows asks which app to use | Viking is not installed for this Windows account, or has not started since it was installed. | Install Viking ([Install Viking](install-viking.md)) and start it once. |
| A link opens Viking but the view stays at the volume's default place | The coordinates are not three numbers (for example a decimal comma split them), or the link uses the Ctrl+C text. | Write `location=X,Y,Z` with whole numbers, or use a location number. |
| A bookmark HTML page's links point at a web address instead of `viking://open` | The page was exported a while ago, with links to an old installer address. | Export it again, or use the positions in the page with Ctrl+G, or send the XML export. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
