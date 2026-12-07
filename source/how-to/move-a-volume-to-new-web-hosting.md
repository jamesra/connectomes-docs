---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (CreateVikingXML -Host -OutputFile -StosGroup -StosMap)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (CreateVikingXML: -Host sets path; RecursiveMergeAboutXML, MergeAboutXML, UpdateVolumePath, CopyNewAttributes; previous path kept from 1.7.34)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh, TEMBuild.sh (CreateVikingXML without -Host)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AnnotationContextsController.cs (Mirrors, AddMirror, UpdateMirror, RemoveMirror, Resync)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/AnnotationContexts/Mirrors.cshtml, Details.cshtml"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/AnnotationServerCatalogSync.cs (CheckMirrorsAsync, ApplyPrimaryMirrorAsync, PrimaryMirror)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/VikingXmlCatalog.cs (ComputeContentHash ignores path)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (images load from the Volume path attribute)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/viking_volume.py, identity_client.py, tile_source.py (tile host from path; context list refreshed every 600 s)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionServiceCore.cs (VikingXML endpoint from Identity)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.32 (sha256:244b2f01060e), run on a copy of the Nornir tutorial volume"
---

# Move a volume to new web hosting

Serve a built volume's images from a new web address, and switch Viking and the services to it without breaking
anyone's tracing.

Viking and the services find a volume's images through two addresses: the URL of its {term}`VikingXML` file, which
Identity keeps for each annotation context, and the `path` attribute inside that file, which every tile address is
built from. A move changes both. The annotations do not move: they are stored in each section's {term}`mosaic`
pixels, so a byte-for-byte copy of the images keeps every outline on its tissue. A rebuilt volume is a different
image set and belongs in a new annotation context ([Add a volume to the services](add-a-volume-to-the-services.md)).

## Before you start

- The new web server serves static files over `https`. Any server that returns files by path will do.
- You are administrator of the organizational unit that owns the volume's annotation context, in the Identity
  management site.
- The old address keeps serving until the last step: Viking's **Recent Volumes** list keeps the old VikingXML URL.

## 1. Copy the volume with its file times

Copy the whole volume folder to the new server's disk as in
[Copy or move a volume safely](copy-or-move-a-volume.md), steps 1 and 2. A copy that loses the file times makes the
next build redo mosaics and registrations.

## 2. Write the new address into the VikingXML files

In the build appliance, with `VOL` the volume folder on the new disk, write every `.VikingXML` you publish again
with `-Host` set to the folder's new URL:

```bash
nornir-build CreateVikingXML "$VOL" -OutputFile SliceToVolume -StosGroup SliceToVolume1 \
  -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume -Host https://<new address>/MyVolume
nornir-build CreateVikingXML "$VOL" -OutputFile Grid32 -StosGroup Grid32 -StosMap FinalStosMap \
  -Host https://<new address>/MyVolume
```

Check the result:

```bash
grep -o '<Volume [^>]*>' "$VOL/SliceToVolume.VikingXML" | grep -o ' path="[^"]*"'
```

```text
 path="https://<new address>/MyVolume"
```

**Why this step matters:** a copied VikingXML still names the old address in `path`. Viking and the segmentation
server then load every tile from the old server, which works until that server is turned off.

`-Host` changes only `path`. Identity compares the files of two addresses without `path`, so the old and the new
address count as copies of one image set.

### If the volume has an About.xml

`CreateVikingXML` reads an `About.xml` in the volume folder and in each folder above it. A `host` attribute on its
`Volume` element sets `path` to that host plus the folder below it, on every run that has no `-Host`: `TEMBuild` and
`TEMAlign` runs too. So when an `About.xml` names the old host, change its `host` to the new one before step 2.
That also adds a `host` attribute to the VikingXML, so Identity sees new content; step 4 handles it.

### After a later TEMAlign

`TEMAlign` writes the VikingXML files without `-Host`. Nornir 1.7.34 and later keep the `path` the file had;
earlier versions (1.7.32) drop it. After any later run, repeat the check above and step 2 if the `path` is gone.

## 3. Open the volume from the new address

In Viking, open the new VikingXML URL as your own address ([Connect to a volume](connect-to-a-volume.md)). Step
through a few sections: images load, and annotations sit on their tissue.

## 4. Switch Identity to the new address

1. In the Identity management site, open **Resources > Annotation Contexts**, the volume's context, and click
   **Image Set and Mirrors**.
2. Under **Add a mirror**, paste the new VikingXML URL and click **Add**. The message says `Added mirror. Check: OK`.
3. Make the new mirror the preferred one: give it a lower **Priority** than the old one (lower is preferred) and
   click its save button. The new row gets the **preferred** badge.
4. Click **Re-read VikingXML and check all mirrors**.

Every annotation context that uses this image set now gives the new URL: Viking's **Available Volumes** list, the
segmentation server (within 10 minutes) and the section correction service all take the volume's address from
Identity.

## 5. Retire the old address

1. On **Image Set and Mirrors**, clear **Enabled** on the old mirror and save. Clients stop being sent there.
2. Ask the annotators to open the volume from **Available Volumes** once, not from **Recent Volumes**.
3. After a few weeks with no requests to the old server, remove the old mirror and delete the old copy.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Content differs from the image set` on a mirror | That address serves a different VikingXML: an `About.xml` added or changed `host`, or the volume was rebuilt. | For a host change only, make the new mirror preferred and click **Re-read VikingXML and check all mirrors**; the old mirror keeps the message until it is removed. A rebuilt volume needs its own context. |
| `Mirror URL must be an absolute http or https URL to a VikingXML file.` | The URL is relative or names a folder. | Paste the full URL of the `.VikingXML` file. |
| `That URL is already a mirror of this image set.` | It was added before. | Change its priority instead. |
| `At least one mirror must stay enabled.` or `The last enabled mirror cannot be removed.` | You tried to disable or remove the only enabled mirror. | Add and enable the new one first (step 4). |
| `This context has no image set yet. Run Resync to create it from the VikingXML.` | The context was created before image sets existed. | Click **Re-read VikingXML** on the context page, then step 4. |
| `Could not fetch VikingXML: ...` | Identity cannot reach the new address. | See [Add a volume to the services](add-a-volume-to-the-services.md), troubleshooting. |
| Images load in Viking only while the old server runs | The VikingXML `path` still names the old address. | Step 2. |
| Viking opens the old address | It was opened from **Recent Volumes**. | Open it from **Available Volumes**. |
