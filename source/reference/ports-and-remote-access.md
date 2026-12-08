---
page-kind: reference
sources:
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:host/example.host.env
  - connectomes-deploy:host/example.targets.psd1
  - connectomes-deploy:bootstrap-ubuntu.sh
  - connectomes-deploy:stacks/*/compose.macvlan.yaml
  - connectomes-deploy:stacks/*/example.*
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/*.run.env
  - Viking:Servers/*/docker-compose*.yml
  - Viking:deploy/Deploy-VikingIis.ps1
  - Sam2Trainer:deploy/stacks.psd1
  - Sam2Trainer:SegmentationServer/docker-compose.yml (demo port published on every interface, f1d5f5f; SEGMENTATION_DEMO_SITE, SEGMENTATION_DEMO_BIND)
  - Sam2Trainer:SegmentationServer/rebuild-and-start.ps1
  - Sam2Trainer:docker/compose.cursor-dev.yaml
  - nornir:nornir-docker/compose.dashboard.yaml
  - agent-hub:review-kit/compose.yaml
  - nornir:nornir-docker/start-nornir-build.ps1
---

# Ports and remote access

Every port the Nornir and Viking stacks use, who must reach it, and how operators reach the internal ones.

Hosts: **web host** (`viking-proxy` and the Viking services), **compute host** (GPU: `nornir-build`,
`nornir-dashboard`, `viking-segmentation`), **IIS host** (Windows, legacy `viking-iis`), **SQL Server**, and the
**[dev box](host-layout.md#dev-box)** you deploy from. Secrets for these services: [Set up accounts and tokens](../how-to/accounts-and-tokens.md).

## Every port

Host ports are the defaults; the variable in brackets changes it.

| Host | Port | Stack / service | Bound to | Reached from |
|---|---|---|---|---|
| web host | 443/tcp | `viking-proxy` (`PROXY_HTTPS_PORT`) | all | Internet: every public name, TLS passed through by {term}`SNI` |
| web host | 80/tcp | `viking-proxy` (`PROXY_HTTP_PORT`) | all | Internet: {term}`ACME` HTTP-01 and redirect to https. Needed only for `TLS_MODE=letsencrypt` |
| web host | 5001/tcp | `viking-identity` issuer (`IDENTITY_STANDALONE_HTTPS_PORT`) | all | Proxy only (`https://<identity host>/`) |
| web host | 4001/tcp | `viking-identity` management site (`IDENTITY_MANAGEMENT_HTTPS_PORT`) | all | Proxy only (`/manage/`) |
| web host | 6001/tcp | `viking-identity` WebApi (`IDENTITY_WEBAPI_HTTPS_PORT`) | all | Proxy only (`/webapi/`) |
| web host | 4024/tcp | `viking-identity` .NET remote debugger (`REMOTE_DEBUG_PORT`) | 127.0.0.1 | Tunnel only; open only with `IDENTITY_ENABLE_REMOTE_DEBUG=true` |
| web host | 5011/tcp | `viking-annotation` gRPC (`GRPC_ANNOTATION_HTTPS_PORT`) | all | Proxy only |
| web host | 1433/tcp | `viking-annotation` test SQL (`ANNOTATION_SQL_HOST_PORT`) | all | Local tests only; profile `local-sql` |
| web host | 41443/tcp | `viking-corrections` gRPC (`SECTION_CORRECTION_HTTPS_PORT`) | all | Proxy only |
| web host | 8442/tcp | SAM2 gallery router ({term}`Sam2Trainer`, `GALLERY_ROUTER_HTTPS_PUBLISH`). No stack deploys a gallery to the web host; the galleries run on the dev box | all | Proxy only |
| web host | none | `viking-docs` (TLS on 8450 inside the proxy's Docker network) | not published | Proxy, when `VIKING_UPSTREAM_LANDING=viking-docs:8450` |
| compute host | 40443/tcp | `viking-segmentation` default model (`SEGMENTATION_HTTPS_PORT`) | all | Web host only |
| compute host | 40444/tcp | `viking-segmentation` demo page (`SEGMENTATION_DEMO_PORT`) | all; nothing answers until `SEGMENTATION_DEMO_SITE=1` and `SEGMENTATION_DEMO_BIND=0.0.0.0` | Web host only, when the demo page is on |
| compute host | 40445/tcp and up | `viking-segmentation`, one per `models.json` row with `"network": "published"` (`port` field) | all | Web host only |
| compute host | row port + 100 | plain-HTTP demo page of each model row | 127.0.0.1 | Tunnel only |
| compute host | 80/tcp | `nornir-dashboard` UI (`NORNIR_DASHBOARD_HOST_PORT`, see [Build dashboard port](#dashboard-port)) | 127.0.0.1 (`NORNIR_DASHBOARD_BIND_HOST`) | Tunnel only |
| compute host | 1883/tcp | `nornir-dashboard` Mosquitto broker, no authentication | 127.0.0.1 (`NORNIR_MQTT_BIND_HOST`) | Tunnel only |
| compute host | 5678/tcp | `nornir-build` debugpy (`NORNIR_DEBUGPY=1`, `NORNIR_DEBUGPY_PORT`) | 127.0.0.1 | Tunnel only |
| compute host | 445/tcp outbound | `nornir-build` CIFS mounts | | To the NAS |
| IIS host | 443/tcp | `viking-iis` (websvc: WCF annotation, OData, export, tiles) | all | Web host only |
| IIS host | 80/tcp | `viking-iis` plain HTTP | all | Web host only, and only while `VIKING_HTTP_UPSTREAM_WEBSVC` is set |
| SQL Server | 1433/tcp | Identity, annotation and IIS databases | | Web host and IIS host only |
| dev box | 8097/tcp | `review-kit` (agent-hub stack, `REVIEW_KIT_HOST_PORT`) | `REVIEW_KIT_BIND_HOST` (LAN) | Public as `review.<domain>` through the dev box proxy (decided by James) |
| dev box | 8060/tcp | TensorBoard in the SAM2 training container (Sam2Trainer `compose.cursor-dev.yaml`, container port 6006). Only while that container runs | all | No sign-in. The dev box proxy also routes `tensor.<domain>` to it through Cloudflare, so it is reachable from outside; whether that stays is open with James |
| dev box | 8080/tcp | SAM2 `gallery-router`, redirect to HTTPS (`GALLERY_ROUTER_HTTP_PUBLISH`) | all | Nothing needs it from outside; it only redirects to HTTPS |
| dev box | 8442/tcp | SAM2 `gallery-router`, HTTPS for `gallery.`, `tem.gallery.` and `sem.gallery.<domain>` (`GALLERY_ROUTER_HTTPS_PUBLISH`) | all | Proxy only |
| dev box | 8081/tcp | TEM mask gallery, plain HTTP | 127.0.0.1 | This machine only (checks; sign-in needs the HTTPS names) |
| dev box | 8082/tcp | SEM mask gallery, plain HTTP | 127.0.0.1 | This machine only |
| every host | 22/tcp | SSH (Windows OpenSSH on the IIS host) | all | Campus or VPN; key only |

Servers that write data (Identity, annotation, corrections) publish HTTPS only; there is no plain HTTP port.

(firewall-request)=

## Firewall request

The rules to send to Pitt IT. "Campus/VPN" is the Pitt campus network and the Pitt VPN (GlobalProtect).

| Host | Port | Allow from |
|---|---|---|
| web host | 443/tcp | Internet |
| web host | 80/tcp | Internet, only for `TLS_MODE=letsencrypt`; otherwise closed |
| web host, compute host, IIS host | 22/tcp | Campus/VPN |
| compute host | 40443, 40444, and each published model port | Web host only |
| segmentation IP (macvlan only) | 443/tcp | Web host only, as a network ACL |
| IIS host | 443/tcp | Web host only |
| compute host | 445/tcp outbound | To the NAS |
| SQL Server | 1433/tcp | Web host and IIS host only |

Never open these: the {term}`build dashboard <dashboard>` and Mosquitto, TensorBoard (8060, no sign-in), debuggers (4024, 5678), the Docker daemon API (2375, 2376),
WinRM (5985, 5986) and Remote Desktop (3389). Reach them through an SSH tunnel.

## Docker and ufw

Ports Docker publishes are inserted into iptables ahead of ufw, so **ufw does not filter them**.
`bootstrap-ubuntu.sh --open-web` opens 80 and 443 in ufw on the web host; that does not limit the other published
ports.

- Internal ports stay on `127.0.0.1` (the `*_BIND_HOST` defaults above). Do not widen them.
- Ports another host must reach are filtered in the `DOCKER-USER` chain. On the compute host, allow only the web
  host to the segmentation ports (set the interface from `ip -br link`, the web host's address, and the highest
  model port):

  ```bash
  EXT_IF=eno1
  WEB_IP=203.0.113.10
  # Inserted in reverse order: the ACCEPT ends up above the DROP.
  sudo iptables -I DOCKER-USER -i "$EXT_IF" -p tcp -m conntrack --ctorigdstport 40443:40449 --ctdir ORIGINAL -j DROP
  sudo iptables -I DOCKER-USER -i "$EXT_IF" -p tcp -s "$WEB_IP" -m conntrack --ctorigdstport 40443:40449 --ctdir ORIGINAL -j ACCEPT
  sudo iptables -L DOCKER-USER -n -v --line-numbers
  sudo apt-get install -y iptables-persistent
  sudo netfilter-persistent save
  ```

- On the web host the Identity, annotation, corrections and gallery ports are published on all interfaces; filter
  them the same way, or keep them closed at the network firewall.

## How the proxy reaches each service

| Service | Default upstream | Change with (viking-proxy run env) |
|---|---|---|
| Identity issuer, management, WebApi | `host.docker.internal:5001`, `:4001`, `:6001` | `VIKING_UPSTREAM_IDENTITY`, `_IDENTITY_MANAGEMENT`, `_IDENTITY_WEBAPI` |
| Annotation | `host.docker.internal:5011` | `VIKING_UPSTREAM_ANNOTATION` |
| Corrections | `host.docker.internal:41443` | `VIKING_UPSTREAM_CORRECTIONS` |
| Galleries | `host.docker.internal:8442` (a placeholder: nothing listens there until a gallery stack runs on the web host) | `VIKING_UPSTREAM_GALLERY`, `_TEM_GALLERY`, `_SEM_GALLERY` |
| Segmentation, its demo page | `<VIKING_COMPUTE_HOST>:40443`, `:40444` | `VIKING_UPSTREAM_SEGMENTATION`, `_SEGMENTATIONDEMO` |
| Segmentation model rows | written by `stack viking-segmentation model` to `Data/viking-proxy/models.d/segmentation.map` | the row's `network` |
| websvc (IIS) and unknown names | `<VIKING_IIS_HOST>:443` | `VIKING_UPSTREAM_WEBSVC`, `VIKING_UPSTREAM_DEFAULT` |
| Bare domain | built-in landing page | `VIKING_UPSTREAM_LANDING` |

### Segmentation network modes

| Mode | Default server | `models.json` rows |
|---|---|---|
| Published ports | The default: host ports 40443 and 40444. | `"network": "published"` (default without `VIKING_BACKEND_NETWORK`): host port `port`, reached as `SEGMENTATION_UPSTREAM_HOST:<port>` (default `VIKING_COMPUTE_HOST`). |
| Own MAC and IP (macvlan, Linux) | `STACK_COMPOSE_OVERLAYS=stacks/viking-segmentation/compose.macvlan.yaml` with `SEGMENTATION_LAN_PARENT`, `SEGMENTATION_LAN_SUBNET`, `SEGMENTATION_LAN_GATEWAY`, `SEGMENTATION_LAN_MAC`, `SEGMENTATION_LAN_IP`. Listens on `<IP>:443`; nothing published. Set `VIKING_UPSTREAM_SEGMENTATION=<IP>:443` on the web host. | `"network": "macvlan"` with `mac`, `ip`, `dhcpHostname`. |
| Backend network | not used | `"network": "backend"` (default with `VIKING_BACKEND_NETWORK`): only when `viking-proxy` runs on the same host; nothing published. |

macvlan traffic bypasses ufw and `DOCKER-USER`, and the host cannot reach its own container's IP: test from the web
host with `openssl s_client -connect <IP>:443 -servername segmentation.<domain>`. `viking-proxy` and
`viking-identity` have macvlan overlays too (`stacks/viking-proxy/compose.macvlan.yaml`,
`stacks/viking-identity/compose.macvlan.yaml` in connectomes-deploy;
[Give the proxy and Identity their own address on the public VLAN](../how-to/give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md)).

(dashboard-port)=

## Build dashboard port

The dashboard listens on port 80 inside its container. Two settings in its run env choose where the host publishes it:

| Setting | Default | Sets |
|---|---|---|
| `NORNIR_DASHBOARD_HOST_PORT` | `80` | The host port |
| `NORNIR_DASHBOARD_BIND_HOST` | `127.0.0.1` | The host address it is bound to |

`stack.ps1 nornir-dashboard status` checks `http://<NORNIR_DASHBOARD_BIND_HOST>:<NORNIR_DASHBOARD_HOST_PORT>/`.
The example tunnel (below) forwards local port 8087 to the host's port 80; if you change
`NORNIR_DASHBOARD_HOST_PORT`, change the right-hand port of that forward to match. For example, the dev box sets
`NORNIR_DASHBOARD_HOST_PORT=8087` because its proxy already holds port 80, so there the page is at
`http://127.0.0.1:8087/`.

## Tunnels

`stack.ps1 tunnel -Target <name>`, run on the dev box, opens every forward in that target's `Tunnels` list in
`Run/_host/targets.psd1` and holds them until Ctrl+C.

| Target | Forward | Opens |
|---|---|---|
| compute host | `8087:127.0.0.1:80` | Build dashboard at `http://127.0.0.1:8087` |
| compute host | `5678:127.0.0.1:5678` | debugpy |
| web host | `4024:127.0.0.1:4024` | Identity .NET remote debugger |
| web host | `1433:<sql host>:1433` | SQL Server as the web host sees it (SSMS, Azure Data Studio) |

Plain SSH does the same: `ssh -N -L 8087:127.0.0.1:80 deploy@<compute host>`.

## SSH access

`stack.ps1 -Target` and `tunnel` need key login without a password prompt. From the dev box (PowerShell):

```powershell
ssh-keygen -t ed25519 -C "deploy from <your name>"
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh deploy@<compute host> "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
ssh deploy@<compute host> true
```

Then turn off password login on each Ubuntu host (it refuses while `authorized_keys` is empty):

```bash
sudo bash bootstrap-ubuntu.sh --harden-ssh
```

On the IIS host, in an elevated PowerShell 7 (`stack.ps1` sends PowerShell commands, so the default shell must be
`pwsh`):

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Set-Service sshd -StartupType Automatic
Start-Service sshd
New-ItemProperty -Path 'HKLM:\SOFTWARE\OpenSSH' -Name DefaultShell -Value 'C:\Program Files\PowerShell\7\pwsh.exe' -PropertyType String -Force
icacls C:\ProgramData\ssh\administrators_authorized_keys /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F"
```

Keys for an administrator account go in `C:\ProgramData\ssh\administrators_authorized_keys`. Once key login works,
set `PasswordAuthentication no` in `C:\ProgramData\ssh\sshd_config` and run `Restart-Service sshd`.

The servers need no keys on each other: `stack.ps1 certs push -From web` runs on the dev box.

## Other ways in

- **VS Code Remote-SSH:** connect to `deploy@<host>`, then **Dev Containers: Attach to Running Container** to work
  inside `nornir-build`.
- **Docker contexts**, for read-only looks: `docker context create compute --docker "host=ssh://deploy@<compute host>"`,
  then `docker --context compute ps`. Use `stack.ps1 -Target` for anything that starts or changes a stack.
- **Tailscale:** a third-party service; get Pitt IT's approval first, then point `Ssh` in `targets.psd1` at the
  Tailscale names.
