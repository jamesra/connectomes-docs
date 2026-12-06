---
page-kind: how-to
sources:
  - connectomes-deploy:Move-DockerHostLayout.ps1
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:host/example.targets.psd1
---

# Migrate from the old Docker layout

Move a host that predates `stack.ps1` (one folder convention per service, Nginx Proxy Manager, launchers in
`nornir-docker/deploy`) to the current [host layout](../reference/host-layout.md).

Moving is a copy, not a rename: old files stay where they are until you delete them. Run each command on the host
being moved, in PowerShell 7.

## Hosts set up by the old nornir-docker/deploy scripts

Before 2026-10-21 the deploy scripts lived in the Nornir checkout under `nornir-docker/deploy/`. A host set up by
them has a `<root>/stack.ps1` that still forwards there and a `host.env` without `DEPLOY_REPO_ROOT_HOST`.

1. Clone connectomes-deploy: `/srv/connectomes-deploy` on Ubuntu, next to the other checkouts on Windows.

   ```bash
   git clone https://github.com/jamesra/connectomes-deploy.git /srv/connectomes-deploy
   ```

2. Run its `Initialize-DockerHost.ps1` with the host's role (`compute`, `web`, `iis` or `dev`):

   ```bash
   pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Role compute -SetUserEnv
   ```

   It rewrites `<root>/stack.ps1` to forward to the new checkout, adds `DEPLOY_REPO_ROOT_HOST` to `host.env`, and
   copies only the templates that are missing.
3. On the dev box, add `DEPLOY_REPO_ROOT_HOST` to each target's `Repos` in `Run/_host/targets.psd1`, so `-Sync`
   updates the new checkout.
4. Compare each `Run/<stack>/<stack>.run.env` with its current template, then:

   ```bash
   stack doctor
   ```

## Hosts with the older per-service layout

1. See what would be copied (nothing is written):

   ```powershell
   D:\src\git\connectomes-deploy\Move-DockerHostLayout.ps1 -WhatIf
   ```

2. Copy:

   ```powershell
   D:\src\git\connectomes-deploy\Move-DockerHostLayout.ps1
   ```

   It never deletes or overwrites. Several old env files that map to one `<stack>.run.env` are joined, each under a
   header naming its source. When the destination exists, it writes `<dest>.migrated` next to it for you to merge.
   `-From` and `-To` move to another root (for example `-To \\newserver\c$\srv\docker`).
3. Create the rest of the tree and the launchers:

   ```powershell
   D:\src\git\connectomes-deploy\Initialize-DockerHost.ps1 -Role <role>
   ```

4. Compare each migrated env file with its template and rename old keys; the script does not rename them.
5. On the dev box, stop the old all-in-one `viking` compose project before the first `up` (its ports clash):

   ```powershell
   docker compose -p viking down
   ```

6. `stack.ps1 doctor`, then start the stacks ([Deploy and update stacks](deploy-and-update-stacks.md)).
7. Delete the old files once the stacks run.

## Old to new

What `Move-DockerHostLayout.ps1` copies:

| Old | New |
|---|---|
| `Run\nornir-dashboard\dashboard.run.env` | `Run\nornir-dashboard\nornir-dashboard.run.env` (the old name is still read) |
| `Builds\IdentityServer\.env.All`, `.env.All.Production`, `.env.All.Docker` | `Run\viking-identity\viking-identity.run.env` |
| `Configs\IdentityServer\Duende_License.key` or `mounted-configs\IdentityServer\Duende_License.key` | `Run\viking-identity\secrets\Duende_License.key` |
| `mounted-configs\IdentityServer\secrets.json` | `Run\viking-identity\secrets\secrets.json` |
| `mounted-configs\IdentityServer\DataProtectionKeys` or `<Viking checkout>\Servers\IdentityServer\DataProtectionKeys` | `Data\viking-identity\DataProtectionKeys`. Copy before the first `viking-identity` start, or every user is signed out. |
| `Builds\cloudflare.ini`, `Builds\IdentityServer\cloudflare.ini`, `Builds\SegmentationServer\cloudflare.ini` | `Run\viking-certs\secrets\cloudflare.ini` |
| `Builds\GrpcAnnotationService\.env.Docker`, `Builds\AnnotationSql\.env` | `Run\viking-annotation\viking-annotation.run.env` |
| `Builds\GrpcAnnotationService\corrections` | `Data\viking-corrections\corrections` |
| `Builds\SectionCorrectionService\.env.Docker` | `Run\viking-corrections\viking-corrections.run.env` |
| `Builds\SegmentationServer\.env` | `Run\viking-segmentation\viking-segmentation.run.env` |
| `Run\segmentation-server` (model files) | `Data\viking-segmentation\models` |
| `Builds\AnnotationGallery\.env` | `Run\sam2-gallery\sam2-gallery.run.env` (the gallery is started from the Sam2Trainer repository, not by `stack.ps1`) |
| `mounted-configs\nornir-build-*` | left in place; `-IncludeWork` copies them to `Work\` (rarely useful) |

What replaces the rest, by hand:

| Old | New |
|---|---|
| `C:\Docker` (old default root) | `D:\Docker` on Windows, `/srv/docker` on Ubuntu; `NORNIR_DOCKER_USER_ROOT` keeps another root |
| `Builds\ReverseProxy` (Nginx Proxy Manager, admin port 81) | the `viking-proxy` stack; routes come from `VIKING_HOSTNAME_*`, no admin page |
| `*-letsencrypt` Docker volumes | `Certs\<TLS_CERT_NAME>\` (`stack.ps1 certs ...`) |
| `Builds\*\rebuild-and-start.ps1`, `restart_omni.cmd` | `stack.ps1 <stack> rebuild` or `restart` |
| `Builds\nornir-build\*.ps1` copies of the launchers | forwarding launchers written by `Initialize-DockerHost.ps1` |
| `Run\nornir-dev\` net-mount files | `Run\nornir-net-mounts\` (the old place is still read) |
| `Builds\nornir-cursor-worker\.env.cursor-worker` | `Run\nornir-cursor-worker\nornir-cursor-worker.run.env` (the old file is still found) |
| `NORNIR_MONOREPO_ROOT` | `NORNIR_REPO_ROOT_HOST` (the old name is still read, with a warning) |
| `Initialize-NornirBuildAppliance.ps1 -MonorepoRoot` | connectomes-deploy `Initialize-DockerHost.ps1 -Role compute -NornirRepoRoot` |
| `legacy-interactive-container.ps1`, `dev/start.ps1`, `prod/start.ps1` | `stack.ps1 nornir-build shell` or `stack.ps1 nornir-dev shell` |

Viking keys that changed in the move are listed in the [Viking deployment pages](../reference/viking/server/deployment/toctree.rst).
