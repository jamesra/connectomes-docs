---
page-kind: how-to
sources:
  - nornir:nornir-docker/dev-stacks.psd1
  - nornir:nornir-docker/compose.cursor-dev.yaml
  - nornir:nornir-docker/run-cursor-dev.ps1
  - nornir:nornir-docker/cursor-dev-entry.sh
  - nornir:nornir-docker/install-monorepo-editables.sh
  - nornir:nornir-docker/dev/example.cursor-dev.run.env
  - nornir:nornir-docker/dev/example.compose.net-mounts.override.yaml
  - nornir:.devcontainer/devcontainer.json
---

# Start the Nornir programmer shell

Open a Linux container with your Nornir checkout, the test data and a GPU, to run tests or develop Nornir on a
Windows dev box.

The `nornir-dev` stack runs the `cursor-dev` compose service on the `nornir:dev-cursor-base` image (Python 3.14,
CuPy, pytest, no PyQt6). Your checkout is bind-mounted at `/workspace` and installed editable. It is not the build
appliance ([Run the build appliance](run-the-build-appliance.md)).

## 1. Make the settings file

Compose reads only `nornir-docker/.env` in the checkout, so make it a hard link to the settings file in the host
layout. From the Nornir checkout in PowerShell:

```powershell
New-Item -ItemType Directory -Force D:\Docker\Run\nornir-dev
Copy-Item nornir-docker\dev\example.cursor-dev.run.env D:\Docker\Run\nornir-dev\.env
New-Item -ItemType HardLink -Path nornir-docker\.env -Target D:\Docker\Run\nornir-dev\.env
```

A hard link needs both paths on the same drive; otherwise copy the file and keep both copies the same.

## 2. Point it at the test data

In `D:\Docker\Run\nornir-dev\.env`, set `NORNIR_TESTDATA_HOST` to the `nornir-testdata` folder. Keep it on the WSL2
Linux file system for steady speed, and give the UNC path with the exact distro name from `wsl -l -v`:

```text
NORNIR_TESTDATA_HOST=\\wsl.localhost\Ubuntu\home\<you>\nornir-testdata
```

Every other key: [Nornir configuration reference](https://nornir.github.io/deployment/configuration_reference.html).

## 3. Start the shell

```powershell
D:\Docker\stack.ps1 nornir-dev shell
```

This runs `nornir-docker\run-cursor-dev.ps1`. On start the container fetches, initializes missing submodules
(existing ones keep their branches) and installs the Nornir packages editable from `/workspace`.

Inside:

| Path or variable | Value |
|---|---|
| `/workspace` | Your checkout |
| `/nornir-testdata` (`TESTINPUTPATH`) | Test data, read-only |
| `/tmp/nornir-test-output` (`TESTOUTPUTPATH`) | From `NORNIR_TESTOUTPUT_HOST`, default `D:/nornir-test-output` |
| `NORNIR_HEADLESS=1` | No display; Qt and OpenGL tests are skipped |
| `NORNIR_LOG_ROOT` | `/workspace/.nornir-logs` |

Run the headless tests:

```bash
pytest -m "not graphical and not slow and not gpu and not needs_data"
```

## Use it from an editor

- **VS Code or Cursor:** open the checkout and choose **Reopen in Container** (`.devcontainer/devcontainer.json`,
  service `cursor-dev`).
- **PyCharm:** a Docker Compose interpreter on `nornir-docker/compose.cursor-dev.yaml`, service `cursor-dev`, Python
  `/opt/venv/bin/python`, project mapped to `/workspace`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Missing host test data configuration. Do one of: ...` | `nornir-docker/.env` is missing. | Step 1. |
| `NORNIR_TESTDATA_HOST in nornir-docker/.env still looks like the placeholder.` | Step 2 not done. | Step 2. |
| Settings in `Run\nornir-dev\.env` are ignored | `nornir-docker\.env` is a stale copy, not the hard link. | Delete it and repeat step 1. |
| `distro-services/*.sock` errors with a `\\wsl.localhost` path | Wrong distro name or case. | Use the exact name from `wsl -l -v` (or `\\wsl$\...`). |
| `DynamicLibNotFoundError: libnvrtc`, `cudaErrorInsufficientDriver` | The Windows NVIDIA driver is too old for the CuPy wheel, or no GPU is passed through. | Update the driver, or run GPU-free tests. |
| Tracebacks with `D:\...` paths inside Linux | Old `__pycache__` written by Windows Python. | Delete the `__pycache__` folders. |

## Less common

- **A fresh clone instead of your checkout:** `.\nornir-docker\run-cursor-dev.ps1 -Clone` (service
  `cursor-dev-clone`, a Docker volume; `NORNIR_CLONE_BRANCH` picks the branch). Dev Containers:
  `.devcontainer/cursor-dev-clone/devcontainer.json`. Commits made there exist only in the volume, and
  `NORNIR_CLONE_REFRESH=1` deletes them: [Get commits out of a Nornir dev container](get-commits-out-of-a-nornir-dev-container.md).
- **Pull and reset submodules on start:** `NORNIR_SYNC_REMOTE=1` pulls the branch; `NORNIR_SUBMODULE_UPDATE=1` checks
  out the submodule commits the parent records (after a pointer bump).
- **NAS shares in the shell:** copy `nornir-docker/dev/example.compose.net-mounts.override.yaml` to
  `D:\Docker\Run\nornir-net-mounts\compose.net-mounts.override.yaml`; `run-cursor-dev.ps1` adds it. The shares are
  set up as for the appliance ({ref}`appliance-nas-shares`).
- **Raw compose:** `docker compose -f nornir-docker/compose.cursor-dev.yaml run --rm cursor-dev`.
