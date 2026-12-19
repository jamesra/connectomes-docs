---
page-kind: how-to
sources:
  - "Viking:Clients/VikingAU/MosaicRemap.cs (remap-to-tiles, remap-from-tiles, report)"
  - "Viking:Clients/VikingAU/Program.cs (sign-in with review rights, update-positions)"
  - "Viking:Clients/VikingAU/TileClip.cs"
  - "Viking:Clients/VikingAU/PasswordSource.cs (-p, else VIKING_PASSWORD, else a hidden prompt; commit df8513153)"
  - "Viking:Geometry/Transforms/TileRemap.cs"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md"
  - "nornir:.cursor/skills/rescue-damaged-section/SKILL.md (Annotations first, Install in production, After install)"
  - "nornir:.cursor/skills/rescue-damaged-section/scripts/install_rescue.py"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetMosaicLock)"
  - "Viking-Net4.8:Documentation/source/Client/useage.rst (Update Volume Positions)"
---

# Replace a section's mosaic on an annotated volume

Install a rebuilt or repaired {term}`mosaic` for one {term}`section` and move the section's annotations with it, so
that every outline stays on the cell it was drawn on.

Annotations are stored in {term}`mosaic space` ([Annotation data model](../explanation/annotation-data-model.md)).
A new mosaic moves the {term}`tile`s, but not the annotations on top of them: installed alone, it leaves every
outline, synapse and link on that section sitting on the wrong tissue. The tile images themselves do not change, so
each annotation can be moved exactly with the tile it was drawn on: through the old mosaic to a position in that
tile, then through the new mosaic back to the section.

```{mermaid}
flowchart TB
  accTitle: Steps to replace a section's mosaic
  accDescr: Seven steps in order. Annotators stop editing the section. Export annotations as tile positions through the old mosaic. Do a dry run through the new mosaic and read the report. Back up and install the new mosaic. Move the annotations in the real run. Rebuild images, re-register and rebuild the volume. Update Volume Positions.
  A["1. Annotators stop editing the section"] --> B["2. Export annotations as tile positions (old mosaic)"]
  B --> C["3. Dry run through the new mosaic; read the report"]
  C --> D["4. Back up, install the new mosaic"]
  D --> E["5. Move the annotations (real run)"]
  E --> F["6. Rebuild images, re-register, rebuild the volume"]
  F --> G["7. Update Volume Positions"]
```

## Before you start

- **The two mosaic files**, named exactly:
  - *old*: the `.mosaic` the annotations were drawn on, the file the volume serves now (normally `Grid`);
  - *new*: the file as it will be installed.

  Both must number their tiles the same way (tile numbers come from the tile file names). A rebuild that renumbered
  the tiles cannot be moved this way.
- **The annotations have not been moved already.** Moving them twice moves them twice. If a section's locations all
  changed at once after an earlier mosaic change, find out what that was before you start.
- **VikingAU** (Viking's command-line tool), built from the Viking repository's `dev` branch (the Net4.8 VikingAU has
  no remap commands):
  `dotnet build Clients/VikingAU -f net9.0 -c Release`.
- **An account with Review rights** on the volume, and the volume's VikingXML URL. VikingAU talks only to a gRPC
  annotation server; a volume served only by the older annotation service needs a gRPC server on its database
  first ([Add a volume to the services](add-a-volume-to-the-services.md)).
- **Your password in `VIKING_PASSWORD`**, set in the shell you run VikingAU from, so it never appears on a command
  line (where it would land in the shell history). The commands below take it from there:

  ```bash
  read -rs -p 'Password: ' VIKING_PASSWORD; echo; export VIKING_PASSWORD
  ```

  Remove it when you are done (`unset VIKING_PASSWORD`). Without it, VikingAU asks for the password (hidden) when it
  runs in a console, and stops with `No password for <user>: set VIKING_PASSWORD, or run VikingAU in a console to be
  asked for it.` when it doesn't ({ref}`details <vikingau-password>`).
- A dated folder that keeps both mosaics and every file below together, for the record and for undo.

## 1. Stop edits on the section

[Tell the annotators](tell-users-about-a-change.md) to stop editing the section until step 5 is done. A location edited between steps 2 and 5 is
left where it is (safe, but it then needs a person); a location created then is not moved, and the report lists it under
`Locations added since export`.

Make sure nobody has the volume open in Viking, or take it offline, until step 7 is done. Viking can't tell a
window left open across the move from one opened after it: edits from a window opened before the move can land at the old
positions.

## 2. Export the annotations as tile positions

Reads the server; changes nothing.

```bash
VikingAU remap-to-tiles -v <VikingXML URL> -u <user> -s 512 --mosaic old/Grid.mosaic -o tiles.json
```

The console says how many locations were expressed in tiles and lists each one skipped with its reason
(`NoMosaicShape`, `UnsupportedShape`, `NoTile`). Many `NoTile` lines mean the wrong old mosaic.

Check the export: run step 3 with the **old** mosaic. Every shift in its report must be 0.

## 3. Dry run through the new mosaic

```bash
VikingAU remap-from-tiles -v <VikingXML URL> -u <user> -s 512 --mosaic new/Grid.mosaic -i tiles.json --dry-run
```

Read the whole report (`tiles.json.report.txt`; it starts `VikingAU remap-from-tiles (DRY RUN: nothing saved)`):

| Line | What to look for |
|---|---|
| `Vertex shift px (locations moved whole): median ..., p95 ..., max ...` | Matches how the repair moved the tiles. A section torn in two gives one cluster of shifts per piece. A location far outside every cluster: look at it. |
| `Vertices in a tile overlap: ...; overlapping tiles disagree by > 5 px at ...` | Annotations drawn where the old mosaic was misjoined. The move follows the tile the annotator saw; list them for the annotators to check. |
| `New overlaps between different cells: ...` | Cells that now overlap. Fix them by hand after step 5. |
| `of which clipped to the kept tiles ...` | Shapes partly on tiles the new mosaic dropped: the part on kept tiles is moved, the rest removed. |
| `Skipped locations (look at these by hand):` | Each needs a person: redraw or move it. |
| `Locations added since export (not in the tile coordinates, NOT moved): N` | Locations created after step 2. Each needs a person: move or redraw it onto the new mosaic. |
| Dropped locations (listed in `<report>.dropped.json`) | Locations wholly on dropped tiles. The real run deletes them and links their neighbours to each other in their place; the file has everything needed to recreate them. |

Show the report to whoever approves the change. Go on only with their yes for this section.

## 4. Back up and install the new mosaic

1. Back up the section's channel folder: its `VolumeData.xml`, the mosaics, and the `Leveled`, `Mask` and
   assembled images.
2. Install with `install_rescue.py` from the Nornir repository (`.cursor/skills/rescue-damaged-section/scripts`).
   It replaces the `Translated` and `Grid` mosaics, fixes the checksums and locks both. Dry run first:

   ```bash
   python install_rescue.py "$VOL" 512 new/Translated.mosaic new/Grid.mosaic --no-anchor --annotation-rescue-report tiles.json.report.txt --dry-run
   ```

   Then the same without `--dry-run`. `--no-anchor` installs the mosaic at its own coordinates, which is right
   because step 5 moves the annotations. A real install refuses to run without `--annotation-rescue-report` (or
   `--no-annotations` for a section with none).
3. Check that the installed `Grid` file is the one you dry-ran in step 3 (compare its sha256 with the report's
   `New mosaic:` line).

## 5. Move the annotations

Run step 3 again without `--dry-run`, soon after the install. The report now says `(saved)`.

On `(SAVE FAILED)`, some locations may already be saved. Fix the cause in the console error and run this step again
**with the same `tiles.json`**: saved locations are skipped, the rest are moved. Never export again (step 2) after a
partial save; the moved locations would move twice.

Check a few locations from each shift cluster in Viking, then give the skipped, overlap and dropped lists to the
annotators.

The save makes the user you ran it as the **Last Editor** of every moved location, so annotators will see your name
on their work ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).

## 6. Rebuild the images and the registration

1. Rebuild the section's images from the new mosaic (the locked mosaic is kept):

   ```bash
   TEMBuild "$VOL"
   ```

2. The section's registrations to its neighbours were made on the old images: re-register them and rebuild the
   volume, as in {ref}`re-register-after-mosaic`.

## 7. Update the volume positions

Step 5 saved the new mosaic positions and their volume positions under the registration of that moment. Once the
registration is final (step 6), a reviewer runs **Annotation → Update Volume Positions…** in Viking
([Viking usage](../reference/viking/client/useage.rst)), or:

```bash
VikingAU update-positions -v <VikingXML URL> -u <user>
```

Run it for the whole volume, not only this section: rebuilding the volume moves every section placed through this
one. Do it once, after the last registration fix.

## Undo

The old tile file cannot be replayed (every moved location changed). Export again through the **new** mosaic
(`remap-to-tiles --mosaic new/Grid.mosaic`), then `remap-from-tiles --mosaic old/Grid.mosaic`. Locations people
edited since are skipped and keep their edits. Deleted locations come back only from `<report>.dropped.json`, by
hand.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Authentication failed: ...` | Wrong user or password, or no Review rights on the volume. | Ask the volume's administrator for Review rights. |
| `No password for <user>: set VIKING_PASSWORD, or run VikingAU in a console to be asked for it.` and exit code 1 | `VIKING_PASSWORD` is not set in this shell (a new shell for step 5 or 7?) and VikingAU cannot prompt. | Set it again ("Before you start"). |
| `tiles.json is for section 511, not 512` | `-s` differs from the export. | Use the section the file was exported for. |
| `... holds no tile coordinates` | The export found no location it could express in tiles. | Check the old mosaic is the one the annotations were drawn on. |
| Skipped: `... not repaired: old mosaic <path> not found` or `... changed since step 1` | The old mosaic named in `tiles.json` was moved or edited. | Put the unchanged old file back at that path. |
| `Annotation rescue report not found: <path>` (install) | The path to the report is wrong. | Give the report from step 3. |
| Annotations sit beside the tissue after the install | The install ran without step 5, or step 5 used the wrong old mosaic. | Run step 5 with the right files; if annotations were already moved, undo first. |
