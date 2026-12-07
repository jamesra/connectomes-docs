---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (ChooseDefaultVolumeTransform, 3a721888: DefaultStosGroup if it loads, else the first StosGroup in file order; before it, the group whose first .stos loaded first)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.157 not yet released on 2026-12-06)"
  - "Viking:Clients/VolumeModel/Volume.cs (same rule on dev from 73fe4a7d6, 2026-12-06; used by VikingAU and the correction builder)"
  - "Viking-Net4.8:Clients/WCFTokenInjector/BearerTokenUtils.cs (FindMatch: context Name first, Registration only when no Name matches)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/VolumePositionUpdateLauncher.cs (refresh through DefaultVolumeTransform)"
  - "Viking:Servers/Identity.Models/AnnotationContext.cs (RegistrationName, shown as Registration)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/AnnotationContexts/Details.cshtml (Registration: 'VikingXML default' when empty; Edit only for administrators of the parent organizational unit)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/AnnotationContexts/Edit.cshtml (Registration field, Save Changes)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AnnotationContextsController.cs (Edit: blank Registration stored as null, else trimmed)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs (GroupByCorrectionKey: one set per database and Registration; blank falls back to Rebuild:StosGroups)"
  - "Viking:Servers/GrpcSectionCorrectionService/GrpcSectionCorrectionService.csproj (Version 1.8.0, built before 73fe4a7d6)"
  - "Viking:Servers/SectionCorrectionBuilder/CorrectionPublisher.cs (ParseGroups: blank uses the volume's DefaultVolumeTransform; PublishGroupAsync: 'nothing published yet' builds a new group; old sets are not deleted)"
  - "Viking:Servers/SectionCorrectionBuilder/SqlMorphologyLoader.cs (maps mosaic X, Y through the group; stored VolumeX, VolumeY not read)"
  - "Viking:Servers/DataExport/Controllers/MorphologyController.cs (LoadResidualFieldAsync: blank Corrections:StosGroup means no correction and a warning, from 5d493dad; log messages) and Utils/MorphologyExportCache.cs (correction field kept for the life of the process)"
  - "Viking:Servers/DataExport/appsettings.json and web.config (Corrections block, StosGroup empty; stdout log in logs)"
  - "Viking:Scripts/Deploy-ExportApplication.ps1 (keeps the previous Corrections section on a redeploy and warns when there is none, from 5d493dad)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (CreateVikingXML writes StosGroups in -StosGroup order; KeepExistingDefaultStosGroup: keeps a hand-added DefaultStosGroup, 9ea9384, and lists it first, 160ff83; both in release 1.7.35)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (CreateVikingXML -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: TEMAlign's CreateVikingXML command kept a hand-added DefaultStosGroup and listed that group first"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (two StosGroups of 344 .stos each, no DefaultStosGroup; 2026-12-06)"
---

# Switch a published volume's default transform safely

Make another {term}`StosGroup` (for example `SliceToVolumeLinear1`) the default for an annotated volume, so that
Viking, the stored volume positions, the {term}`correction set` and the Morphology export all use the same one.

Annotations themselves are stored in each section's {term}`mosaic space` and never move. What moves is everything
derived through the default transform: the picture Viking opens with, the volume positions (`VolumeX`, `VolumeY`)
written at every save, the correction set Viking and the exports apply. If these disagree, OData mixes two frames,
and a cell's corrected skeleton is shifted by the wrong map: lengths, angles and synapse depths measured across
sections come out wrong. Which program reads which transform:
[Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md). Why you might switch:
[SliceToVolume1 and SliceToVolumeLinear1](../explanation/slicetovolume1-and-slicetovolumelinear1.md).

Steps marked **(changes servers; untested)** follow the code (Viking `dev`, Viking-Net4.8, Nornir `dev`) but have
not been run end to end as written here.

## Before you start

- The new group is in the volume's VikingXML and has a `.stos` for every section the current default has. Check in
  the build appliance, with `VOL` set to the volume folder ([Build a volume](build-a-volume.md)):

  ```bash
  python3 -I -c "import sys,xml.etree.ElementTree as E; r=E.parse(sys.argv[1]).getroot(); print('DefaultStosGroup:', r.get('DefaultStosGroup')); [print(g.get('Name'), len(g.findall('stos'))) for g in r.iter('StosGroup')]" "$VOL/SliceToVolume.VikingXML"
  ```

  On RC1 it prints `DefaultStosGroup: None`, then `SliceToVolume1 344` and `SliceToVolumeLinear1 344`. The first
  group listed is the current default.
- You can edit the published VikingXML (the file the context's VikingXML URL serves), you administer the
  organizational unit that owns the volume's annotation contexts in Identity, you can run the correction menu on the
  web host, you have Review rights on the volume, and you can edit files and recycle pools on the IIS host.
- Pick a time when nobody is tracing, and [tell the annotators](tell-users-about-a-change.md): every location saved between steps 3 and 6 is written
  in the new frame while older ones stay in the old one.
- No VikingAU remap ([Replace a section's mosaic](replace-a-section-mosaic.md)) and no **Update Volume Positions**
  runs on the volume until you are done; both write through the default transform.
- Note one location's position now, to compare in step 8: open
  `https://websvc.<domain>/<volume>/OData/Locations(<id>)` for a location on a section far from the
  {term}`center section` and copy `VolumeX` and `VolumeY`.

Below, `NEW` is the group you switch to and `OLD` the current default.

## 1. Read the Registration of each annotation context

The **Registration** of an {term}`annotation context` names the StosGroup the section-correction service builds a
set for. It does not choose Viking's transform.

1. In the Identity management site, open **Resources > Annotation Servers >** the volume's annotation database. It
   lists every annotation context that stores its annotations there. Every one of them needs the same Registration.
2. Open each context (**Resources > Annotation Contexts >** the context). Its details show **Registration**:
   - a group name: the service builds that group's set;
   - `VikingXML default`: the field is empty. The service then uses its `Rebuild__StosGroups` setting, and if that is
     empty too, the volume's default as the service's own build of Viking reads it. The running service (1.8.0) was
     built before Viking `dev` honoured `DefaultStosGroup`, so it takes whichever group's first `.stos` loads first,
     almost always the first listed. Pin it (step 4).
   - `None`: no slice-to-slice warp; one set named `None`. Leave such a context alone unless its images are meant to be
     registered.

## 2. Check the context names match the volume

Viking finds the context for a volume by its **Name** first, and uses **Registration** only when no name matches.
Check that each context's **Name** equals the `Name` on `<Volume>` in the VikingXML. Then putting a group name in
**Registration** cannot make Viking open the wrong context.

## 3. Make NEW the default in the VikingXML (changes servers; untested)

Viking 1.2.157 ([not yet released](install-viking.md#viking-versions)) opens the group named by `DefaultStosGroup`;
earlier versions open the first group listed ([Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md#which-transform-viewing)).
Do both 2 and 3 below, so that every annotator's Viking, and every save, uses the same group.

1. Back up the file outside the volume folder:

   ```bash
   cp -p "$VOL/SliceToVolume.VikingXML" "$VOL/../SliceToVolume.VikingXML.before-default-switch"
   ```

2. Write it again with NEW first. `CreateVikingXML` keeps the volume and section names already in the file
   ([Rename sections and volumes in the VikingXML](rename-sections-and-volumes-in-the-vikingxml.md)):

   ```bash
   nornir-build CreateVikingXML "$VOL" -OutputFile SliceToVolume -StosGroup SliceToVolumeLinear1 -StosGroup SliceToVolume1 -StosMap SliceToVolume
   ```

3. Name NEW as the default too, if the file has no `DefaultStosGroup` yet (the check in "Before you start" printed
   `None`):

   ```bash
   sed -i '0,/<Volume /s//<Volume DefaultStosGroup="SliceToVolumeLinear1" /' "$VOL/SliceToVolume.VikingXML"
   ```

4. Run the check from "Before you start" again. It must print `DefaultStosGroup: SliceToVolumeLinear1` and list
   `SliceToVolumeLinear1` first, with the same `.stos` counts as before.

From Nornir 1.7.35 this lasts: when `TEMAlign` (or `CreateVikingXML`) rewrites the file, it keeps `DefaultStosGroup`
and lists that group first. After such a run, repeat item 4 to check. With Nornir 1.7.34 and earlier, a rewrite
lists `SliceToVolume1` first again and drops `DefaultStosGroup`: repeat this step after every run that rewrites
`SliceToVolume.VikingXML`, before anyone traces.

## 4. Pin the Registration in Identity (changes servers; untested)

For each context found in step 1:

1. On the context's page, click **Edit** (shown only to administrators of its parent organizational unit).
2. In **Registration**, enter the new group exactly as in the VikingXML, for example `SliceToVolumeLinear1`.
3. Click **Save Changes**. The details page now shows that name under **Registration**.

From now on the correction service builds the set for NEW. The set for OLD stays where it is and is no longer
rebuilt.

## 5. Build the correction set for NEW (changes servers; untested)

The service builds a group that has no set at its next check (within `Rebuild__CheckInterval`, default 24 h). To build
it now, follow [Operate the section-correction service](operate-the-section-correction-service.md), step 3:

```powershell
stack.ps1 viking-corrections exec -Service section-correction-service -Target web -- correction-menu
```

Choose `2`, the volume, and `N`: a group with nothing published is built anyway. The log shows
`Rebuilding corrections for <database> / SliceToVolumeLinear1` and `SliceToVolumeLinear1: rebuilding (nothing
published yet)`. Then choose `1`: the status lists a row for the volume and `SliceToVolumeLinear1`.

The set is built from each annotation's mosaic position mapped through NEW, not from the stored volume positions, so
it does not wait for step 6.

## 6. Refresh the stored volume positions (changes servers; untested)

1. Open the volume in Viking (any version, now that NEW is listed first) and wait until it has loaded.
2. Check that **Volume → Transform** ticks `SliceToVolumeLinear1`. If it ticks another group, stop: step 3 did not
   take, or that group failed to load.
3. Run [Update volume positions](update-volume-positions.md) with **Sections** left blank (all sections). Keep
   Viking open until the summary appears.

## 7. Point the Morphology export at NEW (changes servers; untested)

The export applies only the set named in `Corrections:StosGroup`. From Viking `5d493dad` (after the next Export
redeploy), an empty setting means no correction: positions are exported uncorrected and the log warns once per volume
that the setting is missing. Earlier builds took the volume's first set by name, which could be another group's
(on RC1 `grid16` comes before `SliceToVolume1`). Name NEW. On the IIS host:

1. Open `<site root>\<volume>\Export\appsettings.json` and set the group in the `Corrections` block:

   ```json
   {
     "Corrections": {
       "ServiceUrl": "https://corrections.<domain>/",
       "VolumeName": "",
       "RootDirectory": "",
       "StosGroup": "SliceToVolumeLinear1"
     }
   }
   ```

   Only `StosGroup` changes; keep the file's other settings.

2. Recycle the volume's pool; the export keeps the correction map it loaded until the process restarts:

   % check: skip runs on the IIS host
   ```powershell
   Import-Module WebAdministration; Restart-WebAppPool -Name "net9-<volume>"
   ```

3. Export one cell's morphology, then read the newest `<site root>\<volume>\Export\logs\stdout_*.log`. It must show
   `Loaded service residual field <volume>/SliceToVolumeLinear1`.

The deployed export applies no correction yet, whatever this setting says, until the build that adds it is
deployed ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)). Set it anyway.
`Deploy-VikingIis.ps1 -Action Export` rewrites `appsettings.json`. Run from a Viking checkout at `5d493dad` or later
it keeps the `Corrections` section and prints `Corrections kept from the previous deployment (StosGroup '...')`;
older checkouts drop it, so set it again after such a run
([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), "What `-Action Export` deletes").

## 8. Check the result

- **OData:** open the same `Locations(<id>)` URL as before. `VolumeX` and `VolumeY` have changed (between
  `SliceToVolume1` and `SliceToVolumeLinear1` by tens of pixels, more far from the center section). Unchanged means
  step 6 did not cover that section, or the default is still OLD.
- **Viking:** on a traced section, **Corrections: On** shows a non-zero offset in the status bar under
  `SliceToVolumeLinear1` ([Section corrections for annotators](../explanation/section-corrections-for-annotators.md)).
- **Annotators:** tell them the switch is done, and that **Volume → Transform** still offers OLD for viewing.

## What does not change

- The registered images (`Registered_*` channels) and the volume report stay on `SliceToVolume1`: `MosaicToVolume`
  reads its own `-InputGroup`, not the VikingXML. Figures made from them are in the old frame.
- Sam2Trainer's neighbour outlines use a volume's correction set only when it has exactly one set or a group is
  configured; with sets for OLD and NEW, configure the group.

To switch back, run the same steps with the groups swapped.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| Viking opens with OLD after step 3 | The file served is not the one you edited, or a pipeline run rewrote it | Check the file at the context's VikingXML URL; repeat step 3 |
| Some annotators open NEW and others OLD | `DefaultStosGroup` names NEW but OLD is listed first; Viking before 1.2.157 opens the first | Repeat step 3.2 so NEW is listed first |
| `The volume's default transform (...) is not loaded, so volume positions cannot be updated. Reopen the volume once it loads.` | NEW had not finished loading | Reopen the volume and wait; if it recurs, a `.stos` of NEW is missing on the server |
| The status in step 5 has no row for NEW | The rebuild has not run, or failed | Read the log ([Operate the section-correction service](operate-the-section-correction-service.md), step 4) |
| **Corrections: On** but the offset stays `0.0x, 0.0y nm` under NEW | No set for NEW yet, or the context's Registration still names OLD | Steps 4 and 5 |
| `Correction service cannot be used (<url>). Falling back to Corrections:RootDirectory.` in the export log, with `No published correction set for volume '<volume>' StosGroup 'SliceToVolumeLinear1' on the correction service.` | The set for NEW is not built yet, or `VolumeName` does not match | Step 5, then recycle the pool again |
| `Morphology positions are exported uncorrected: Corrections:StosGroup is not set.` in the export log | The setting is empty (Viking `5d493dad` and later), for example after an `-Action Export` run from an older checkout | Step 7 |
| OData positions jump between nearby sections | Some sections were refreshed and others not, or someone saved before step 3 took | Run step 6 again over all sections |
