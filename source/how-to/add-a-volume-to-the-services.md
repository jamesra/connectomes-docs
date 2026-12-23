---
page-kind: how-to
sources:
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/VikingXmlCatalog.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/AnnotationServerCatalogSync.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/AnnotationServiceUrls.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/CollaboratorOnboardingService.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AnnotationContextsController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/CollaboratorOnboardingController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/Help/Index.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/AnnotationServers/Catalog.cshtml
  - Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Viking-Net4.8:Clients/Viking.UI.WPF/Services/VolumeSignIn.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py
  - Sam2Trainer:SegmentationServer/docker-compose.yml
---

# Add a volume to the services

Make a newly built {term}`volume` open in Viking with annotations, OData, export, section corrections and
segmentation.

A volume reaches annotators through five places: its {term}`VikingXML` file, an annotation database, the IIS
applications that serve that database, an annotated volume in Identity, and the services assigned to that context.
Do them in this order; each step needs the one before.

## Before you start

- The volume is built and its tiles and `.VikingXML` are on the web server that serves volume images
  ([Build a volume](build-a-volume.md); Nornir's `CreateVikingXML` pipeline writes the file).
- You are a site administrator, or administrator of the organization that will own the volume, in the Identity
  management site (`https://<identity host>/manage/`).
- Pick the volume's name now. It is the `Name` of the VikingXML `Volume` element, and the annotated volume in
  Identity must use the same name: Viking signs in to a volume by that name.

## 1. Point the VikingXML at the annotation database

Viking and Identity find the annotation services through one `VolumeToEndpoint` element inside `Volume`:

```xml
<VolumeToEndpoint Name="<database>"
                  Endpoint="https://websvc.<domain>/<volume>/Annotation/Service.svc"
                  Authentication="https://<identity host>/" />
```

| Attribute | Meaning |
|---|---|
| `Name` | The annotation database name. |
| `Endpoint` | The volume's WCF annotation URL. Identity strips `/Annotation/...` to get the base URL and derives OData (`<base>/OData/`) and Export (`<base>/Export/`) from it. Must be an absolute `http` or `https` URL. |
| `ExportURL` | Optional. Only when Export is not at `<base>/Export/`. |
| `Authentication` or `IdentityApi` | The Identity server. |

A VikingXML without `VolumeToEndpoint` is an image-only volume: Viking shows the images and no annotations.

A rebuild drops a hand-added element: put it in the volume folder's `About.xml` ([How About.xml works](../explanation/how-about-xml-works.md)).

## 2. Get the annotation database

Ask the database owner to create the annotation database. It is built from Viking's
`Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql`, which also runs every schema step (`DBVersion`).
Operators do not run that script or its schema steps against production SQL Server; the database owner applies
every schema change.

For a throwaway copy on a test computer, use the `local-sql` profile instead
([SQL](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/sql.rst)).

## 3. Add the IIS applications

On the IIS host, follow **Per volume** in [IIS legacy services](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/iis_legacy_services.rst):
a folder and application pool for the volume, the connection strings, and the **Annotation**, **OData** and
**Export** applications. Every volume shares one copy of the binaries, so nothing is built for a new volume.

The Export application is created by the deploy script. Run it on the IIS host in an elevated PowerShell 7, from the
Viking source folder, dry run first:

% check: skip runs on the IIS host
```powershell
.\deploy\Deploy-VikingIis.ps1 -Action Export -Volume <volume> -DeployRoot <services folder> -UrlBase https://websvc.<domain>/ -WhatIf
```

Then the same line without `-WhatIf`. The script reads no run env file itself: `-DeployRoot`, `-UrlBase` and
`-Volume` are needed unless the `viking-iis` run env (`VIKING_IIS_DEPLOY_ROOT`, `VIKING_IIS_URL_BASE` or
`VIKING_HOSTNAME_WEBSVC`, `VIKING_IIS_VOLUMES`) is exported into the shell, as `stack.ps1` does. Without them it
stops with `DeployRoot is not set. ...`, `UrlBase is not set. ...` or `No volumes. Pass -Volume RC1,RC2 or set
VIKING_IIS_VOLUMES.` Give `-DeployRoot` as a local path on that host: it becomes the `DataExport.dll` path in the
volume's `web.config`. `-Action Export` also deletes files in each volume's Export folder, so ask the person who
runs your server before you run it on a volume that is already published.

Check: `https://websvc.<domain>/<volume>/OData/` answers with the OData service document.

## 4. Create the annotated volume in Identity

The annotated volume is what a user opens in Viking: one volume bound to its annotation server, plus its
registration ({term}`StosGroup`) and services. Use one of these:

- **A new lab or collaborator:** **Administration > Collaborator Volume Wizard**. Paste the VikingXML URL and click
  **Preview** (it fills in the names from the file), set the organization, enter the collaborator's email, and click
  **Create Org, Volume & Invite**. It creates the organization and the context, makes the collaborator
  administrator of the unit, and grants them Access on the context (an existing account at once; a new one by an
  emailed invite, or a link shown on the page when email fails).
- **An existing organization:** **Annotated Volumes > Create Annotated Volume**. Name it as the VikingXML `Volume`, pick
  the owning organization, and enter the VikingXML URL. **Annotation Server** is optional: leave it on
  **Use VikingXML**, or pick an existing server to bind the context to it.

Identity reads the VikingXML at once (the Volume Catalog Sync). Unless you picked a server, it links the context to
the annotation server named by `VolumeToEndpoint`, and creates that server if no context used it before. A server
you pick stays bound; later syncs don't replace it. The page shows the result. To change the server later, click
**Change** next to **Annotation Servers** on the context's page. **Volumes & Annotation servers > Volume Catalog Sync** lists
every context still without an annotation server and why.

## 5. Grant access

On the context's page click **Permissions**. One page sets both:

- **Access** on the context: who sees the volume in Viking and may open it.
- **Read**, **Annotate**, **Review** on its annotation database (the annotation server): what they can do inside.
  These apply to every context that stores its annotations in that database.

Toggle the users or groups and click **Save**. Grant to groups, not to people one by one
([Manage users and permissions](manage-users-and-permissions.md)).

For a public, read-only volume, grant Access and Read to the `Anonymous` group: every caller, signed in or not, is
a member.

## 6. Assign the correction and segmentation services

- **Section corrections:** **Services > Correction Services >** the service **> Edit**, add the context (or its
  group or organization) under **Assigned annotated volumes**. A context has one correction service. For direct SQL
  instead of OData, add `AnnotationConnections__<database>` to `Run/viking-corrections/viking-corrections.run.env`
  and `stack.ps1 viking-corrections restart`. The first maps are built at the next check
  ([Section correction](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/corrections.rst)); to build them now, run
  `correction-menu` in the container and pick **Refresh volume**.
- **Segmentation:** **Services > Segmentation Services >** the service **> Edit**, add the context under
  **Assigned annotated volumes**. The service reads the volume's tiles itself. Users also need the **User** permission on the
  service (its **Permissions**).

## 7. Check it in Viking

1. Sign in to the management site as a user who should see the volume and open **Users & Access > My Access**: the volume is listed
   with its annotation database and permissions.
2. Open the volume in Viking ([Connect to a volume](connect-to-a-volume.md)). Annotations load, and a structure can
   be created when the user holds Annotate.

## Troubleshooting

| Message (Volume Catalog Sync or context page) | Cause | Fix |
|---|---|---|
| `Could not fetch VikingXML: ...` | Identity cannot reach the URL. A private address must be on Identity's allowed list ([Identity](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/identity.rst)). | Open the URL from the web host; fix the URL or the network access. |
| `Could not parse VikingXML: ...` | The address answered with something other than XML (often an IIS 404 page). | Point the context at the `.VikingXML` file itself. |
| `VolumeToEndpoint Endpoint '<text>' is not an absolute http or https URL.` | A relative or mistyped `Endpoint`. | Fix the attribute (step 1) and click **Re-read VikingXML** on the context page. |
| The volume is listed under **Volumes without an annotation server** | No `VolumeToEndpoint`, so the volume is image-only. | Add the element (step 1) and click **Re-read VikingXML**; leave it for a volume that has no annotations. |
| `A volume named <name> already exists` | Context names are unique. | Use the existing context, or a different name. |
| The volume is missing from Viking's list | No Access grant for the user or any of their groups. | Step 5. |
| Viking opens the volume but cannot create annotations | Access without Annotate. | Grant Annotate on the annotation database (step 5). |
