---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:host/example.host.env
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-corrections.run.env
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
---

# Move a workstation service from its legacy deploy to its stack

Replace a service the workstation runs from a hand-kept deploy folder under `D:\Docker\Builds` with the same service
run by `stack.ps1`, keeping the old containers stopped (not removed) so you can switch back in a minute.

```{important}
Untested as a whole: no workstation service has been moved this way yet. Each step follows the code named in
`sources:` and the workstation's legacy files as read on 2026-12-06. The legacy files under `D:\Docker\Builds` are
not in git; read yours before you start.
```

The workstation still runs Identity, section correction, the segmentation models and the gRPC annotation services
from legacy deploys: a compose file and a `rebuild-and-start` script per service, each with its own env file, data
folder and certificate renewer. The servers in the lab (compute and web hosts) run the same services as
`stack.ps1` stacks, which read one layout ([Host layout](../reference/host-layout.md)), check their settings before
starting, and update the same way everywhere ([Deploy and update stacks](deploy-and-update-stacks.md)). Moving a
service makes the workstation one more host of that kind.

The worked example is **section correction**: the legacy compose project `viking` (service
`section-correction-service`, from `D:\Docker\Builds\SectionCorrectionService\`) becomes the stack
`viking-corrections`. It is the simplest one: both publish TLS on host port 41443, so the reverse proxy needs no
change, and the service only reads annotations, so a mistake cannot change any tracing. Do one service at a time.

| | Legacy deploy | Stack |
|---|---|---|
| Start | `D:\Docker\Builds\SectionCorrectionService\rebuild-and-start.ps1` | `stack.ps1 viking-corrections up` |
| Settings | `D:\Docker\Builds\SectionCorrectionService\.env.Docker` | `D:\Docker\Run\viking-corrections\viking-corrections.run.env`, plus `Run\_host\host.env` and `Run\_host\secrets\secrets.env` |
| Correction maps and cache | `\\wsl.localhost\Ubuntu\srv\viking\section-correction\corrections` and `...\cache` | `D:\Docker\Data\viking-corrections\corrections` and `...\cache` |
| Certificate | Its own renewer, `section-correction-certbot-renewer` | The shared `viking-certs` renewer (`D:\Docker\Certs\<domain>\`) |
| Ports | 41443 (TLS), 41080 (plain) | 41443 (TLS) only |
| Environment | `Development` | `Production` (Debug logging only when the run env sets `ASPNETCORE_ENVIRONMENT=Development`) |

Every command runs on the workstation in PowerShell 7. The env files hold SQL logins and a client secret: never
print them; copy lines between files in an editor.

## Before you start

1. `viking-certs` runs on the workstation and its certificate covers the service's name: steps 1 and 2 of
   [Move a workstation service to viking-certs](move-a-workstation-service-to-viking-certs.md). The stack reads
   only that certificate.
2. Write down what the legacy container mounts and publishes; you need it to compare and to roll back:

   % check: skip runs on the workstation
   ```powershell
   $c = docker inspect viking-section-correction-service-1 | ConvertFrom-Json
   $c.Mounts | Select-Object Source, Destination
   $c.HostConfig.PortBindings | ConvertTo-Json -Compress
   $c.Config.Labels.'com.docker.compose.project.config_files'
   ```

## 1. Tell stack.ps1 about the Viking checkout

The workstation's `D:\Docker\Run\_host\host.env` predates the Viking stacks. Without `VIKING_REPO_ROOT_HOST`,
`stack.ps1 list` shows no `viking-*` stack. Add, keeping every line already there:

```text
VIKING_REPO_ROOT_HOST=D:\src\git\Viking
VIKING_DOMAIN=<domain>
```

Also add the keys from step 2 of the viking-certs page if they are not there yet (`TLS_CERT_NAME`, `TLS_MODE`, ...).
`VIKING_DOMAIN` gives the service its name, `corrections.<domain>`; set `VIKING_HOSTNAME_CORRECTIONS` instead when
the workstation serves another name. Leave `NORNIR_DOCKER_HOST_STACKS` alone for now (step 7).

## 2. Create the stack's folders and run env

```powershell
D:\src\git\connectomes-deploy\Initialize-DockerHost.ps1 -Stacks viking-corrections -VikingRepoRoot D:\src\git\Viking -SkipDoctor
```

It creates `Run\viking-corrections\`, `Data\viking-corrections\`, `Logs\viking-corrections\` and copies the
template to `Run\viking-corrections\viking-corrections.run.env`. It never overwrites a file. It also writes the
forwarding launcher `D:\Docker\stack.ps1`, so `stack.ps1` below works from any folder once `D:\Docker` is on your
`PATH` (or type `D:\Docker\stack.ps1`).

## 3. Carry the settings over

Open the legacy `.env.Docker` and the new run env side by side.

1. Copy into the run env, unchanged: `CorrectionService__Name`, every `AnnotationConnections__<volume>` line,
   `AnnotationConnectionTemplate` if set, the `Rebuild__*` lines, and `VIKING_IDENTITY_URL` and
   `VIKING_IDENTITY_API_URL` (the workstation's Identity is not at the `identity.<domain>` default).
2. Put `VIKING_CORRECTIONS_CLIENT_SECRET` in `D:\Docker\Run\_host\secrets\secrets.env`, with the value from
   `.env.Docker`, and not in the run env: the run env is read after `secrets.env`, so even an empty line there hides
   the value. It must equal the value Identity holds for the `correction` client.
3. Leave out the rest: `Corrections__*` (the compose file sets them), `LETSENCRYPT_*`, `CERTBOT_*`, `CF_DNS_*`,
   `SECTION_CORRECTION_SSL_*` (the stack uses `viking-certs`), and the old `IdentityServer__Endpoint`,
   `IdentityServer__ApiEndpoint`, `IdentityServer__ClientSecret` (renamed, see
   [Migrate from the old Docker layout](migrate-from-the-old-docker-layout.md)).
4. Check that nothing required is missing; this builds nothing and starts nothing:

   ```powershell
   stack.ps1 viking-corrections config
   ```

   It prints nothing when the settings are complete.

## 4. Copy the correction maps

The stack reads its maps from `D:\Docker\Data\viking-corrections`. Copying keeps the legacy folder untouched for a
rollback. The maps are tens of gigabytes; copying from the WSL share takes a while:

% check: skip runs on the workstation
```powershell
robocopy \\wsl.localhost\Ubuntu\srv\viking\section-correction\corrections D:\Docker\Data\viking-corrections\corrections /E /COPY:DAT /R:1 /W:1 /NP /LOG:D:\Docker\Logs\viking-corrections\copy-corrections.log
robocopy \\wsl.localhost\Ubuntu\srv\viking\section-correction\cache D:\Docker\Data\viking-corrections\cache /E /COPY:DAT /R:1 /W:1 /NP /LOG:D:\Docker\Logs\viking-corrections\copy-cache.log
```

`robocopy` exit codes below 8 are success. Read the summary at the end of each log: `Failed` must be 0.

Skipping the copy also works: the service rebuilds every assigned volume at start (`Rebuild__RunOnStartup`), but
Viking shows no corrections for a volume until its rebuild finishes.

## 5. Switch over

Stop the legacy service and its renewer; `stop` keeps the containers for the rollback:

% check: skip runs on the workstation
```powershell
docker stop viking-section-correction-service-1 section-correction-certbot-renewer
```

Start the stack and read its log:

```powershell
stack.ps1 viking-corrections up
stack.ps1 viking-corrections logs -Tail 200
```

`up` checks the settings again, builds the image from the Viking checkout the first time, starts the container
`viking-corrections-section-correction-service-1` and probes `https://corrections.<domain>/`. Normal in the log:
`HTTPS uses CN=<domain> (expires <date>) with <n> intermediate certificate(s).` The other services of
the legacy `viking` project (the annotation and segmentation containers) keep running: only one container was
stopped.

## 6. Check it

1. `stack.ps1 viking-corrections status` shows the container `running` and the health code in green.
2. The certificate it serves is the shared one: compare fingerprints as in step 4 of
   [Move a workstation service to viking-certs](move-a-workstation-service-to-viking-certs.md), with port 41443.
3. The maps are there and rebuilds run: steps 1 and 2 of
   [Operate the section-correction service](operate-the-section-correction-service.md), without `-Target web`.
   Every volume the legacy service listed is listed again, with the same Built times (or newer, once the start-up
   check has run).
4. In Viking, open a volume with corrections and check that a cell traced across sections looks as it did before
   the move.

## 7. Make it permanent

When the checks pass:

1. Add `viking-corrections` to `NORNIR_DOCKER_HOST_STACKS` in `host.env`, so `stack.ps1 all status` and
   `stack.ps1 doctor` include it.
2. Rename the legacy start script so nobody starts the old container again by habit, for example to
   `rebuild-and-start.ps1.retired`.
3. After a week without problems, remove the stopped containers and the legacy renewer as in step 5 of the
   viking-certs page, and the legacy folder's `.env.Docker`, which holds secrets. Keep the WSL maps folder until the
   stack has completed its weekly full rebuild (`Rebuild__Cron`), then delete it.

## Roll back

At any point before step 7.3:

% check: skip runs on the workstation
```powershell
stack.ps1 viking-corrections down
docker start viking-section-correction-service-1 section-correction-certbot-renewer
```

`down` removes the stack's container but keeps `Run\` and `Data\`, so you can try again after fixing the cause. The
legacy container serves the maps it had when you stopped it; its next scheduled rebuild brings them up to date.

## Other services

The same steps move the other legacy deploys, with their own care points:

| Service | Legacy folder | Stack | Watch out for |
|---|---|---|---|
| Section correction | `Builds\SectionCorrectionService` | `viking-corrections` | The worked example above. |
| gRPC annotation | `Builds\GrpcAnnotationService` (one compose project per volume, `RC1.env`, `RC2.env`) | `viking-annotation` | The stack runs one annotation database per host; the workstation runs one per volume. Not a one-for-one move yet. |
| Segmentation | `Builds\SegmentationServer` | `viking-segmentation` | One row of `models.json` per model ([Operate the segmentation server](operate-the-segmentation-server.md)); ports must match what the reverse proxy routes to. |
| Identity | `Builds\IdentityServer` | `viking-identity` | Last. Its data-protection keys must move with it, or everyone is signed out ([Update the Identity server safely](update-the-identity-server-safely.md)). |

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Unknown stack 'viking-corrections'.` | `VIKING_REPO_ROOT_HOST` not in `host.env`. | Step 1. |
| `missing D:/Docker/Run/viking-corrections/viking-corrections.run.env (copy from ...)` | Step 2 not done. | Step 2. |
| `CorrectionService__Name is empty or a placeholder (...)`, then `Stack viking-corrections is not configured.` | A required key not carried over. | Step 3; the list names every missing key. |
| `VIKING_CORRECTIONS_CLIENT_SECRET` errors from compose, or the service log shows Identity refusing the `correction` client | The secret is missing from the host `secrets.env`, hidden by an empty line in the run env, or differs from Identity's. | Step 3.2. |
| `Bind for 0.0.0.0:41443 failed: port is already allocated` | The legacy container still runs. | `docker stop viking-section-correction-service-1`, then `up` again. |
| `SSL certificate files not found; not serving until certbot enrolls (loopback port 80 only).` | `D:\Docker\Certs\<TLS_CERT_NAME>\` is empty. | `stack.ps1 certs status`; see [Before you start](#before-you-start). |
| `status` lists every volume with `no corrections yet` | The maps were not copied, or were copied elsewhere. | Step 4, or wait for the start-up rebuild. |
