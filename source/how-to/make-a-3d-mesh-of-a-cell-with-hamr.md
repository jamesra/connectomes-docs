---
page-kind: how-to
sources:
  - "Viking@93ba926e5:Clients/Hamr/Hamr/MainWindow.cs (panel labels, menus, messages, status bar, hotkeys window)"
  - "Viking@93ba926e5:Clients/Hamr/Hamr/BajajMultiTest.cs (loading, right-click menu)"
  - "Viking@93ba926e5:Clients/Hamr/Hamr/MeshCameraControls.cs, CameraPageView.cs, HamrLoginWindow.cs, MeshVolume.cs (camera, settings, sign-in, volume list)"
  - "Viking@59e71b237:Clients/Hamr/Hamr/HamrUpdates.cs"
  - "Viking@59e71b237:Clients/Hamr/Hamr/PublishVelopack.ps1 (Hamr Test: unsigned, self-contained win-x64)"
  - "Viking@59e71b237:Clients/Hamr/Hamr.Core/MeshExporter.cs (file name, folder, object names, materials)"
  - "Viking:ColladaIO/MeshSerializer.cs (vertex positions in micrometres, Z up)"
  - "https://websvc.codepharm.net/Software/HamrTest/releases.win.json (Test build on the feed, checked 2026-12-23)"
---

# Make a 3D mesh of a cell with Hamr

Install Hamr, turn one traced cell into a 3D surface, save it, and open it in Blender.

Hamr (its window says **Hamr — Viking Mesh**) builds a mesh from the outlines and circles annotators drew for a
cell, including its child structures such as synapses. The example is cell 180 of RC1, a public volume. You need no
account: choose **Anonymous** when Hamr asks you to sign in.

```{raw} html
<p><a class="download-button" href="https://websvc.codepharm.net/Software/HamrTest/Hamr-win-Setup.exe">Download Hamr (Test build)</a></p>
```

## What you need

- A 64-bit Windows PC with a DirectX 11 graphics card.
- An internet connection. Hamr reads the annotations from the volume's server.
- The {term}`structure` number of your cell. Viking shows it on the cell's labels
  ([Find a cell](find-a-cell.md)). Hamr has no search by name or class.
- To open the result: a program that reads COLLADA (`.dae`) files. The steps below use Blender 4.5; Blender 5 cannot.

## Install and start

1. Download [Hamr-win-Setup.exe](https://websvc.codepharm.net/Software/HamrTest/Hamr-win-Setup.exe) (about 185 MB).
2. Run it. This is a Test build and its installer is not signed, so Windows may show **Windows protected your PC**.
   Click **More info**, then **Run anyway**.
3. Start **Hamr Test** from the Start menu, if it has not started by itself.

Hamr opens with a sign-in window. Choose **Anonymous** for public volumes, or enter your Viking user name and password
and choose **Login** to see every volume you have access to. **Sign in...** in the panel opens it again.

When a newer version exists, Hamr asks **Hamr *version* is available. Download it and restart now?** Choose **Yes**.

## Make the mesh

The settings are in the panel on the left.

1. In **Volume or OData endpoint**, leave `RC1`. The arrow lists the volumes your account can see.
2. In **Structure IDs**, type `180`. For several cells, separate the numbers with spaces. A range such as `10-12` also
   works.
3. Leave the other boxes as they are. To mesh the cell without its synapses and other child structures, tick **Exclude
   child structures**.
4. Press **Mesh**.

If you change one of these settings later, the panel says **Press Mesh to apply the changed settings.**

The bar at the bottom shows what is happening:

| Bottom bar | Meaning |
|---|---|
| **Loading structures:** *N* % | Hamr is downloading the annotations. The 3D view shows the same text. Wait. |
| **Correcting registration...** | Hamr is lining up the sections. |
| **Meshing:** *N* **of** *M* **structures** | The surface appears piece by piece. The count includes child structures. |
| **Meshed** *M* **structures** | Done. |
| **No failed slices** | Every part of the surface was built. |
| *N* **failed slice(s)** | *N* places between sections could not be built, so the surface can have gaps there. Check the cell by eye before you measure it. |

There is no stop button. To stop a run, close Hamr.

## Look at it

| To | Do this in the 3D view |
|---|---|
| Move the picture sideways | Drag with the left mouse button |
| Turn it around a point | Drag with the right mouse button, starting on that point |
| Zoom in on a point | Put the cursor on it and turn the mouse wheel forward |
| Fly with the keyboard | Click the view, then use W A S D, E and C; the arrow keys turn; Shift is faster |
| Get the whole cell back in view | Press **Reset Camera** in the panel |
| Turn the view upside down | Tick **Invert Z** in the panel (changes the view only, not the saved file) |

To change how fast the mouse and keys move the camera, choose **File → Settings...**.

The **Legend** in the panel names the colour of each structure type.

Right-click the surface to find where a piece came from. The menu offers **Copy Location ID:** *number* and **Open in
Viking: Location** *number*.

**Help → Hotkeys** (F1) lists the keyboard shortcuts.

## Save it

1. Wait for **Meshed** *M* **structures**. Saving earlier writes only the structures that are finished.
2. Choose **File → Save Mesh (COLLADA)**.
3. A box shows **Saved to** and the folder: `Morphology` in your Documents folder.

The file is `BajajMultitest.dae`. It has this name for every cell, and each save replaces it. Rename it now, for example
to `RC1_cell180.dae`, before you save another cell.

## Open it in Blender

Blender 5 cannot open the `.dae` file. Use an older version, such as Blender 4.5.

1. In Blender, delete the starting cube.
2. Choose **File → Import → Collada** and select your file.
3. If you see nothing, choose **View → Frame All**. The cell keeps its position in the volume, so it can be far from the
   middle of the scene.

What is in the file:

- One object for each structure, named with its number and type. Child structures sit under their cell.
- One material for each structure type.
- Z is depth through the sections.
- The coordinates are micrometres. Ignore the unit the file declares (it says `nm`), and check the scale in Blender
  before you measure or set a scale bar.

## If something goes wrong

| What you see | What to do |
|---|---|
| **Enter at least one structure ID.** | Type a number in **Structure IDs**. |
| **File argument** *text* **was not found, is it in the path?** | **Structure IDs** has something that is not a number or a range. Remove it. |
| *name* **is not a volume in the list or an OData URL.** | Choose the volume from the list. If it is missing, press **Sign in...** and use an account that has access to it. |
| **Meshing failed:** followed by another message | Check your internet connection and the volume name, then press **Mesh** again. |
| **Meshing is still running.** | Wait for the run to finish, or close Hamr. |
| **Nothing has been meshed yet.** | Press **Mesh** and wait before you save. |

## Next

- To check a seam or a jump that you see in the mesh, use
  [Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md).
- For a skeleton instead of a surface, see [Get a cell's skeleton](get-a-cell-skeleton.md).

Example data: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
