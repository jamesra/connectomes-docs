---
page-kind: how-to
sources:
  - connectomes-deploy:.cursor/skills/operate-build-host/SKILL.md
  - connectomes-deploy:.cursor/skills/deploy-compute-host/SKILL.md
  - connectomes-deploy:stack.ps1
  - nornir:nornir-docker/mount-network-shares.sh
  - nornir:nornir-docker/prod-entry.sh
  - nornir:nornir-docker/prod/Dockerfile
  - nornir:nornir-docker/start-nornir-build.ps1
  - nornir:nornir-docker/dev/example.nas-mounts.tsv
---

# Change a NAS address or SMB encryption on a build host

When the lab storage gets a new address, or SMB encryption is turned on or off, change the {term}`build host`'s share list to
match and prove that large files read correctly again.

Nornir reads every section's tiles from the NAS and writes the mosaics and registrations back to it. A share that is
mounted wrong does not always fail loudly: it can list folders and still drop large reads. So a change ends with a
large read, not a listing.

A build host has two separate lists of shares. Change both:

| List | Used by | Read when |
|---|---|---|
| `<root>/Run/nornir-net-mounts/net-mounts/nas-mounts.tsv` | The `nornir-build` container, which mounts its shares itself | Only when the container starts |
| `/etc/fstab` on the host | Shares the host mounts for itself, if any | At boot, or `sudo mount` |

`<root>` is `/srv/docker` on Ubuntu. The tsv's columns are in
[Run the build appliance](run-the-build-appliance.md) (step 2). Commands run on the dev box in PowerShell 7 unless a
step says "on the host".

## 1. Wait for an idle point

Step 4 replaces the `nornir-build` container, which stops every build running in it. Check what runs and ask its
owners to stop at the end of a stage, as in [Patch a host](patch-a-host.md), step 2.

## 2. Check the new address from the host

On the host, for the NAS's new address or name:

```bash
timeout 4 bash -c '</dev/tcp/<nas server>/445' && echo open
```

No `open`: the host cannot reach the NAS on SMB. Ask the storage or network administrator before changing anything.
Addresses that are private to another network (for example a workstation's own `192.168.x.x` LAN) are not routable
from a build host; a share there cannot be mounted on the build host at all.

## 3. Edit both lists

1. On the host, in `<root>/Run/nornir-net-mounts/net-mounts/nas-mounts.tsv`, change the `source` column
   (`//<nas server>/<share>/<folder>`) of each row on that NAS. Keep the tabs between columns.
2. Match the `seal` option to the NAS in the `options` column:

   | NAS setting | `options` |
   |---|---|
   | SMB encryption required or on | add `seal` |
   | SMB encryption off | remove `seal`; with it the mount fails with `mount error(95): Operation not supported` |

3. If `/etc/fstab` on the host has a line for the same share, change it the same way, then (on the host, with
   `sudo` rights):

   ```bash
   sudo systemctl daemon-reload
   sudo umount <mount point>
   sudo mount <mount point>
   findmnt -t cifs
   ```

   `findmnt` lists the share with its new source.

## 4. Start the container on the new list

```powershell
stack.ps1 nornir-build rebuild -Target compute
stack.ps1 nornir-build logs -Target compute -Tail 100
```

`rebuild` removes the container and starts a new one, which mounts every row of the tsv and gets a new, empty
`/workspace` ([Run the build appliance](run-the-build-appliance.md), steps 3 and 4). Normal log lines, one per row:
`mount-network-shares: mount -t cifs //<nas server>/... /<target>`, then the share's `findmnt` line. Nothing should say
`OFFLINE` or `FAILED`.

If a share comes up empty or offline right after the rebuild, list it once more; if it is still empty, `rebuild`
once more before you look further.

## 5. Prove a large read

A listing is not enough: campus packet inspection has dropped large unencrypted SMB reads while small ones worked.
Read one file larger than 1 GB from each changed share, inside the container. On the host:

```bash
docker exec nornir-build bash -c 'ls -lS /storage4/<volume>/TEM/<section> | head -n 3'
docker exec nornir-build bash -c 'dd if=/storage4/<volume>/<a file over 1 GB> of=/dev/null bs=4M status=progress'
```

Normal: `dd` ends with the full size copied (`<n> bytes (<size>) copied, <s> s, <rate>`). A read that stalls, or stops
with `Input/output error`, means the network still drops large transfers: send the address, the time and the share
to the network administrator, and do not start builds on that share.

Find large files by listing known folders (`ls -lS`), never with `find` across a whole volume: on CIFS each file's
details are a network round trip, and a full walk takes hours.

## 6. Tell the build owners

Tell the owners from step 1 that the shares are back. They resume their builds
([Run the TEM scripts](run-the-tem-scripts.md)).

## Troubleshooting

All lines below are from `stack.ps1 nornir-build logs -Target compute`.

| Message | Cause | Fix |
|---|---|---|
| `mount error(95): Operation not supported`, then `mount-network-shares: FAILED mounting //...` | `seal` is set but SMB encryption is off on the NAS. | Remove `seal` from that row (step 3), then `rebuild`. |
| `mount-network-shares: server for //... is not answering (5s TCP check)` | The host cannot reach the new address on port 445. | Step 2; fix the address or the network, then `rebuild`. |
| `mount-network-shares: /<target> is OFFLINE; an empty read-only tmpfs is mounted there, ...` | The row failed for one of the reasons in this table; builds that use it fail with `Read-only file system`. | Fix the row, then `rebuild`. |
| `mount error(13): Permission denied` | The NAS account's login or rights changed with the move. | Check the `.cred` file the row names ([Run the build appliance](run-the-build-appliance.md), step 2). |
| `mount-network-shares: <target> is required (x-required / NORNIR_NET_MOUNTS_STRICT); stopping` | A row marked `x-required` could not mount, so the container stopped. | As for the other rows, then `rebuild`. |
| `dd` stalls or ends in `Input/output error` | Large SMB reads are dropped on the way. | Step 5. |

More: [Troubleshoot the server hosts](troubleshoot-server-hosts.md).
