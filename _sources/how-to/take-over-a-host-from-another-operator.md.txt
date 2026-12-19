---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at 11d4f90 (Show-List: ThisHost column, 'host.env: present|MISSING'; Show-Targets: 'No targets file at <path>'; Invoke-OnTargets: 'Unknown target' and 'No targets defined' messages; the '-Root and -Target together' refusal; Invoke-Doctor: configuration complete, the viking-proxy WEBSVC/DEFAULT loop warning; certs status runs on the target)"
  - "connectomes-deploy:stack.ps1 at ed29d0e (Invoke-Doctor: the two segmentation-port firewall warnings)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at 11d4f90 (Test-DockerHostCertificate: the cert line, FAIL under 14 days and when expired, WARN under 30, the intermediate-certificate warning, the privkey.pem readability warning, 'last installed/renewed')"
  - "connectomes-deploy:lib/StackLib.ps1 at 11d4f90 (Test-StackRequired: '<KEY> is empty or a placeholder (...)'; a placeholder is empty or REPLACE_ME / REPLACE_WITH_...)"
  - "connectomes-deploy:bootstrap-ubuntu.sh at 11d4f90 (the deploy user joins the docker group; ufw allows OpenSSH; --harden-ssh writes PasswordAuthentication no, KbdInteractiveAuthentication no, PermitRootLogin no only when authorized_keys is not empty)"
  - "connectomes-deploy:host/example.host.secrets.env and host/example.targets.psd1 at 11d4f90 (GITHUB_TOKEN is a personal access token; docker login ghcr.io -u <github-user>; Ssh, Stacks, CertPush)"
  - "Viking:Servers/proxy/docker-compose.yml at f73d7ea3a (VIKING_IIS_HOST and VIKING_UPSTREAM_WEBSVC/DEFAULT default to host.docker.internal:443)"
  - "Written from the code at the commits above; every command on this page reads only. No host, target file, container, certificate or account was changed for this page."
---

# Take over a host from another operator

A read-only audit for the first days you run hosts someone else set up: which stacks run compared with the host's
list, which settings and secrets are present (by name only), certificates and their expiry, backups, open ports and
who can log in. Then what to fix first.

Every command here only reads. None prints a secret's value; don't add one that does. Record what you find in a
handover note (names, dates, counts of keys, never values), and keep it with your other operator notes. Run the audit
while the previous operator can still answer questions.

Placeholders: `<host>` is a target key in the dev box's `Run/_host/targets.psd1` (for example `web` or `compute`),
`<host name>` its LAN name. Commands marked "on the host" run there over SSH as the deploy account; the rest run on
the dev box in PowerShell 7.

## Before you start

1. **Your own access.** The previous operator adds your public key to the deploy account of each host
   ([Ports and remote access](../reference/ports-and-remote-access.md), SSH access). Never share one private key.
2. **Your own dev box.** Set it up ([Set up the server hosts](set-up-server-hosts.md), step 3), and copy the
   previous operator's `Run/_host/targets.psd1` into it: it holds names and paths, no secrets. Then:

   ```powershell
   stack.ps1 targets
   ```

   Every host they ran must be a row.
3. **Ask the previous operator** for what no command shows:
   - where the host archives and the database backups are kept, and the date of the last ones;
   - who owns the SQL Server, the NAS, the DNS records and the firewalls;
   - whose GitHub account each host's `GITHUB_TOKEN` belongs to, and whose account the DNS provider token for
     certificate renewal is on;
   - anything they run by hand outside `stack.ps1`, and any open incident or planned change.

## 1. Stacks compared with the host list

For each target:

```powershell
stack.ps1 list -Target <host>
stack.ps1 all status -Target <host>
```

- `list` marks the stacks in the host's own `NORNIR_DOCKER_HOST_STACKS` with `ThisHost` `yes`, and ends with
  `host.env: present`. They must match the `Stacks` column of `stack.ps1 targets` for that host.
- `all status` shows each of those stacks' containers. Every one must be `Up`, and `(healthy)` where it has a health
  check.

Containers that run outside the list (a legacy deploy, a test, something started by hand):
[Find containers a host runs outside its stacks](find-containers-a-host-runs-outside-its-stacks.md).

| Finding | Means |
|---|---|
| A stack in `targets.psd1` but not `ThisHost` `yes` | `-Images` sends its images to the host, but `all` on the host doesn't start it. One list is out of date. |
| A stack `ThisHost` `yes` with no running container | Down, or never started there. Ask before starting it. |
| A container in no stack | See the page above; don't stop it before its owner answers. |

## 2. Settings and secrets, by name

1. **Required keys.** The doctor checks every key a stack needs:

   ```powershell
   stack.ps1 doctor -Target <host>
   ```

   Each stack shows `[<stack>] configuration complete`, or one `[FAIL]` line per key:
   `[<stack>] <KEY> is empty or a placeholder (Run/<stack>/<stack>.run.env, its secrets/secrets.env, or host.env)`.
   Every other line: [Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md).
2. **Which keys each file sets** (names only), on the host:

   ```bash
   sudo grep -oE '^[A-Za-z_][A-Za-z0-9_]*=' -r /srv/docker/Run --include='*.env' | sort
   ```

   Keep the list in your note. A later audit compares against it.
3. **Keys still empty or a placeholder**, also those no stack requires (names only), on the host:

   ```bash
   sudo grep -rnE '^[A-Za-z_][A-Za-z0-9_]*=(.*REPLACE_(ME|WITH).*)?$' /srv/docker/Run --include='*.env' | cut -d= -f1
   ```

4. **File modes.** Every file under a `secrets` folder must be `600` ([Host layout](../reference/host-layout.md),
   Permissions). This lists any that aren't, on the host:

   ```bash
   sudo find /srv/docker/Run -path '*secrets*' -type f ! -perm 600 -ls
   ```

Where a key's value comes from when it is in several files:
[Find where a stack's setting or secret is set](find-where-a-stacks-setting-or-secret-is-set.md).

## 3. Certificates and their expiry

1. **The files on each Linux host:**

   ```powershell
   stack.ps1 certs status -Target <host>
   ```

   | Line | Means |
   |---|---|
   | `[OK  ] cert <name> issued by '...', expires <date> (<n> days)` | 30 days or more left. |
   | `[WARN] cert <name> ...` | Under 30 days. |
   | `[FAIL] cert <name> ... - renew now` / `... - EXPIRED` | Under 14 days, or expired. Fix first (below). |
   | `[FAIL] no certificate at <path> (stack.ps1 certs letsencrypt \| acme-eab \| manual)` | Nothing installed on that host. |
   | `[WARN] fullchain.pem has no intermediate certificates; some clients (gRPC, Viking desktop) will reject it` | Viking may refuse the connection. |
   | `[WARN] privkey.pem is not readable by this user (group-restricted, TLS_KEY_GID); ...` | Normal for the deploy account. |
   | `[INFO] last installed/renewed: <time>` | When the files last changed. |

2. **How the web host renews**, on the web host (a mode, not a secret):

   ```bash
   grep -E '^TLS_MODE=' /srv/docker/Run/_host/host.env
   ```

   Then read the renewer's last checks: [Read viking-certs' renew log](read-viking-certs-renew-log.md).
3. **What each public name serves**, from outside, and the copies the files above don't show (the IIS host's
   store, the galleries, Identity): [Check the services each day](check-the-services-each-day.md), step 5.

## 4. Backups

1. **Host archives.** Find the newest archive of each host where the previous operator keeps them, and note its date
   ([Back up the server data](back-up-the-server-data.md) lists what each must hold).
2. **Scheduled jobs** on the host, which show whether anything backs up by itself:

   ```bash
   systemctl list-timers --all --no-pager
   crontab -l
   sudo crontab -l
   ```

3. **Databases.** Ask the SQL Server owner for the date of the last full and log backup of each annotation database
   and both Identity databases ([Back up the annotation transaction log](back-up-the-annotation-transaction-log.md)).
4. **A restore.** Ask when a restore was last tested. Never: plan one ([Test a restore](test-a-restore.md)).

## 5. Open ports

On the host:

```bash
sudo ss -tlnp
docker ps --format 'table {{.Names}}\t{{.Ports}}'
```

Compare each listening port with [Ports and remote access](../reference/ports-and-remote-access.md), "Every port":
the port, and whether it is bound to `127.0.0.1` or to all addresses (`0.0.0.0`). Ports Docker publishes are not
filtered by the host's ufw, so a port another host reaches is limited only by the host's port filter or the network
firewall. On a compute host, the doctor (step 2) checks the segmentation ports. It must show neither of:

- `[WARN] segmentation ports <ports> are published on all addresses and DOCKER-USER has no rule for them`
- `[WARN] segmentation ports <ports> are published on all addresses; could not read DOCKER-USER (needs sudo): confirm they are filtered`

| Finding | Means |
|---|---|
| A port bound to all addresses that the table lists as `127.0.0.1` | A run env widened it. Note the key. |
| A port the table doesn't list | A stack or container outside the deployment; see step 1. |
| Either doctor warning above | The filter is missing, or the deploy account can't read it. Ask the server owner for the rules, and ask IT what the network firewall allows. |

## 6. Who can log in

On each Ubuntu host:

1. **Accounts with keys,** and each key's fingerprint and comment:

   ```bash
   sudo ls /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys
   sudo ssh-keygen -lf /home/deploy/.ssh/authorized_keys
   ```

   Run the second line for each file the first finds. Every key must belong to a person you can name.
2. **Who has root or Docker.** Members of `docker` can control every container and so the host:

   ```bash
   getent group sudo docker
   ```

3. **Password login:**

   ```bash
   sudo sshd -T | grep -E '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin) '
   ```

   After `bootstrap-ubuntu.sh --harden-ssh` all three read `no`.
4. **Recent logins:**

   ```bash
   last -a -n 20
   ```

On the IIS host, in PowerShell 7:

```powershell
Get-LocalGroupMember Administrators
Get-Content C:\ProgramData\ssh\administrators_authorized_keys | ForEach-Object { ($_ -split ' ')[-1] }
```

The second line prints each key's comment, not the key.

Outside the hosts, also list who holds a copy of `targets.psd1` with a key that works: each such dev box can run
`stack.ps1` on every host.

## What to fix first

In this order. Each fix changes something: plan it ([Plan a maintenance window](plan-a-maintenance-window.md)) when
it restarts a service.

| Order | Finding | Fix |
|---|---|---|
| 1 | A certificate `[FAIL]`, or a name that serves an expired one | [Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md); a host that differs from the web host: [Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md) |
| 2 | No host archive or database backup in the last week, or no tested restore | Take the backups now ([Back up the server data](back-up-the-server-data.md)), then [Test a restore](test-a-restore.md) |
| 3 | A key nobody can name, password login on, or tokens on the previous operator's own accounts | Remove unknown keys after your own login works; `--harden-ssh` ([Ports and remote access](../reference/ports-and-remote-access.md), SSH access); new tokens on your accounts: `GITHUB_TOKEN` ([Set up accounts and tokens](accounts-and-tokens.md)), the DNS token ([Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md)). Remove the previous operator's keys on the day agreed with them. |
| 4 | A port open beyond the table, or a doctor firewall warning | Bind it to `127.0.0.1` in its run env, or re-create the host's port filter (ask the server owner for the rules); then run `stack.ps1 doctor -Target <host>` and check it has no firewall warning |
| 5 | Stack lists that differ, or containers outside the stacks | [Find containers a host runs outside its stacks](find-containers-a-host-runs-outside-its-stacks.md) |
| 6 | Empty or placeholder keys, secret files not `600` | Fill in the key ([Find where a stack's setting or secret is set](find-where-a-stacks-setting-or-secret-is-set.md)); `chmod 600` the file |

A secret the previous operator could read stays valid after they leave. Replace the ones they kept a copy of
([Rotate a secret](rotate-a-secret.md)), at a time you announce: until every copy of a client secret matches,
Identity refuses the service whose copy differs.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `No targets file at <path>` from `stack.ps1 targets` | Your dev box has no `targets.psd1`. | "Before you start", item 2. |
| `Unknown target '<host>'. Known: ...` | No entry with that key in your `targets.psd1`. | Use a key from the list, or copy the entry from the previous operator's file. |
| An SSH password prompt, or `Permission denied (publickey)` | Your key is not in the host's `authorized_keys`. | "Before you start", item 1. |
| `-Root and -Target together: ...` | `-Root` names a layout on the dev box; `-Target` reads the host's own. | Drop `-Root`. |
| `[WARN] [viking-proxy] neither VIKING_IIS_HOST nor VIKING_UPSTREAM_<WEBSVC\|DEFAULT> is set: ...` | The web host's proxy has no IIS host, so `websvc` and the default route loop back to the proxy. | Note it; fix through [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md). |
