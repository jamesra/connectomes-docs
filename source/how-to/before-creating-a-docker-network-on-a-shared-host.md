---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (Confirm-BackendNetwork: docker network create <VIKING_BACKEND_NETWORK> with no --subnet, only when the network is missing)"
  - "connectomes-deploy:stacks/viking-proxy/compose.backend.yaml (backend network external: true)"
  - "connectomes-deploy:stacks/viking-proxy/compose.macvlan.yaml, stacks/viking-segmentation/compose.macvlan.yaml (macvlan ipam subnet = the VLAN's own subnet)"
  - "connectomes-deploy:bootstrap-ubuntu.sh at 282a155 (daemon.json: log options and default-address-pools merged with jq, only when not already set; Docker restarted only when no container runs)"
  - "nornir:nornir-docker/NornirDockerRun.ps1 at 05d6bd1 (Confirm-NornirDockerNetwork: docker network create <NORNIR_MQTT_NETWORK, default nornir-dashboard_default> with no --subnet, only when missing)"
  - "Viking:Servers/IdentityServer/docker-compose.yml (identity-network: driver bridge, no subnet)"
  - "Docker documentation: docker network create --subnet; compose networks.<name>.ipam.config.subnet; default address pools 172.17.0.0/16 to 172.31.0.0/16, then 192.168.0.0/16 in /20 blocks"
  - "Windows workstation, 2026-12-07, read-only: the docker network inspect listing in step 1; docker compose config of a throwaway compose file with ipam subnets on default and a named network (nothing created)."
  - "Not run: docker network create, and ip route on a Linux host (no network was created or changed for this page)."
---

(docker-network-subnet)=

# Before creating a Docker network on a shared host

Give every new Docker network an explicit `10.x` subnet that no other network on the host uses, so a network Docker
numbers itself can never capture a LAN address range and cut containers off from a LAN server.

When Docker picks a subnet itself, it takes the next free block from `172.17.0.0/16` to `172.31.0.0/16`, then from
`192.168.0.0/16`. The host then routes that whole range to the new bridge. If a LAN server (SQL Server, the NAS) has an address in that range, the host and every container on it stop reaching
that server: annotations stop saving and loading, and builds stop reading their images. Nothing in the logs says
"wrong subnet"; it looks like the server went down.

On an Ubuntu host set up with `bootstrap-ubuntu.sh`, Docker's default address pools are narrowed so a network
without a subnet never takes a `192.168.x.x` range ([Set up the server hosts](set-up-server-hosts.md), step 2).
That does not cover a host whose `daemon.json` already set pools, or a LAN server in the remaining
range, so give every network its own subnet anyway.

This is for **bridge** networks: a compose project's `default` network, a named network in a compose file, and
networks made with `docker network create`. A macvlan network is different: it takes the {term}`VLAN`'s real subnet from the
network team ([Give the proxy and Identity their own address on the public VLAN](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md)).

```{important}
Every step before step 3 only reads. Removing or recreating an existing network stops the containers on it: plan a
window ([Plan a maintenance window](plan-a-maintenance-window.md)).
```

(docker-network-subnet-checklist)=

## The checklist

1. List the subnets every network on the host already uses (step 1).
2. Pick a `/24` in `10.0.0.0/8` that none of them uses and that is not on the LAN (step 2).
3. Never use `192.168.x.x`, and never leave the subnet out.
4. Write the subnet into the compose file, or pass `--subnet` (step 3).
5. After the network exists, check the host still reaches its LAN servers (step 4).

(docker-network-subnet-list)=

## 1. List the subnets in use

On the host:

```bash
docker network inspect $(docker network ls -q) --format '{{.Name}} {{.Driver}} {{range .IPAM.Config}}{{.Subnet}} {{end}}'
ip -4 route
```

On a Windows computer with Docker Desktop (PowerShell 7):

```powershell
docker network inspect (docker network ls -q) --format '{{.Name}} {{.Driver}} {{range .IPAM.Config}}{{.Subnet}} {{end}}'
```

The first lists every network with its subnet; `ip -4 route` lists the ranges the host already routes, including
the bridges (`br-<id>`) and the LAN. A network on the list with a `172.x` or `192.168.x` subnet was numbered by
Docker.

(docker-network-subnet-pick)=

## 2. Pick a free 10.x /24

- Take a `/24`, `10.<a>.<b>.0/24`, that is in no line of step 1.
- Check it is not used on the LAN either. A LAN range the host reaches through its default gateway does not show in
  `ip -4 route`; the network team knows which `10.x` ranges the campus uses.
- Write the subnet and the network's name where the host's other settings are kept, so the next person sees it is
  taken.

(docker-network-subnet-create)=

## 3. Create the network with that subnet

**In a compose file**, for a named network and for the project's `default` network:

% check: skip example compose fragment, placeholders
```yaml
networks:
  default:
    ipam:
      config:
        - subnet: 10.<a>.<b>.0/24
  backend:
    name: <network name>
    ipam:
      config:
        - subnet: 10.<a>.<c>.0/24
```

Check it before `up`: `docker compose config` prints each network with its `ipam` block.

**By hand:**

% check: skip placeholders
```bash
docker network create --subnet 10.<a>.<b>.0/24 <network name>
```

**The backend network that `stack.ps1` creates** (`VIKING_BACKEND_NETWORK`,
[Run the proxy and segmentation on one host over the backend network](run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md)):
`stack.ps1` creates it with `docker network create <name>` and no subnet, but only when it is missing. Create it by
hand with `--subnet` first, before the first `up` that uses it; `stack.ps1` then leaves it alone.

**The build network that the Nornir launcher creates** (`nornir-dashboard_default`, or `NORNIR_MQTT_NETWORK`): the
`nornir-build` launcher creates it the same way, with no subnet and only when it is missing, and the dashboard joins
it. Create it by hand with `--subnet` before the first `nornir-build` or `nornir-dashboard` `up`.

(docker-network-subnet-verify)=

## 4. Check the LAN is still reachable

On the host, for each LAN server the containers use (SQL Server, the NAS):

% check: skip placeholder address
```bash
ip route get 192.0.2.10
```

The answer must leave through the LAN interface (`dev eth0` or similar), never through a `br-<id>` or `docker0`
bridge. Then run `stack.ps1 doctor` on the host ([Read stack.ps1 doctor output](read-stack-doctor-output-line-by-line.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Error response from daemon: invalid pool request: Pool overlaps with other one on this address space` | The subnet is already used by another network on the host | Pick another `/24` (step 2). |
| `could not find an available, non-overlapping IPv4 address pool among the defaults to assign to the network` | No subnet was given and Docker's own pools are used up | Give a subnet (step 3). |
| A LAN server stops answering from the host and its containers right after a network was created; `ip route get <server>` names a `br-<id>` | The new network was numbered into the LAN's range | Find the network whose ID starts with `<id>` (`docker network ls`). In a window, take its containers down, remove it and create it again with a `10.x` subnet. |
| `up` fails with an `ipam` or subnet error after you changed the subnet in a compose file | An existing network keeps its old settings | `stack.ps1 <stack> down`, then `up`, in a window. |

## Related

- [Ports and remote access](../reference/ports-and-remote-access.md): which addresses and ports each host uses.
- [Troubleshoot the server hosts](troubleshoot-server-hosts.md).
