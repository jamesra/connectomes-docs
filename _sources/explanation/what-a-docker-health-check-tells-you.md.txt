---
page-kind: explanation
sources:
  - "Viking:Servers/proxy/docker-compose.yml and Servers/proxy/templates/http.conf.template (healthcheck curl http://127.0.0.1/healthz, 30s/5s/3, start 10s; /healthz returns 200 ok)"
  - "Viking:Servers/docs/docker-compose.yml (viking-docs healthcheck curl -kfsS https://127.0.0.1:8450/, 30s/5s/3, start 10s; viking-docs-sync none)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (identity-all-services: /app/health-check.sh, 30s/10s/3, start_period 960s to cover the SQL wait, default 900 s, plus warm-up)"
  - "Viking:Servers/IdentityServer.Dockerfile (health-check.sh: curl -fsSk https://localhost:5001/.well-known/openid-configuration, :6001/health, :4001/, set -e)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (annotation-sql, profile local-sql: sqlcmd SELECT 1, 5s/5s/30, start 20s; grpc-annotation-service depends_on annotation-sql condition service_healthy, required false; no healthcheck on the service)"
  - "Sam2Trainer:SegmentationServer/Dockerfile (HEALTHCHECK python3 -m segmentation_server.healthcheck, 30s/15s/3, start-period 600s)"
  - "connectomes-deploy:stacks/viking-segmentation/compose.macvlan.yaml at 86a22cc (network helper healthcheck: /tmp/segmentation-net.bound when SEGMENTATION_DHCP=1, 30s/5s/3, start 60s)"
  - "connectomes-deploy:stack.ps1 at 86a22cc (Test-StackHealth: one request to the registry's HealthUrl, Invoke-WebRequest -TimeoutSec 8 -MaximumRedirection 0, pass below 500; STACK_HEALTH_EXEC_SERVICE runs curl inside the service's container; runs after up, restart, rebuild and status; Invoke-Doctor reads neither Docker health nor HealthUrl: configuration, compose config, launcher, GPU, certificate, DNS, proxy upstreams, DOCKER-USER, sshd)"
  - "Docker Engine HEALTHCHECK and compose healthcheck behaviour (start period, retries, timeout, last five results, 4096-byte output) as recorded on the how-to page this explanation came from, checked on the dev box (Docker Engine 29.9.3) on 2026-12-07"
---

# What a Docker health check tells you

A Docker health check is a command Docker runs inside a container on a timer. Its result is a label on the
container, `(healthy)` or `(unhealthy)`; it is a signal for people, not an action.

For the services that serve tissue images and annotations, the label answers one narrow question: did the probe
this container was built with pass, from inside the container, a moment ago? It does not say that users can reach
the service, and on its own it changes nothing. Knowing what each probe tests tells you how much a green label is
worth. Reading the probe results and fixing a container is
[Read health-check output and fix an unhealthy container](../how-to/read-health-check-output-and-fix-an-unhealthy-container.md).

## The states

| State | Shown in `docker ps` as | Means |
|---|---|---|
| `starting` | `(health: starting)` | The container is in its start period and no probe has passed yet. |
| `healthy` | `(healthy)` | The last probe passed. |
| `unhealthy` | `(unhealthy)` | `retries` probes in a row failed. |
| none | nothing after the status | The container has no health check. |

```{mermaid}
flowchart TB
    accTitle: Docker health states
    accDescr: A container starts in the starting state. One passing probe makes it healthy. During the start period failures are ignored; after it, retries failures in a row make it unhealthy. One passing probe makes an unhealthy container healthy again.
    S["starting"] -->|"one pass"| H["healthy"]
    S -->|"after start period:<br/>retries failures in a row"| U["unhealthy"]
    H -->|"retries failures<br/>in a row"| U
    U -->|"one pass"| H
```

## The timer settings

Each check has four settings, in the image (`HEALTHCHECK`) or in the compose file (`healthcheck:`):

- **`interval`**: how often the probe runs.
- **`timeout`**: how long one probe may take. A probe that runs longer counts as a failure.
- **`retries`**: how many failures in a row turn the container `unhealthy`.
- **`start_period`**: how long after start failures are ignored. The first pass ends it early.

So the slowest a running service can turn `unhealthy` is about `retries` × `interval` after it stops answering, and
after a restart a failing service shows `(health: starting)` for the whole start period first. The long start
periods are deliberate: a segmentation server loads its model before it answers, and Identity waits for its
database (up to 900 s by default) before it starts.

| Check | interval | timeout | retries | start period |
|---|---|---|---|---|
| `viking-proxy` | 30 s | 5 s | 3 | 10 s |
| `viking-docs` | 30 s | 5 s | 3 | 10 s |
| Identity | 30 s | 10 s | 3 | 960 s |
| Segmentation servers | 30 s | 15 s | 3 | 600 s |
| Segmentation network helper (macvlan overlay) | 30 s | 5 s | 3 | 60 s |
| `viking-annotation-sql` (profile `local-sql`) | 5 s | 5 s | 30 | 20 s |

## What Docker does and doesn't do with the result

| Docker does | Docker does not |
|---|---|
| Runs the check every `interval`, inside the container, as a separate process. | Restart, stop or recreate an unhealthy container. `restart: unless-stopped` acts only when the main process exits. |
| Ignores failures during `start_period`; the first success ends the start period early. | Take an unhealthy container out of the reverse proxy. `viking-proxy` passes connections by name and never asks Docker about health. |
| Marks it `unhealthy` after `retries` failures in a row, and `healthy` again after one success. | Keep more than the last five probe results. |
| Counts a probe that runs longer than `timeout` as a failure. | Keep more than 4096 bytes of each probe's output. |
| Holds back a service with `depends_on: condition: service_healthy` at `up` until its dependency is healthy. Only `viking-annotation` uses it, on `annotation-sql`. | Re-check `depends_on` later: a dependency that turns unhealthy after `up` leaves the dependent running. |

## How deep each of our checks reaches

A probe can only prove what it asks. Ours fall into three depths:

- **The web server answers.** `viking-proxy` asks its own `/healthz`, a fixed `200 ok`. It stays healthy when every
  backend behind it is down. `viking-docs` asks for the docs page over TLS, so it also fails without a certificate
  or site files.
- **The service does its real work.** Identity's probe asks all three of its processes (sign-in, WebApi,
  management site) and fails on the first that does not answer. A segmentation server's probe makes a real
  `GetServerStatus` call over TLS, so a missing certificate, a certificate name mismatch or a server too busy to
  answer within 15 s all show. `viking-annotation-sql` runs `SELECT 1`, so it fails when SQL Server does not accept
  a login.
- **No check at all.** The gRPC annotation and section-correction services, `viking-certs`, Mosquitto and
  `viking-docs-sync` have none; they never show `(healthy)`.

The exact command for each container and the failures it reports are in step 3 of
[Read health-check output and fix an unhealthy container](../how-to/read-health-check-output-and-fix-an-unhealthy-container.md#3-match-the-check-to-its-service).

## The other health check: `stack.ps1`'s health line

`stack.ps1 <stack> status` runs a second, separate check, and so do `up`, `restart` and `rebuild` a few seconds after
compose finishes. It sends one HTTP request to the stack's `HealthUrl` from the registry and prints one line:
`[OK  ]` for any answer below code 500, `[FAIL]` otherwise, or `[WARN] health check skipped: ...` when a variable in
the URL is not set ([Stack commands](../reference/stack-commands.md)).

The two checks look from different places:

| | Docker's health check | `stack.ps1` health line |
|---|---|---|
| Runs | Inside the container, every `interval` | On the host, only when you run `status`, `up`, `restart` or `rebuild` |
| Asks | The probe built into the image or compose file | The stack's `HealthUrl` (from inside one container instead when the run env sets `STACK_HEALTH_EXEC_SERVICE`) |
| Proves | The process answers on its own loopback | The service answers through the published port or public name, as seen from that host |
| Result kept | Last five probes, in `docker inspect` | Printed once; never changes the exit code |

So they can disagree. `(healthy)` with a `[FAIL]` line points at the path to the container (port, name, DNS,
network); `(unhealthy)` with an `[OK  ]` line points at something only the probe asks, or at a probe whose own setup
is wrong. Each line's meaning: [Read a stack's health line in `stack.ps1` status and up](../how-to/read-a-stacks-health-line-in-stack-ps1-status.md).

`stack.ps1 doctor` reads neither. It checks that a host is set up to run its stacks (configuration, compose
files, GPU, certificate, DNS, the proxy's upstreams) and does not look at running containers' health
([Read `stack.ps1 doctor` output line by line](../how-to/read-stack-doctor-output-line-by-line.md)).
