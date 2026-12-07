---
page-kind: how-to
sources:
  - "connectomes-deploy:stacks/viking-proxy/compose.macvlan.yaml (PROXY_LAN_PARENT, _SUBNET, _GATEWAY, _IP, _MAC; ports !reset []; gw_priority 100 on lan, 0 on default; Docker Engine 28+, Compose 2.33+; Linux only)"
  - "connectomes-deploy:stacks/viking-identity/compose.macvlan.yaml (IDENTITY_LAN_IP, _MAC, _NETWORK default viking-proxy_lan, external; gw_priority 100 on lan; start viking-proxy first)"
  - "connectomes-deploy:docs/proxy-public-vlan.md (network prerequisites, settings, switch-over checks, rollback)"
  - "connectomes-deploy:lib/StackLib.ps1 (Get-StackComposeOverlays: STACK_COMPOSE_OVERLAYS, comma list, relative to DEPLOY_REPO_ROOT_HOST; Test-StackRequired: missing overlay file)"
  - "connectomes-deploy:stack.ps1 (Test-StackHealth with STACK_HEALTH_EXEC_SERVICE; Invoke-Doctor probes upstreams from inside the proxy on the macvlan overlay)"
  - "connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md (return traffic must leave on the VLAN; the host cannot reach its own macvlan addresses; test from inside the proxy)"
  - "Viking:Servers/proxy/docker-compose.yml (ports 80 and 443; healthcheck curl http://127.0.0.1/healthz)"
  - "Viking:deploy/stacks.psd1 (viking-proxy HealthUrl http://127.0.0.1/healthz)"
  - "Rehearsal 2026-12-07 on the dev box at connectomes-deploy 2024de6, throwaway layout and objects only: stack.ps1 doctor -Root with the proxy overlay and documentation addresses (192.0.2.0/27), first without PROXY_LAN_IP, then with it; docker compose config of the Viking proxy compose file plus the overlay (no ports, lan gw_priority 100, macvlan driver and parent); a throwaway compose project naming a missing external network; two macvlan networks on one parent and subnet (the second refused), then removed. No live host, container, proxy or certificate was touched; no macvlan container was started (Docker Desktop can't put one on the LAN)."
---

# Give the proxy and Identity their own address on the public VLAN

Put `viking-proxy`, and then `viking-identity`, on their own MAC and IP address on a public-facing VLAN while the
web host itself stays on its own VLAN, check it from outside, and put it back.

This is how the web host is set up today: the campus load balancer passes HTTPS straight through to the proxy's
address and to Identity's address ([Containers](../explanation/architecture/containers.md)). Use this page when you
rebuild the web host or move the proxy to a new one. It works on a Linux host only: Docker Desktop keeps a macvlan
container off the LAN.

Every command runs on the dev box in PowerShell 7 with `-Target web`, unless the step says otherwise. The addresses
below are documentation examples (`192.0.2.x`); use the ones IT gives you.

(vlan-what-changes)=

## What changes

| | Without the overlay | With it |
|---|---|---|
| Where the proxy answers | The host's address, ports 80 and 443 | Its own address on the VLAN, ports 80 and 443; nothing on the host's address |
| The proxy's default route | The host's uplink | The VLAN's gateway, so replies to the balancer and calls to remote upstreams (the segmentation server) leave through the VLAN |
| Services on the same host | `host.docker.internal` | The same: the proxy keeps its bridge network |
| Firewall (`ufw`, `DOCKER-USER`) | Applies to published ports | Doesn't see macvlan traffic: filter at the network |
| Tests from the host itself | Work | Fail: a host can't reach its own macvlan addresses |
| `stack.ps1 viking-proxy status` health check | From the host | From inside the container (`STACK_HEALTH_EXEC_SERVICE`) |

A container on both networks must send its replies out through the VLAN. If replies left through the bridge, the
balancer would drop the connection: the overlays give the VLAN the higher `gw_priority` (100, the bridge 0) for that
reason. Don't change those numbers.

```{mermaid}
flowchart TB
    accTitle: The proxy and Identity on the public VLAN
    accDescr: The load balancer passes HTTPS to the proxy's VLAN address and to Identity's VLAN address. The proxy forwards to services on the same host over its bridge network, and to the compute host over the VLAN.
    lb["Load<br/>balancer"] -->|"443"| px["viking-proxy<br/>VLAN address"]
    lb -->|"443"| id["viking-identity<br/>VLAN address"]
    px -->|"bridge"| svc["Services on<br/>the web host"]
    px -->|"VLAN"| seg["Segmentation<br/>(compute host)"]
```

(vlan-before)=

## Before you start

1. Ask IT for, and write down:
   1. the public VLAN trunked (tagged) to the web host's switch ports;
   2. one address on that VLAN for the proxy and one for Identity, the VLAN's subnet and gateway;
   3. if port security is on, two extra MAC addresses allowed on those ports. Pick them yourself, locally
      administered: `02:` followed by five bytes, never `02:42:` (Docker's own range);
   4. inbound TCP 80 and 443 from the internet (or the balancer) to the proxy's address, and 443 to Identity's;
   5. public DNS for the proxy's names and the Identity name to the public addresses in front of them.
2. Check the versions on the web host (Docker Engine 28 or newer, Compose 2.33 or newer, for `gw_priority`):

   ```powershell
   stack.ps1 doctor -Target web
   ```

   The lines `[OK  ] docker engine <version>` and `[OK  ] docker compose <version>` show them.
3. Plan a window. Recreating the proxy moves every name it serves to the new address, and nothing answers on the old
   one: [Plan a maintenance window](plan-a-maintenance-window.md). Tell people first
   ([Tell users about a change](tell-users-about-a-change.md)).

(vlan-proxy)=

## 1. Settings for the proxy

On the web host, add these lines to `Run/viking-proxy/viking-proxy.run.env`
([Host layout](../reference/host-layout.md)):

% check: skip settings lines in a run env, with example addresses
```text
STACK_COMPOSE_OVERLAYS=stacks/viking-proxy/compose.macvlan.yaml
PROXY_LAN_PARENT=<nic>.<vlan id>
PROXY_LAN_SUBNET=192.0.2.0/27
PROXY_LAN_GATEWAY=192.0.2.1
PROXY_LAN_IP=192.0.2.20
PROXY_LAN_MAC=02:00:00:00:00:20
STACK_HEALTH_EXEC_SERVICE=viking-proxy
```

| Key | Value |
|---|---|
| `STACK_COMPOSE_OVERLAYS` | The overlay file, relative to the connectomes-deploy checkout. A comma list when there are several. |
| `PROXY_LAN_PARENT` | The host's network card, or `<card>.<VLAN id>`. Docker makes the tagged sub-interface when the name has a dot and it is missing; no netplan change is needed. |
| `PROXY_LAN_SUBNET`, `PROXY_LAN_GATEWAY` | The VLAN's subnet and gateway. |
| `PROXY_LAN_IP`, `PROXY_LAN_MAC` | The proxy's address and the MAC you registered. |
| `STACK_HEALTH_EXEC_SERVICE` | `viking-proxy`: `status` runs the health check inside the container, because the host can't reach it. |

The web host's default upstream must stay a live listener, or the balancer's health checks mark the address down
([Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md)).

(vlan-check-settings)=

## 2. Check the settings

```powershell
stack.ps1 doctor -Target web
```

Before the switch, these lines are normal:

- `[OK  ] [viking-proxy] compose config valid`
- `[WARN] [viking-proxy] macvlan overlay on, but no running proxy container to probe upstreams from` only when the
  proxy is stopped. A running proxy is probed from its old address until the switch.

A missing key shows as `[FAIL] [viking-proxy] compose config: ... required variable PROXY_LAN_IP is missing a value:
PROXY_LAN_IP (the reserved IP) must be set for the macvlan overlay`. Every line:
[Read `stack.ps1 doctor` output line by line](read-stack-doctor-output-line-by-line.md). To check the overlay keys
before the live run env changes, run `config` and `doctor` on a copy, on the web host itself:
[Rehearse a stack change on a scratch layout](rehearse-a-stack-change-on-a-scratch-layout.md#rehearse-config).

(vlan-switch)=

## 3. Switch the proxy over

In the window:

```powershell
stack.ps1 viking-proxy up -Target web
stack.ps1 viking-proxy status -Target web
```

`status` ends with `health http://127.0.0.1/healthz (in <container>) -> 200`.

(vlan-check-outside)=

## 4. Check it from outside the host

The web host can't reach the proxy's new address, so test from another machine on the VLAN, then from off campus:

```bash
curl -kI https://192.0.2.20/
curl -I http://<domain>/
```

Then from the dev box:

```powershell
stack.ps1 doctor -Target web
```

Every `[viking-proxy] upstream <host>:<port> reachable from <container>` line should be `[OK  ]`: the doctor now
probes each upstream from inside the proxy, the way nginx reaches it. Then run the daily check
([Check the services each day](check-the-services-each-day.md)). Say where each check ran from: a check from inside
campus doesn't prove access from outside.

(vlan-identity)=

## 5. Put Identity on the same VLAN

Identity joins the macvlan network the proxy's overlay made (`viking-proxy_lan`), because Docker refuses a second
network with the same parent and subnet. So the proxy goes first.

1. Add to `Run/viking-identity/viking-identity.run.env` on the web host:

   % check: skip settings lines in a run env, with example addresses
   ```text
   STACK_COMPOSE_OVERLAYS=stacks/viking-identity/compose.macvlan.yaml
   IDENTITY_LAN_IP=192.0.2.21
   IDENTITY_LAN_MAC=02:00:00:00:00:21
   ```

   `IDENTITY_LAN_NETWORK` defaults to `viking-proxy_lan`; set it only if the proxy's network has another name.
   Keep the MAC fixed, so it never changes when the container is recreated.
2. Plan the window as for any Identity recreate ([Update the Identity server safely](update-the-identity-server-safely.md)),
   then:

   ```powershell
   stack.ps1 viking-identity up -Target web
   stack.ps1 viking-identity status -Target web
   ```

3. From a machine outside the host, check that sign-in's discovery document answers:

   ```bash
   curl -sI https://identity.<domain>/.well-known/openid-configuration
   ```

Identity keeps its bridge network for SQL Server. With the VLAN as its gateway, Docker publishes no host ports for
it: 443, 5001 and 6001 answer on its VLAN address only (measured on the web host, 2026-12-07; connectomes-deploy
392728b). Its replies to the balancer leave through the VLAN (the overlay's `gw_priority`), which the balancer needs
because it connects from addresses off the VLAN.

(vlan-roll-back)=

## Roll back

Identity first, because it uses the proxy's network:

1. In `Run/viking-identity/viking-identity.run.env`, put `#` before the `STACK_COMPOSE_OVERLAYS` line, then:

   ```powershell
   stack.ps1 viking-identity up -Target web
   ```

2. In `Run/viking-proxy/viking-proxy.run.env`, put `#` before `STACK_COMPOSE_OVERLAYS` and
   `STACK_HEALTH_EXEC_SERVICE`, then:

   ```powershell
   stack.ps1 viking-proxy up -Target web
   ```

The proxy answers on the host's own ports again. Public DNS and the balancer must point back at the host's address:
ask IT, in the same window.

(vlan-troubleshooting)=

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `[FAIL] [viking-proxy] compose config: error while interpolating services.viking-proxy.networks.lan.ipv4_address: required variable PROXY_LAN_IP is missing a value: ...` (also `PROXY_LAN_MAC`, `_PARENT`, `_SUBNET`, `_GATEWAY`) | A key the overlay needs is not set. | Set it in the run env (step 1). |
| `[FAIL] [viking-proxy] STACK_COMPOSE_OVERLAYS names a missing file: <path>` | A typo, or the connectomes-deploy checkout on the host is old. | Fix the path; pull the checkout (`-Sync`). |
| `network viking-proxy_lan declared as external, but could not be found` on `viking-identity up` | The proxy is not on its overlay yet, or its network has another name. | Do steps 1 to 3 first, or set `IDENTITY_LAN_NETWORK`. |
| `Error response from daemon: invalid pool request: Pool overlaps with other one on this address space` | A second macvlan network with the same subnet, e.g. an older one made by hand. | `docker network ls` on the host; join the existing network instead (Identity does that by default). |
| `health: no running container for service viking-proxy` from `status` | The proxy container isn't running. | `stack.ps1 viking-proxy logs -Target web`. |
| `curl` from the web host itself times out on the new address | Normal: a host can't reach its own macvlan addresses. | Test from another machine, or from inside the proxy container. |
| Works on campus, times out off campus | Public DNS or the balancer still points at the old address, or the inbound rule is missing. | Check public DNS (`dig @8.8.8.8 <name>`), then ask IT. |
| Connections reach the proxy but hang during the TLS handshake | Replies leave through the bridge, so the balancer drops them. | Don't change the overlays' `gw_priority`; check that `docker inspect` of the container shows both networks. |
