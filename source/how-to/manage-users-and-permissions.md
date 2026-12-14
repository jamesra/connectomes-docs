---
page-kind: how-to
sources:
  - Viking:Servers/Identity.Models/Permissions.cs
  - Viking:Servers/Identity.Models/Special.cs
  - Viking:Servers/Identity.DataContext/ApplicationDBContextExtensions.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AccountController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/GrantedPermissionsController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/ApplicationUsersController.cs (a29e1590a)
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/Help/Index.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/Shared/_Layout.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/GrantedPermissions/EditContext.cshtml
---

# Manage users and permissions

Give people access to volumes and services in the Identity management site, and take it away again.

The management site is `https://<identity host>/manage/`. Its **Help** page (shown to administrators) explains every
resource with a diagram; this page gives the everyday tasks.

## Who can grant what

| Right | Granted on | Lets the holder |
|---|---|---|
| **Access** | Annotation context (the volume a user opens) | See the volume in Viking and open it. Nothing else. |
| **Read** | Annotation server (one annotation database) | View its annotations and the images of every volume linked to it. |
| **Annotate** | Annotation server | Create and edit annotations; implies Read. |
| **Review** | Annotation server | Review and correct annotations; implies Read. |
| **User** | Segmentation service | Pick the service at Viking sign-in. |
| **Access Manager** | Group, segmentation or correction service | Manage who is in the group, or who may use the service. |
| **Administrator** | Organizational unit | Create, edit and delete everything under the unit and manage its permissions. Gives no annotation rights by itself. |
| **Domain Expert** | Organizational unit | Respond to the AI's questions about the unit and the units below it on the review site. Administrator does not imply it. |
| **Administrator** role | Whole site (**Users & Access > Assign Roles**) | Everything, on every page. |

Read, Annotate and Review exist only on annotation servers. A user's rights in a volume are the grants on the
volume's annotation server plus Access on the context, from the user directly and from every group they are in.
Grants on one annotation server apply to every volume that stores its annotations in that database.

The **Site Defined** groups on the Groups page are built in:

- **Everyone:** every registered user is added on sign-up.
- **Anonymous:** every caller, signed in or not. A grant to Anonymous makes a volume public.
- **Domain Experts:** its members are Domain Experts on every unit. Only site administrators edit its people; it
  cannot be renamed or deleted.
- **Administrators:** read-only. It shows the users in the Administrator role; change them on **Assign Roles**.

The group **Units created by volume registration** is in a **Software** section that only site administrators see.

## Let a new person in

1. The person registers at `https://<identity host>/manage/Account/Register` and confirms the emailed link; sign-in
   is refused until the email is confirmed. People
   invited by the Collaborator Volume Wizard register from their invite link instead; their email counts as
   confirmed. The first account ever registered on a new installation becomes site administrator.
2. Add them to the group for their lab or project: **Users & Access > Groups >** the group **> Edit**, tick them under
   **Members:**, and save. Create the group first if there is none (**Users & Access > Groups > Create New**).
3. If the group already holds the grants they need, they are done. They check under **My Access** after signing in
   again.

## Grant a group rights on a volume

1. **Resources > Annotation Contexts >** the volume **> Manage Permissions**.
2. Under **Access to this volume**, switch on **Access** for the group.
3. Under **Annotation database**, switch on **Read**, **Annotate** or **Review** for the group.
4. Click **Update Permissions**. Both tables are saved together.

To change many databases at once: **Resources > Annotation Servers**, tick the servers, **Bulk Edit Permissions**.

## Let someone use a segmentation service

**Resources > Segmentation Services >** the service **> Manage Permissions**, switch on **User** for the person or
group, **Update Permissions**. The volume must also be assigned to the service
([Add a volume to the services](add-a-volume-to-the-services.md), step 6).

## Let a lab manage its own people

Grant the lab's lead **Access Manager** on the lab's group (the group's **Permissions** button): they can add and
remove members without being a site administrator. **Administrator** on the lab's organizational unit also lets them
create volumes and manage every permission under it.

## Make someone a Domain Expert

A **Domain Expert** is an individual the AI can turn to for expert guidance in their organization. Domain Experts
have the right to respond to the AI's questions on the review site.

- **On one unit and the units below it:** **Organizations > View All Organizations >** the unit **> Permissions**,
  switch on **Domain Expert** for the person or group, and save.
- **On every unit:** add the person to the **Domain Experts** group (**Users & Access > Groups**; site administrators
  only).
- **The review site's sign-in role:** **Users & Access > Assign Roles** (the User Role Assignments page), switch on the
  **Domain Expert** column for the user. The review site admits users with this role.

The permission and the role give no rights in any volume.

## See and remove someone's access

1. **Users & Access > Users >** the user **> All Permissions** lists every grant, direct and through groups.
2. Revoke a direct grant there, or remove the user from the group that gives it.
3. To lock someone out completely, delete the account (**Users & Access > Users**, the delete button on the user's row) or set a
   new password with **Set Password**.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| **My Access** says `You don't currently have access to any volumes` | No Access grant, directly or through a group. | Grant Access on the context to one of their groups. |
| The volume is listed, but Viking shows no annotations or cannot save | Access without Read or Annotate on the annotation server. | Grant Read or Annotate under **Annotation database** on the context's **Manage Permissions**. |
| `This volume has no annotation database, so it has no annotations. Access is its only permission.` | The context is not linked to an annotation server (image-only, or its VikingXML has no `VolumeToEndpoint`). | [Add a volume to the services](add-a-volume-to-the-services.md), steps 1 and 4. |
| `You cannot edit the permissions of this volume's annotation database.` | You administer the context's organizational unit, but not the annotation server's. | Ask a site administrator or the server's owner. |
| No confirmation email arrives | SMTP is not set in `Run/viking-identity/secrets/secrets.json` (`Email` section). | Set it ([Identity](../reference/viking/server/deployment/identity.rst)); meanwhile an administrator can edit the user and tick email confirmed. |
