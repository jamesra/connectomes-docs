---
page-kind: how-to
sources:
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:stacks/nornir-dashboard/example.nornir-dashboard.run.env
  - connectomes-deploy:host/example.targets.psd1
  - nornir:nornir-docker/compose.dashboard.yaml
  - nornir:nornir-docker/start-dashboard.ps1
  - "nornir:nornir-docker/NornirDockerRun.ps1 at 05d6bd1 (the build launcher creates nornir-dashboard_default when missing and joins it, NORNIR_MQTT_HOST=mosquitto)"
  - nornir:nornir-builddashboard/nornir_dashboard/config.py
  - nornir:nornir-builddashboard/nornir_dashboard/main.py
---

# Watch builds on the dashboard

Start the {term}`build dashboard <dashboard>` next to `nornir-build`, open it from your desk, and find a run's progress and logs.

`nornir-dashboard` is a Mosquitto broker plus a web page. `nornir-build` on the same host publishes each run's
progress, status and log lines to it; the dashboard keeps them in SQLite, so finished runs stay visible.

## 1. Start it

Start it before or after `nornir-build`; the order doesn't matter:

```powershell
stack.ps1 nornir-dashboard up -Target compute
stack.ps1 nornir-dashboard status -Target compute
```

## 2. Open it

The page and the broker listen on the host's loopback address only. From the dev box:

1. Open the tunnel (leave it running):

   ```powershell
   stack.ps1 tunnel -Target compute
   ```

2. Browse to <http://127.0.0.1:8087>, the tunnel's local port.

On the host itself the page is at `http://127.0.0.1:<NORNIR_DASHBOARD_HOST_PORT>/` (default 80). Which port is which:
[Build dashboard port](../reference/ports-and-remote-access.md#dashboard-port).

## 3. Read a run

- Pick the run in the list. A run with no messages for 10 minutes shows as stale.
- The log pane shows the newest lines first; scroll or use **Load older** for earlier ones.
- Search and the level boxes (errors, warnings, info, debug, events, status) search every kept line, not only the
  loaded page.
- **Download logs** saves what the filters match.

Runs idle for 30 days are deleted. The full log of every build stays in `Logs/nornir-build` on the host.

## Update the dashboard

```powershell
stack.ps1 nornir-dashboard rebuild -Target compute
```

This rebuilds the image from the Nornir checkout's `nornir-builddashboard` sources and recreates only the dashboard;
the broker keeps running, so live runs keep their details. Hard-refresh the browser afterwards. Messages sent while
the dashboard was down are not replayed.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| Browser cannot connect to `127.0.0.1:8087` | The tunnel is not open, or the dashboard is down. | Step 2; `stack.ps1 nornir-dashboard status -Target compute`. |
| A running build is missing | `NORNIR_MQTT_HOST` is set in its settings, or the host's Nornir checkout is out of date. | Leave `NORNIR_MQTT_HOST` unset and run `stack.ps1 -Target compute -Sync`; the next `nornir-build` start reports. |
| `attempt to write a readonly database` in the logs | The data volume was created by a root container. | `stack.ps1 nornir-dashboard up -Target compute` again; the launcher gives the volume back to the dashboard user. |
| `status` prints `[WARN] health check skipped: NORNIR_DASHBOARD_BIND_HOST, NORNIR_DASHBOARD_HOST_PORT unset (set in <path>)` | The host has no `Run/nornir-dashboard/nornir-dashboard.run.env` (`stack.ps1` reads no other name, such as `dashboard.run.env`). | Rename the file to `nornir-dashboard.run.env`, or run `Initialize-DockerHost.ps1` again to copy the template. |
| `401` `invalid_or_missing_token` from `/api/...`; the page stays empty | A token is set. | Open `http://127.0.0.1:8087/?token=<token>` once. |

## Less common

- **Open it beyond loopback:** first set a token (`stack.ps1 secrets new nornir-dashboard`), then widen
  `NORNIR_DASHBOARD_BIND_HOST`, and filter the port as in
  [Ports and remote access](../reference/ports-and-remote-access.md). Clients send the token as
  `Authorization: Bearer <token>`, an `X-Dashboard-Token` header, or `?token=`. The broker has no login: keep
  `NORNIR_MQTT_BIND_HOST` on `127.0.0.1`.
- **Retention, stale time, delete permission:** keys of `Run/nornir-dashboard/nornir-dashboard.run.env`
  ([Nornir configuration reference](https://nornir.github.io/deployment/configuration_reference.html)).
- **On a dev box:** `stack.ps1 nornir-dashboard up` without `-Target`; the page is at `http://127.0.0.1/`.
