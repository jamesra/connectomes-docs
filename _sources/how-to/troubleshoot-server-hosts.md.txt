---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:lib/DockerHostCerts.ps1
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:host/example.host.env
  - Sam2Trainer:SegmentationServer/docker-compose.yml
---

# Troubleshoot the server hosts

Find the cause of a failing `stack.ps1` command, SSH connection, certificate or proxied name, by the message you see.

Start with the check, from the dev box:

```powershell
stack.ps1 doctor -Target all
```

Every `[FAIL]`, `[WARN]` and `[OK  ]` line it prints, with its cause and fix, is in
[Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md); this page covers the other
messages. Build appliance problems are on
[Run the build appliance](run-the-build-appliance.md); dashboard problems on
[Watch builds on the dashboard](watch-builds-on-the-dashboard.md); programmer shell problems on
[Start the Nornir programmer shell](nornir-programmer-shell.md).

## Hosts, SSH and stack.ps1

| Message | Cause | Fix |
|---|---|---|
| `pwsh: command not found` on a target, or a remote command hangs | PowerShell 7 is missing, or the Windows OpenSSH default shell is not `pwsh`. | Ubuntu: run `bootstrap-ubuntu.sh` again. Windows: SSH access in [Ports and remote access](../reference/ports-and-remote-access.md). |
| `permission denied while trying to connect to the Docker daemon socket` | The deploy user joined the `docker` group but has not logged in again. | Log out and in (SSH sessions too), or `newgrp docker`. |
| SSH asks for a password during `-Target` | The dev box key is not in the target's `authorized_keys` (Windows administrators: `C:\ProgramData\ssh\administrators_authorized_keys`). | Add the key; `stack.ps1` cannot answer prompts. |
| `Unknown stack 'viking-identity'. Known: ...` | The registry holding it was not read; the yellow lines above name which and why. | Set `VIKING_REPO_ROOT_HOST` (Viking stacks), `SAM2TRAINER_REPO_ROOT_HOST` (`viking-segmentation`) or `NORNIR_REPO_ROOT_HOST` (`nornir-dev`, `nornir-cursor-worker`) in `Run/_host/host.env`; the Viking checkout must be on branch `dev`. |
| `Not found: .../stack.ps1 (set DEPLOY_REPO_ROOT_HOST in Run/_host/host.env)` | The launcher cannot find the connectomes-deploy checkout. | Set `DEPLOY_REPO_ROOT_HOST`, or run `Initialize-DockerHost.ps1` again. |
| `NORNIR_DOCKER_HOST_STACKS is empty in .../host.env; list the stacks this host runs (comma separated).` | `host.env` has no stack list. | Run `Initialize-DockerHost.ps1 -Role <role>` again, or fill it in. |
| `Stack <stack> is not configured. Fix the items above (stack.ps1 doctor lists everything).` | A required key or secret file is missing; the red lines above name the file. | Fill it in ([Accounts and tokens](accounts-and-tokens.md)). |
| `NORNIR_MONOREPO_ROOT is deprecated for the host repo path; set NORNIR_REPO_ROOT_HOST in host.env.` | An old variable name. | Rename it in `host.env` and in your user environment. |
| `port is already allocated` or `address already in use` on the dev box | The old all-in-one `viking` compose project still runs. | `docker compose -p viking down`, then `up` again. |
| `Builds/nornir-build/start-nornir-build.ps1` cannot find `NornirDockerRun.ps1` | An old copy of the launcher. | Run `Initialize-DockerHost.ps1` again: it writes a forwarding launcher and keeps the copy as `.bak`. |

## Certificates and DNS

The doctor's certificate and DNS lines: {ref}`Read stack.ps1 doctor output line by line <doctor-certificate>`.

| Message | Cause | Fix |
|---|---|---|
| `certs letsencrypt` times out or fails the HTTP-01 check | Port 80 on the web host is closed to the Internet, DNS does not point at it yet, or `viking-proxy` is down. | Fix that, or use `TLS_MODE=acme-eab` or `certs manual`. |
| Let's Encrypt rate-limit errors while testing | Too many real issues. | `TLS_STAGING=1` in `host.env` until it works, then `0` and issue again. |
| `Certificate and key do not match (or key format unsupported)` | Wrong key file, or an encrypted key. | Use this certificate's key; decrypt with `openssl pkey -in key.pem -out key.dec.pem`. |
| `Installed certificate expires later (...) than the new one (...). Use -Force to replace it anyway.` | Safety check. | Add `-Force` if you mean it. |

## Proxied names

The doctor's upstream lines: {ref}`Read stack.ps1 doctor output line by line <doctor-proxy>`.

| Message | Cause | Fix |
|---|---|---|
| A port is reachable from outside although ufw denies it | ufw is not the only filter for ports Docker publishes. | Keep internal ports on `127.0.0.1` ([Ports and remote access](../reference/ports-and-remote-access.md)); ask the deploy maintainers for the host's firewall rules. |
| `segmentation.<domain>` fails, everything else works | The compute host does not accept 40443 (`SEGMENTATION_HTTPS_PORT`; [ports](../reference/ports-and-remote-access.md)) from the web host; on macvlan, the network ACL or `VIKING_UPSTREAM_SEGMENTATION`; or the certificate was not pushed to compute. | Check the port, then `stack.ps1 certs push -From web`. |
| `<prefix>.segmentation.<domain>` fails, the default model works | `Data/viking-proxy/models.d/segmentation.map` is missing or the proxy was not reloaded; or the certificate lacks `*.segmentation.<domain>`. | Run `stack viking-segmentation model` again; `stack.ps1 viking-proxy exec -Target web -- nginx -t`, then `stack.ps1 viking-proxy exec -Target web -- nginx -s reload` ([Reload or restart](route-a-name-through-the-web-hosts-proxy.md#proxy-reload-or-restart)); check `certs status`. |
| `viking-segmentation up` with the macvlan overlay: `invalid subnet`, or the old network card or subnet is still used | `SEGMENTATION_LAN_SUBNET` is a netmask, not CIDR; or an existing Docker network keeps old settings. | Use CIDR (`10.20.30.0/24`); `stack viking-segmentation down` before `up`. |
