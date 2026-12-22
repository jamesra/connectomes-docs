---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (e2f431ca0: log() prefix [viking-certs]; the mode= line once at start; per ACME cycle 'certbot certonly (<mode>) for <names> as lineage <name>.', then 'Published ... (notAfter=...)' and one 'Restarting <container> to load the new certificate.' per running container labelled viking.tls-reload=true, or 'Certificate unchanged.'; on a certbot failure 'certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).', publish_lineage still runs; loop: sleep TLS_RENEW_INTERVAL_HOURS (12) after a good cycle, 'Cycle failed; retrying in <TLS_RETRY_MINUTES> minutes.' (10) after a bad one; manual mode polls every TLS_MANUAL_POLL_SECONDS (300) and logs nothing when unchanged; start-up exits with code 2 for TLS_KEY_GID, TLS_CERT_NAME and the pinned cross-certificate)"
  - "Viking:Servers/certbot/docker-compose.yml (e2f431ca0: STACK_LOGS_DIR mounted at /var/log/letsencrypt; TLS_RENEW_INTERVAL_HOURS 12; TLS_MANUAL_POLL_SECONDS 300; certbot state in the named volume letsencrypt)"
  - "Viking:Servers/certbot/Dockerfile (alpine 3.20 certbot; ENTRYPOINT renew-loop.sh)"
  - "Viking:Servers/proxy/docker-compose.yml, Servers/IdentityServer/docker-compose-all.yml, Servers/GrpcAnnotationService/docker-compose.yml, Servers/GrpcSectionCorrectionService/docker-compose.yml, Servers/docs/docker-compose.yml; Sam2Trainer:SegmentationServer/docker-compose.yml (the services labelled viking.tls-reload=true)"
  - "connectomes-deploy:stack.ps1 (logs: compose logs --tail <Tail> [-f], -Tail default 200, --timestamps, -Since/-Until (dfa2e73); console logs saved to Logs/<stack>/ before restart, rebuild and down)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers61-*, removed afterwards): viking-certs built from Viking Servers/certbot at e2f431ca0 against a Pebble test authority, certbot's log folder bind-mounted. Runs: first issue; a second run (the 6-day Pebble certificate was due, so it renewed); a run with the certificate not due; --publish-only; a name added; the authority's address refused (--once and the loop); Pebble without PEBBLE_VA_ALWAYS_VALID for a failed HTTP-01 challenge; manual mode with no files, new files and unchanged files. Each renewer restarted only a throwaway container with its own servers61-* label. The lines below are from those runs with example.org names."
  - "Dev box 2026-12-21, read-only: viking-certs-viking-certs-1 (TLS_MODE dns-cloudflare, names identity.codepharm.net and corrections.codepharm.net, lineage codepharm.net); its log lines and docker ps. The segmentation, section-correction and gallery renewers on the dev box are older per-service containers that print certbot renew's report."
---

(read-viking-certs-renew-log)=

# Read viking-certs' renew log

Read what `viking-certs` printed at each check: whether the certificate was renewed, left alone or failed to renew,
and which services it restarted.

Every Viking client, Identity sign-in and segmentation request uses this one certificate. A renewal that fails
does nothing anyone notices until the certificate expires, and then nobody can connect
([Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md)). A renewal that
works restarts the TLS services, and the Identity restart signs everyone out. The log tells you which of these
happened and when. How the certificate travels to the other hosts: [How one certificate reaches every
host](../explanation/how-one-certificate-reaches-every-host.md).

## Where the log is

| What | Where | Times |
|---|---|---|
| The renewer's own lines, all starting `[viking-certs]`, and certbot's short report | The container's console: `stack.ps1 viking-certs logs` | None on the lines; add `--timestamps` to `docker logs` (UTC). |
| Certbot's full debug log, one file per certbot run | `<root>/Logs/viking-certs/letsencrypt.log` on the host (`STACK_LOGS_DIR`); the runs before it are `letsencrypt.log.1`, `.2`, ... | UTC, on every line. |
| The console log from before a `restart`, `rebuild` or `down` | `<root>/Logs/viking-certs/viking-certs-before-<action>-<time>.log` ([Stack commands](../reference/stack-commands.md)) | As saved. |

On the web host `viking-certs` issues the certificate (`TLS_MODE=letsencrypt`, `acme-eab` or `dns-cloudflare`). On a
compute host it runs in `manual` mode and only watches the files `certs push` copies in.

The dev box runs `viking-certs` in `dns-cloudflare` mode for Identity (`identity.codepharm.net` and
`corrections.codepharm.net`): `docker logs --timestamps viking-certs-viking-certs-1`, certbot's log in
`D:\Docker\Logs\viking-certs\letsencrypt.log`. Its other renewers (`segmentation-certbot-renewer` and the like)
print certbot's own renewal report instead: `Processing /etc/letsencrypt/renewal/<name>.conf`, `Certificate not yet due
for renewal`, `No renewals were attempted.` and `No hooks were run.`. Moving them: [Move a dev box service to
viking-certs](move-a-dev-box-service-to-viking-certs.md).

## 1. Read the last few days

On the web host:

% check: skip runs on the web host
```bash
docker logs --timestamps --since 72h viking-certs-viking-certs-1 2>&1 |
  grep -E '\[viking-certs\]|certbot|Certificate|Renewing|Requesting|Domain:|Type:|Detail:|Error|error'
```

From the dev box:

```powershell
stack.ps1 viking-certs logs -Target web -Since 72h -Tail 100000
```

The renewer checks every 12 hours (`TLS_RENEW_INTERVAL_HOURS`), so 72 hours holds about six checks. Each check starts
with one line:

```text
[viking-certs] certbot certonly (letsencrypt) for identity.<domain>,segmentation.<domain>,... as lineage <domain>.
```

It names the mode and every name the certificate must cover, including the names from `names.d`
([Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md)). The line
`[viking-certs] mode=... cert=... names=... out=... staging=...` appears once, when the container starts.

## 2. Tell the outcome of each check

What follows the `certbot certonly` line says what the check did:

| Outcome | Lines after `certbot certonly` | Next check |
|---|---|---|
| Not due: nothing changed | `Certificate not yet due for renewal; no action taken.` then `[viking-certs] Certificate unchanged.` | 12 hours |
| Renewed | `Renewing an existing certificate for <first name> and <n> more domains`, `Successfully received certificate.`, `This certificate expires on <date>.`, then `[viking-certs] Published <lineage> to /certs/<lineage> (notAfter=<date> GMT).` and the restart lines (step 3) | 12 hours |
| Issued for the first time | `Account registered.`, `Requesting a certificate for ...`, then as Renewed | 12 hours |
| Failed | certbot's error (step 4), then `[viking-certs] certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).` and `[viking-certs] Cycle failed; retrying in 10 minutes.` | 10 minutes |

From the rehearsal, a check that renewed and one that was not due:

% check: skip lines from the renewer's log, not a command
```text
[viking-certs] certbot certonly (letsencrypt) for identity.example.org,segmentation.example.org as lineage example.org.
Saving debug log to /var/log/letsencrypt/letsencrypt.log
Renewing an existing certificate for identity.example.org and segmentation.example.org

Successfully received certificate.
Certificate is saved at: /etc/letsencrypt/live/example.org/fullchain.pem
Key is saved at:         /etc/letsencrypt/live/example.org/privkey.pem
This certificate expires on 2027-03-07.
...
[viking-certs] Published example.org to /certs/example.org (notAfter=Mar  7 14:39:30 2027 GMT).
[viking-certs] Restarting servers61-target to load the new certificate.

[viking-certs] certbot certonly (letsencrypt) for identity.example.org,segmentation.example.org as lineage example.org.
Saving debug log to /var/log/letsencrypt/letsencrypt.log
Certificate not yet due for renewal
...
Certificate not yet due for renewal; no action taken.
...
[viking-certs] Certificate unchanged.
```

- Certbot renews a Let's Encrypt certificate when it has under 30 days left, so most checks are "not due". The
  `notAfter` date on the last `Published` line is the expiry the hosts serve once they have the files.
- Adding a name renews at once, due or not: `Renewing an existing certificate for <first name> and <n>
  more domains` with the new count.
- A failed check prints no `Certificate unchanged.`, but the last good certificate stays published. Only a
  `Published` line changes the files.
- `NEXT STEPS: ... Certbot can automatically renew the certificate in the background ...` and the donation lines are
  certbot's standard text. The renewer is that background renewal; ignore them.
- In `manual` mode (compute host) an unchanged check prints nothing. New files print `[viking-certs] manual mode: new
  PEMs in /certs/<lineage> (notAfter=<date> GMT).` and the restart lines; the check runs every 300 seconds.

## 3. Read the restart lines

After every `Published` (or `manual mode: new PEMs`) line, the renewer restarts each running container on that host
labelled `viking.tls-reload=true`, one line each:

```text
[viking-certs] Restarting <container> to load the new certificate.
```

These are the TLS services that run on that host: the proxy, Identity, the gRPC annotation and section-correction
services, the documentation site and the segmentation servers. Most of them read the certificate only at start, so a
service with no restart line may still send the old certificate.

- **Identity's restart signs everyone out.** A sign-in failure reported within a minute or two of the `Restarting`
  line was the restart. Warn people before a renewal is due: [Tell users before an Identity certificate
  renewal](tell-users-before-an-identity-certificate-renewal.md).
- `[viking-certs] No running container carries viking.tls-reload=true; nothing to restart.`: no TLS service was
  running when the files changed. They read the new files when they start.
- `[viking-certs] No Docker socket at /var/run/docker.sock; restart the TLS services yourself.`: the socket is not
  mounted. Restart each TLS stack (`stack.ps1 <stack> restart`).
- `[viking-certs] Could not restart <container>.`: that restart failed; read that container's log ([Read a
  container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md)).

A renewal on the web host reaches the compute and IIS hosts only through `certs push`: after a `Published` line,
[Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md).

## 4. Find why a check failed

The lines between `certbot certonly` and `certbot failed` give the cause. The full trace is in certbot's own log,
newest run first:

% check: skip runs on the web host
```bash
grep -n ':ERROR:' <root>/Logs/viking-certs/letsencrypt.log
```

Copy the error lines into a ticket, not the whole file: it also names the {term}`ACME` account.

| Lines | Cause | Fix |
|---|---|---|
| `An unexpected error occurred:` `ValueError: Requesting <authority>/dir: Connection refused` | The renewer can't reach the certificate authority: an outbound firewall, DNS inside the container, or a wrong `TLS_ACME_SERVER`. In certbot's log: `Failed to establish a new connection: [Errno 111] Connection refused`. | From the web host, `curl -sI <authority directory URL>`; ask IT about outbound HTTPS. The renewer retries every 10 minutes by itself. |
| `Certbot failed to authenticate some domains (authenticator: webroot).` then `Domain: <name>`, `Type: <type>`, `Detail: <text>` | The authority could not fetch the HTTP-01 challenge file for that name on port 80. `Detail` says why, for example `lookup <name> ... no such host` (no DNS record) or a connection error (port 80 does not reach the proxy). | Check the name's public DNS and that port 80 on the web host reaches `viking-proxy` ([Ports and remote access](../reference/ports-and-remote-access.md)). A new name that fails holds up the whole certificate: remove it from `names.d` until it resolves. |
| `[viking-certs] No certbot lineage at /etc/letsencrypt/live/<lineage>.` after `certbot failed` | The first issuance has never worked, so there is nothing to publish. | Fix the cause above; the next check issues. |
| `[viking-certs] letsencrypt mode, but TLS_ACME_SERVER is set: using <url>, not Let's Encrypt.` | A `TLS_ACME_SERVER` left in `host.env`, often from `acme-eab`. Certificates come from that authority. | Remove it unless you meant it: [Switch the web host between Let's Encrypt and ACME-EAB](switch-the-web-host-between-lets-encrypt-and-acme-eab.md). |
| `[viking-certs] acme-eab needs TLS_ACME_SERVER, TLS_EAB_KID and TLS_EAB_HMAC_KEY (or TLS_EAB_HMAC_KEY_FILE).` | `acme-eab` mode without its account. | The same page. |
| `[viking-certs] Cloudflare credentials file not found at <path>.` | `dns-cloudflare` mode without its token file. | [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md). |
| `[viking-certs] TLS_HOSTNAMES is empty and no VIKING_HOSTNAME_* is set; nothing to request.` | No names to put on the certificate. | Set `VIKING_DOMAIN` (or the names) in `host.env`, then `stack.ps1 viking-certs up`. |
| `[viking-certs] Unsupported TLS_MODE '<mode>'. Use letsencrypt, acme-eab, dns-cloudflare or manual.` | A typo in `TLS_MODE`. | Correct it in `host.env`. |
| `[viking-certs] manual mode: waiting for /certs/<lineage>/fullchain.pem and privkey.pem (stack.ps1 certs manual).` | Manual mode with no files yet (compute host before its first push). | `certs push` from the web host. |
| `[viking-certs] openssl could not write cert.pfx; publishing the PEM files without it.` (or `... (does privkey.pem match fullchain.pem?)` in manual mode) | The `.pfx` for IIS could not be made; in manual mode, usually a key and certificate from different runs. | Push both files from the same renewal again. Until then IIS can't import the new certificate. |
| `[viking-certs] Could not set /certs/<lineage>/privkey.pem to root:<gid> 640.` | The key's group could not be set. | Check `TLS_KEY_GID` in `host.env`. |

The container exits at start, and Docker restarts it again and again, after one of these:
`TLS_KEY_GID '<value>' must be a numeric group id.`, `TLS_CERT_NAME '<value>' must be a plain directory name
(letters, digits, . _ -).` or `Cross-certificate <path> is missing or has SHA-256 '<hash>', not the pinned <hash>.
Refusing to start.` The first two are typos in `host.env`; the last means a damaged image: rebuild it
(`stack.ps1 viking-certs rebuild`).

Lines that are not errors:

- `[viking-certs] TLS_EMAIL is empty; registering without an e-mail address (no expiry notices).`: the authority
  can't warn anyone before expiry. Set `TLS_EMAIL` in `host.env`.
- `[viking-certs] The current certificate is from a staging CA; forcing a production issuance.`: once, after
  `TLS_STAGING` went back to `0`.
- `[viking-certs] Chain ends at <issuer>; appended the cross-certificate <file> for clients without that root.`:
  normal for certificates issued through SSL.com (`acme-eab`); it lets the released Viking client trust the chain.

## Practise it

[Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md), **Practise it
in throwaway containers**, runs the renewer against a test authority. Its `renew` prints every outcome in step 2,
and `renew "$(ip practice-web)"` prints the refused-authority failure.

## Related

- [Check the services each day](check-the-services-each-day.md): the daily look at this log.
- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): from a user's report to a
  log line.
