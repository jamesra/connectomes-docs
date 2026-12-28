---
page-kind: how-to
sources:
  - "Viking@f3e6e49f6:Clients/Hamr/Hamr/MainWindow.cs (panel labels, menus, messages, status bar, save dialog)"
  - "Viking@f3e6e49f6:Clients/Hamr/Hamr/HamrText.cs (first-step text, structure box help, status bar texts, About)"
  - "Viking@f3e6e49f6:Clients/Hamr/Hamr.Core/StructureSearch.cs, StructureLookup.cs, MeshingOptions.cs (structure IDs and labels, messages)"
  - "Viking@f3e6e49f6:Clients/Hamr/Hamr/StructurePicker.cs (list of matching structures)"
  - "Viking@733523cca:Clients/Hamr/Hamr.Core/MeshFileType.cs, MeshFileNames.cs, MeshExporter.cs (file types, suggested name, object names, materials)"
  - "Viking@f3e6e49f6:Clients/Hamr/Hamr/BajajMultiTest.cs (loading text, right-click menu), HamrUpdates.cs (update bar)"
  - "Viking@733523cca:Clients/Hamr/Hamr.Core/VolumeReadFailure.cs, FailedSliceReport.cs (messages when a volume cannot be read, failed-slice list)"
  - "Viking@f3e6e49f6:ColladaIO/GltfSerializer.cs (scale object, axes)"
  - "Viking@733523cca:Clients/Hamr/Hamr/MeshCameraControls.cs, HamrChangelog.cs (camera, change log)"
  - "Viking@f3e6e49f6:Clients/Hamr/Hamr/HamrLoginWindow.cs (sign-in)"
  - "https://websvc.codepharm.net/Software/HamrTest/releases.win.json (Test build on the feed, checked 2026-12-24)"
---

# Make a 3D mesh of a cell with Hamr

Install Hamr, turn one traced cell into a 3D surface, save it, and open it in Blender.

Hamr (its window says **Hamr — Viking Mesh**) builds a mesh from the outlines and circles annotators drew for a
cell, including its child structures such as synapses. The example is cell 4568 of RC1, a cone bipolar cell in a public
volume. You need no
account: choose **Anonymous** when Hamr asks you to sign in.

```{figure} ../_static/figures/hamr/hamr_rc1_4568.png
:alt: Two views of the mesh of RC1 cell 4568. Seen along the section stack, a grey cell body about 7 micrometres across sits beside thin branches with many swellings, spread over about 21 micrometres. Some pieces of branch look separate in this view. Seen from the side, a stalk rises from the cell body and branches through about 15 micrometres of depth. Small coloured patches on the branches are synapses and other child structures.
:width: 100%

RC1 cell 4568 and its child structures, drawn from the file Hamr writes. Coloured patches are synapses and other
child structures.
```

```{raw} html
<p><a class="download-button" href="https://websvc.codepharm.net/Software/HamrTest/Hamr-win-Setup.exe">Download Hamr (Test build)</a></p>
```

## What you need

- A 64-bit Windows PC with a DirectX 11 graphics card.
- An internet connection. Hamr reads the annotations from the volume's server.
- The {term}`structure` number or the label of your cell. Viking shows both on the cell's labels
  ([Find a cell](find-a-cell.md)).
- To open the result: Blender 5 or another program that reads glTF (`.glb`) files.

## Install and start

1. Download [Hamr-win-Setup.exe](https://websvc.codepharm.net/Software/HamrTest/Hamr-win-Setup.exe) (about 190 MB).
2. Run it. This is a Test build and its installer is not signed, so Windows may show **Windows protected your PC**.
   Click **More info**, then **Run anyway**.
3. Start **Hamr Test** from the Start menu, if it has not started by itself.

Hamr opens with a sign-in window. Choose **Anonymous** for public volumes, or enter your Viking user name and password
and choose **Login** to see every volume you have access to. **Sign in...** in the panel opens it again.

```{figure} ../_static/figures/hamr/hamr_sign_in.png
:alt: The Viking Login window of Hamr, with empty Username and Password boxes, the Identity Server URL, a Remember my credentials box, and the buttons Login and Anonymous.
:width: 360px
```

When a newer version exists, a bar at the top of the window says **Hamr** *version* **is available.** Choose **Update
and restart**, or **Later**.

## Make the mesh

The settings are in the panel on the left. Until you press **Mesh**, the 3D view says what to do first.

1. In **Volume**, leave `RC1`. The arrow lists the volumes your account can see.
2. In **Structure IDs or labels**, type `4568`.
3. Leave the other boxes as they are. To mesh the cell without its synapses and other child structures, tick **Exclude
   child structures**.
4. Press **Mesh**.

```{figure} ../_static/figures/hamr/hamr_panel.png
:alt: The Hamr panel after signing in as Anonymous: Volume set to RC1, 4568 typed in Structure IDs or labels, Exclude child structures unticked, Advanced closed, the Mesh button, and under View the Invert Z axis box and Reset Camera button.
:width: 300px
```

The box takes several entries, separated by commas:

| Type | Hamr meshes |
|---|---|
| `180`, `180-185` | These structure IDs. Spaces can separate IDs too. |
| `CBb3` | Every cell whose label contains this text |
| `CBb?`, `CB*n` | Cells whose whole label fits, where `?` is one character and `*` any number of them |
| `"CBb3"` | The cell with exactly this label |
| `/^CBb[34]$/` | Cells whose label fits this regular expression |

Capital and small letters do not matter. When a label fits several cells, Hamr lists them and you choose which to
mesh. Hold Ctrl or Shift to choose more than one, or press **Select all**.

```{figure} ../_static/figures/hamr/hamr_choose.png
:alt: The Choose structures window: a line saying how many structures match CBb3, a table with the columns ID, Label and Type, and the buttons Select all, Mesh and Cancel.
:width: 360px
```

If you change one of these settings later, the panel says **Press Mesh to apply the changed settings.**

The bar at the bottom shows what is happening:

| Bottom bar | Meaning |
|---|---|
| **Loading structures:** *N*% | Hamr is downloading the annotations. The 3D view shows the same text. Wait. |
| **Correcting registration...** | Hamr is lining up the sections. |
| **Meshing:** *N* **of** *M* **structures** | The surface appears piece by piece. |
| **Meshed** *M* **structures** | Done. The text also says when the count includes child structures. |
| **Stopped:** *N* **of** *M* **structures are finished** | You pressed **Stop**. |
| **No failed slices** | Every part of the surface was built. |
| *N* **slice(s) could not be meshed, so the surface may have gaps there** | A slice is the gap between two neighbouring sections. *N* of them could not be built. Check the cell by eye before you measure it. |

While a cell loads or meshes, the **Mesh** button reads **Stop**. Finished structures stay after a stop. If none has
finished, the window goes back to how it was before the run.

For cell 4568, some slices cannot be meshed. **Details** says how many and why, and names any sections that the
registration correction does not reach. The bottom bar ends with the name of a
file that lists them, in your Downloads folder. Click the name to open the folder.

## Look at it

| To | Do this in the 3D view |
|---|---|
| Turn it | Drag with the left mouse button. It turns around the middle of the view, in any direction |
| Turn it around one point | Put the cursor on that point of the surface and press P. Every turn then goes around it until you press P again or Esc |
| Turn it one way only | Hold Ctrl (up and down), Alt (left and right) or Shift (roll) while you drag |
| Move the picture sideways | Drag with the middle or right mouse button |
| Select a slice | Click it with the left mouse button |
| Zoom in on a point | Put the cursor on it and turn the mouse wheel forward |
| Fly with the keyboard | Click the view, then use W A S D, E and C; the arrow keys turn; Shift is faster |
| Fill the view with the cell again | Press **Reset Camera** in the panel |
| Turn the view upside down | Tick **Invert Z axis** in the panel (changes the view only, not the saved file) |

To change how fast the mouse and keys move the camera, choose **File → Settings...**.

The **Legend** in the panel names the colour of each structure type. **Details** shows the camera, the slice you
clicked and any problems; select its text to copy it. The **View → Problem highlighting** menu colours slices by what
is wrong with them.

The status bar shows the location IDs and sections under the cursor. Right-click the surface to copy one:
**Copy Location ID:** *number*, or **Open in Viking: Location** *number*.

**Help → Hotkeys** (F1) lists the mouse and keyboard controls. **Help → Change Log** lists what each version changed; it
also opens once when a new version first starts.

## Save it

1. Wait for **Meshed** *M* **structures**. If some structures are not finished, because the run is still going or you
   stopped it, Hamr says how many are finished and asks whether to save those.
2. Choose **File → Save Mesh...** (Ctrl+S).
3. Keep the first file type, **glTF, enlarged so it is easy to see: 1 m = 1 µm**, and the suggested name, such as
   `RC1_4568.glb`. The dialog opens in your Downloads folder.
4. Choose **Save**. Hamr then offers to open the folder.

The other types in the list:

| File type | Use it for |
|---|---|
| **glTF, true size** | Programs that need real units. A cell is a few hundredths of a millimetre across, too small for Blender's normal view to show. |
| **COLLADA, enlarged** and **COLLADA, true size** | Programs that do not open glTF. Blender 5 cannot open COLLADA. |

To get one file for each structure instead, choose **File → Save Each Structure...** (or press Print Screen) and
answer **Yes**. Hamr writes one COLLADA (`.dae`) file for each finished structure and replaces files with the same
names.

## Open it in Blender

1. In Blender, delete the starting cube.
2. Choose **File → Import → glTF 2.0 (.glb/.gltf)** and select your file.
3. If you see nothing, choose **View → Frame All**. The cell keeps its position in the volume, so it can be far from the
   middle of the scene.

What is in the file:

- One object above the cell that states the scale in its name, for example `RC1 4568 (enlarged: 1 m = 1 um)`. In the
  true-size file it reads `true size: 1 um = 0.000001 m`. Changing that object's scale switches the file between the two sizes.
- One object for each structure, named with its number and type. Child structures sit under their cell.
- One material for each structure type.
- Z is depth through the sections.

In the enlarged file, a length of 1 m in Blender is 1 µm of tissue. Check it: cell 4568 of RC1 is about 21 µm wide, so it
should measure about 21 m.

## If something goes wrong

| What you see | What to do |
|---|---|
| **Enter at least one structure ID or label.** | Type a number or a label in **Structure IDs or labels**. |
| **No label in** *volume* **fits** *text* | The text is read as a label and no cell has it. Check the spelling, or type the structure number. The message lists the forms the box takes. |
| **Structure** *N* **was not found in** *volume***, or has no annotations. Check the number and the volume.** | Check the number and the volume in the panel. When other structures were found, Hamr leaves this one out and meshes the rest. |
| **'***text***' is too large to be a structure ID. Enter whole numbers such as 180, or a range such as 180-185.** | Correct the number. |
| *name* **is not a volume in the list or an OData URL.** | Choose the volume from the list. If it is missing, press **Sign in...** and use an account that has access to it. |
| **Hamr could not reach the server of** *volume* | Check your internet connection, and your VPN if the volume needs one, then press **Mesh** again. |
| **The server of** *volume* **does not let Hamr read its annotations** | Ask the people who run the volume for access. |
| **The server has no annotations at the address of** *volume*, or **The address of** *volume* **answered with something other than annotations** | Choose the volume from the list. |
| **The server of** *volume* **reported an error** | Try again in a few minutes. If it goes on, tell the people who run the volume. |
| **Meshing failed:** followed by another message | Check the volume name, then press **Mesh** again. |
| **Hamr could not start its 3D view** | Windows reports no suitable display or graphics adapter. Over Remote Desktop, start Hamr again while you are connected. Otherwise update the graphics driver. |
| **Meshing is still running.** | Press **Stop** first, then mesh something else. |
| **Contour vertex spacing** or **Contour tolerance** ... **is not a number** | Under **Advanced**, write decimals with a point: `12.5`, not `12,5`. |
| **The list could not be saved**, **Windows may be protecting** a folder, or a save into Documents fails | Windows **Controlled folder access** can block Hamr. Save to a folder outside Documents, Pictures and Desktop, or allow Hamr in **Windows Security** under **Ransomware protection**. |
| **There is no mesh to save yet. Enter structure IDs and press Mesh.** | Press **Mesh** and wait before you save. |

## Next

- To check a seam or a jump that you see in the mesh, use
  [Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md).
- For a skeleton instead of a surface, see [Get a cell's skeleton](get-a-cell-skeleton.md).

Example data: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
