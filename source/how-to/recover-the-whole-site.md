---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:host/example.targets.psd1
  - Viking:Documentation/source/deployment/index.rst
  - Viking:deploy/stacks.psd1
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildHostedService.cs
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Sam2Trainer:deploy/stacks.psd1
  - "Dev box:D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml (mounts and volumes, 2026-12-06)"
---

# Recover the whole site after losing several hosts

Bring the services back, in the right order, when more than one machine was lost at once (a fire, a flood, a
failed storage array, a stolen dev box).

```{important}
Nobody has rehearsed a whole-site recovery. Each step links the page that does it for one host or service; the
order and the hand-offs on this page follow from what each service needs, and are **untested** as a whole. Rehearse
the parts with [Test a restore](test-a-restore.md).
```

For one host that only rebooted, use [Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md).
For one volume's bad edit, use [Restore one volume's annotation database](restore-a-volume-annotation-database.md).

## What matters most

The annotation databases are the only part no rebuild can recreate: every cell, synapse and gap junction annotators
traced. Everything else comes back from git, the container registry, the NAS or a fresh certificate, some of it with
work. So the order is: get the annotations safe and served first, then sign-in, then the helper services.

## Who does what

| Role | Does |
|---|---|
| **Operator** (you) | Coordinates; rebuilds the dev box, web, IIS and compute hosts; tells annotators what was lost. |
| **Database owner** (runs SQL Server) | Restores the annotation and Identity databases. Only this person changes the SQL Server. |
| **James** | Deploys missing `DBVersion` steps to an annotation database, if a restored one is behind. |
| **Pitt IT** | New machines, network addresses, DNS records, firewall rules, the load balancer. |
| **NAS owner** | The lab NAS that holds the volumes (images and builds). |

## The order

```{mermaid}
flowchart TB
    accTitle: Order to recover the whole site
    accDescr: Recover in seven steps: 1, take stock, 2, SQL Server and the NAS, 3, the dev box and Identity, 4, the web host, 5, the IIS host, 6, the compute host, 7, check and tell people.
    A["1. Take stock"] --> B["2. SQL Server<br/>and NAS"]
    B --> C["3. Dev box<br/>and Identity"]
    C --> D["4. Web host"]
    D --> E["5. IIS host"]
    E --> F["6. Compute host"]
    F --> G["7. Check and<br/>tell people"]
```

Each step needs the one before: every service reads SQL Server; the [dev box](../reference/host-layout.md#dev-box) deploys every
other host and runs the Identity annotators sign in to; the web host issues the certificate the IIS and compute hosts
use; segmentation and corrections read annotations and tiles through the IIS services.

## 1. Take stock

1. List which machines are lost, which are damaged, and which still run. A host whose disk survived needs only
   [Recover a host after a reboot](recover-a-host-after-a-reboot.md).
2. Find the newest copy of each backup, and note its time:

   | Backup | Made by |
   |---|---|
   | Annotation and Identity database `.bak` and `.trn` files, copied off the SQL host | [Back up the annotation transaction log](back-up-the-annotation-transaction-log.md), [Back up the server data](back-up-the-server-data.md) |
   | `identity-<stamp>.zip` and `identity-letsencrypt-<stamp>.tgz` | [Update the Identity server safely, step 2](update-the-identity-server-safely.md) |
   | `viking-web-<date>.tgz`, `viking-compute-<date>.tgz` | [Back up the server data, host folders](back-up-the-server-data.md) |

3. Ask Pitt IT for replacement machines and, if their addresses change, the DNS and firewall changes
   ([Accounts and tokens, step 1](accounts-and-tokens.md); [Ports and remote access](../reference/ports-and-remote-access.md)).
   These take the longest, so ask first.
4. [Tell annotators](tell-users-about-a-change.md) the services are down and to stop tracing. Edits made to a database that is about to be
   restored are lost.

## 2. SQL Server and the NAS

**Database owner**, on a working SQL Server:

1. Restore every annotation database and the two Identity databases (`SQL_SERVER_IDENTITY_DB`,
   `SQL_SERVER_GRANTS_DB`) under their old names, to the newest time the files reach. With log backups, restore the
   full backup and then every log backup after it, as in
   [Back up the annotation transaction log, step 5](back-up-the-annotation-transaction-log.md). If the SQL host
   itself was lost, its backup history (`msdb`) went with it: order the copied files with
   `RESTORE HEADERONLY FROM DISK = N'<file>'` instead of the history query.
2. Restore all Identity and grants databases to the same moment as `identity-<stamp>.zip`, if you can. Identity's
   data-protection keys and its grants database belong together
   ([Back up the server data, Restore](back-up-the-server-data.md)).
3. Create the service logins again if the server is new, and give each database its users and roles
   ([Create and register a volume database, step 6](create-and-register-a-volume-database.md)).
4. Check each annotation database's schema version
   ([Restore one volume's annotation database, step 6](restore-a-volume-annotation-database.md)); a database behind
   the others goes to James.
5. Tell the operator the restore time of each database. That is what annotators lost.

**NAS owner:** bring the volume shares back. Volume images and builds are restored from the NAS's own backups;
Nornir can rebuild a volume from its raw tiles, but that takes days per volume
([Back up and roll back a whole volume's metadata](back-up-and-roll-back-a-volume.md)).

Check from any host before going on: SQL Server answers on its port and every NAS share on 445
([Recover a host after a reboot, step 2](recover-a-host-after-a-reboot.md)).

(the-dev-box)=
## 3. The dev box and Identity

The dev box is both the Windows machine that runs `stack.ps1` against every other host and the machine that
runs the Identity annotators sign in to ([Update the Identity server safely, Which Identity](update-the-identity-server-safely.md)).

1. Install Windows, Docker Desktop, PowerShell 7 and Git, and clone the checkouts under `D:\src\git`
   ([Set up the server hosts, step 3](set-up-server-hosts.md)). Run `Initialize-DockerHost.ps1 -Role dev` from that
   step, then restore `D:\Docker\Run` from its backup; without one, fill in `Run\_host\targets.psd1` again.
2. Put Identity's files back from `identity-<stamp>.zip`, to the paths in the table in
   [Update the Identity server safely, step 2](update-the-identity-server-safely.md): the data-protection keys, the
   three env files, `secrets.json` and `Duende_License.key`.
3. Put the TLS certificate back before Identity first starts. The data-protection keys are wrapped with the
   certificate Identity ran with when they were made; with any other certificate they cannot be read, and Identity
   then deletes its signing keys and makes new ones, so everyone signs in again (accounts and grants are kept).
   **Untested:**

   % check: skip runs on the dev box
   ```powershell
   docker volume create identityserver_identity-letsencrypt
   docker run --rm --entrypoint tar -v identityserver_identity-letsencrypt:/le -v "<backup folder>:/in:ro" identity-certbot-renewer:latest -xzf /in/identity-letsencrypt-<stamp>.tgz -C /le
   ```

   The renewer's image is built locally from an old commit; if it is gone too, recreate it first
   ([Renew the Identity certificate, Recreate the renewer](renew-the-identity-certificate.md#recreate-the-renewer)).
   A certificate that expired while the site was down still unlocks the keys; the renewer replaces it at its next
   check.
4. Build and start Identity ([Update the Identity server safely, step 4](update-the-identity-server-safely.md)) and
   check it (step 5 there). The log must not show `Deleting IdentityServer signing key`.
5. Services the dev box still serves from legacy deploys (gRPC annotation, section correction, galleries; see
   [Containers](../explanation/architecture/containers.md)): bring each back the way it was deployed, or move it to
   its stack instead ([Move a dev box service to its stack](move-a-dev-box-service-to-its-stack.md)).

Without the Identity archive: Identity starts on the restored databases, everyone signs in again, and the
management site cannot send mail or sign in until `secrets.json` is rebuilt from
`D:\Docker\mounted-configs\IdentityServer\secrets.json.example` with new secrets
([Rotate a secret](rotate-a-secret.md)). Without the licence key, request it again
([Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md)).

## 4. The web host

1. Prepare the server ([Set up the server hosts, step 2](set-up-server-hosts.md)).
2. Unpack `viking-web-<date>.tgz` into `/srv/docker` ([Back up the server data, Restore](back-up-the-server-data.md)).
   Without it, fill in the settings again ([Set up the server hosts, step 4](set-up-server-hosts.md)).
3. Start the proxy, get a certificate, push it to the other hosts, then start the rest
   ([Set up the server hosts, step 6](set-up-server-hosts.md)). The web host's certificate is not backed up; it is
   issued again.

## 5. The IIS host

The IIS host serves the WCF annotation service, OData, export and tiles: what the Viking client opens.

Follow [Build or rebuild the IIS host](build-or-rebuild-the-iis-host.md), steps 1 to 9. In short:

1. Install Windows Server with IIS, OpenSSH, the Windows features and the .NET 9 Hosting Bundle (its step 2;
   [Ports and remote access](../reference/ports-and-remote-access.md)).
2. Install the certificate: `stack.ps1 certs push -From web` from the dev box (its step 3).
3. Copy the shared binaries of all three services, Release and Debug
   ([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), steps 1 to 4).
   `stack.ps1 viking-iis deploy -Target iis` is not enough: it runs only `Deploy-VikingIis.ps1 -Action Annotation`,
   which copies the WCF annotation server alone.
4. The per-volume folders, application pools, connection strings and scale settings are IIS configuration, not
   files any deploy writes. Restore them from the export in
   [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md);
   without an export, create them again for each volume
   ([Add a volume to the services, step 3](add-a-volume-to-the-services.md)), with each volume's scales from
   [Create and register a volume database, step 8](create-and-register-a-volume-database.md).
5. Each volume's Export, the test sets and the Export Portal: its steps 6 to 8.
6. Check: `https://websvc.<domain>/<volume>/OData/` answers with the OData service document for every volume, then
   its step 9.

## 6. The compute host

1. Prepare the server with the NVIDIA driver ([Set up the server hosts, step 2](set-up-server-hosts.md)).
2. Unpack `viking-compute-<date>.tgz` into `/srv/docker`. It holds the settings and the segmentation models; a model
   not in it must be fetched from where it was trained or trained again
   ([Train a segmentation model](train-a-segmentation-model.md)).
3. Start the stacks ([Set up the server hosts, step 7](set-up-server-hosts.md)).

## 7. Check and tell people

1. Run the checks of [Set up the server hosts, step 9](set-up-server-hosts.md), then the outside check
   ([Check the services each day, step 4](check-the-services-each-day.md)).
2. Rebuild every volume's correction maps: they are rebuilt from the annotations, and the first pass at start may
   have run before the IIS services were back
   ([Operate the section-correction service, step 3](operate-the-section-correction-service.md), `A) All volumes`).
3. Open each volume in Viking and check a recently traced cell is there
   ([Connect to a volume](connect-to-a-volume.md)).
4. [Tell annotators](tell-users-about-a-change.md), per volume, the time their work was restored to. Edits after it must be traced again.
5. Tell build owners to start their builds again ([Run the TEM scripts](run-the-tem-scripts.md)).
6. Take fresh backups of everything once the site runs ([Back up the server data](back-up-the-server-data.md)).

## What a missing backup costs

| Missing | Effect | Recovery |
|---|---|---|
| Annotation database backups | Tracing since the last good copy is gone. | None. This is why the log backups exist. |
| Identity databases | Accounts, groups, volumes and grants are gone. | Recreate them by hand ([Add a volume to the services](add-a-volume-to-the-services.md), [Manage users and permissions](manage-users-and-permissions.md)). |
| Identity data-protection keys or the certificate that wrapped them | Everyone signs in again. | Nothing to do; Identity makes new keys. |
| `secrets.json`, env files, run envs | Services cannot reach SQL Server or each other. | New secrets ([Rotate a secret](rotate-a-secret.md)). |
| Segmentation models | Segmentation is unavailable for that model. | Fetch or train again. |
| Correction maps, caches, logs | None. | Rebuilt by the services. |

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Deleting IdentityServer signing key <kid> because its data-protection key is not in the key ring.` | The keys, the certificate that wrapped them and the grants database are not from the same backup. | Accept the sign-in again, or restore the three from one backup (step 3). |
| `ERROR: Timed out after <n>s waiting for SQL Server at <host>:<port>` | SQL Server is not back, or the host cannot reach it. | Step 2, then restart Identity. |
| `Skipping <database>: no annotation SQL mapping and no OData endpoint.` | The correction service started before the volume's services were registered. | Finish step 5, then rebuild (step 7.2). |
| Viking lists the volume but annotations do not load | The IIS application or its connection string for that volume is missing. | Step 5.3. |
