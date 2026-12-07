---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (certonly --keep-until-expiring: renews when fewer than 30 days are left; publish_lineage writes .renewed-at and logs 'Published <name> to /certs/<name> (notAfter=...)'; restart_labelled restarts only containers on its own host; manual mode restarts the labelled containers when fullchain.pem or privkey.pem change, polled every TLS_MANUAL_POLL_SECONDS)"
  - "Viking:Servers/certbot/docker-compose.yml (VIKING_HOSTNAME_* defaults: identity, websvc, annotation, corrections, segmentation, segmentationdemo, the galleries; TLS_RENEW_INTERVAL_HOURS 12; TLS_MANUAL_POLL_SECONDS 300)"
  - "Viking:Servers/proxy/templates/stream.conf.template (the bare domain, websvc, annotation, corrections, segmentation and the model names pass through by SNI; Identity is terminated at the proxy)"
  - "Viking:Servers/docs/docker-compose.yml (the documentation site on the bare domain, label viking.tls-reload)"
  - "connectomes-deploy:stack.ps1 (Invoke-CertsTool: status, push, push -From, -Target; remote dispatch of certs status with -Target)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Test-DockerHostCertificate messages and thresholds: WARN under 30 days, FAIL under 14, EXPIRED; INFO 'last installed/renewed'; Send-DockerHostCertificate: scp, then certs install-iis on Windows; on Linux certs reload only when no viking-certs container runs there, else '[<name>] viking-certs runs there: it restarts the TLS containers itself within its cycle (about 5 min).' (2024de6); 'certs <verb> exited <n>' warning)"
  - "Viking:Servers/proxy/docker-compose.yml and templates/identity.conf.template (bdb2cdb09: viking-proxy carries no viking.tls-reload; ssl_certificate is read per connection)"
  - "connectomes-deploy:host/example.targets.psd1 (CertPush on compute and iis, not on web)"
  - "Viking:deploy/Install-IisCertificate.ps1 (called by certs install-iis without -RemoveOld)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers50-*): viking-certs built from Viking Servers/certbot at 6f34eab71 against Pebble with 240-second certificates; a web stand-in (nginx) restarted by the issuing renewer, and a compute stand-in (nginx) with its own viking-certs in manual mode. The step 3 loop, run from a client container, printed the same fingerprint for both names while in sync, and different ones after a renewal without a push; Test-DockerHostCertificate from lib/DockerHostCerts.ps1 on the compute copy; copying the six files (what certs push does) made the manual-mode renewer restart the compute stand-in at its next poll. No live host was touched; the IIS steps were not rehearsed."
---

(check-and-push-the-shared-certificate-after-each-renewal)=

# Check and push the shared certificate after each renewal

After `viking-certs` renews the certificate on the web host, check which certificate each host really sends, and
push it to the hosts that still send the old one.

The web host renews and loads the new certificate by itself. The compute host and the IIS host get it only when
someone runs `stack.ps1 certs push`
([How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md)). Certbot renews
when fewer than 30 days are left, so a host you forget to push to starts sending an **expired** certificate about
30 days after the renewal. Then browsers, scripts and gRPC clients refuse that host: OData, exports and tiles
(IIS host) or segmentation (compute host) stop for everyone
([Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md)).

Steps 1 to 4 are read-only and change nothing. Step 5 changes the other hosts. In the commands, `<root>` is the
host's `NORNIR_DOCKER_USER_ROOT` ([Host layout](../reference/host-layout.md)), `<name>` is `TLS_CERT_NAME` and
`<domain>` your domain.

## When to do it

- After each renewal. With Let's Encrypt (90-day certificates) that is about every 60 days. Step 1 shows the date of
  the last one.
- When the daily check reports a name under 30 days
  ([Check the services each day](check-the-services-each-day.md), step 5).
- After [adding a name to the shared certificate](add-a-name-to-the-shared-certificate.md) or
  [switching the web host's authority](switch-the-web-host-between-lets-encrypt-and-acme-eab.md): both issue a new
  certificate.

## 1. See when the web host last renewed (read-only)

On the web host:

```bash
stack.ps1 certs status
```

Read two lines:

- `cert <name> issued by '...', expires <date> (<n> days)`: `[OK  ]` with 30 days or more.
- `last installed/renewed: <time>`: when `viking-certs` last published a new certificate. If it is newer than your
  last push, go on.

## 2. Note the web host's fingerprint (read-only)

Still on the web host. The first certificate in `fullchain.pem` is the server's own certificate; it is public, and
this prints no key:

% check: skip runs on the web host
```bash
openssl x509 -in <root>/Certs/<name>/fullchain.pem -noout -enddate -fingerprint -sha256
```

It prints two lines, for example:

```text
notAfter=Mar  7 11:12:33 2027 GMT
sha256 Fingerprint=E3:1B:FC:0F:...:06:9C:63
```

The fingerprint names this one certificate: every host that sends the same certificate shows the same fingerprint.
Compare fingerprints rather than dates: two certificates issued minutes apart have expiry dates minutes apart.

(check-and-push-the-shared-certificate-what-each-host-sends)=

## 3. Ask each host what it sends (read-only)

Run this from outside the campus network if you can, because that is the path annotators use. Any machine with
`openssl` works (Linux, macOS, WSL, Git Bash). Put one name per host in `names`, plus each segmentation model name
you serve:

% check: skip needs the live service names
```bash
names="identity.<domain> annotation.<domain> segmentation.<domain> websvc.<domain>"
for n in $names; do
  printf '%-28s ' "$n"
  openssl s_client -connect "$n:443" -servername "$n" -alpn h2,http/1.1 </dev/null 2>/dev/null |
    openssl x509 -noout -enddate -fingerprint -sha256 | tr '\n' ' '
  echo
done
```

`-servername` matters: the web host's proxy picks the service by the name the client asks for, and passes most
names through to the service, which sends its own copy of the certificate. `-alpn h2,http/1.1` lets the gRPC
services (annotation, segmentation) and the web services answer the same command.

Which host sends each name:

| Host | Names it answers | Renewed by |
|---|---|---|
| Web host | `<domain>` (the documentation site), `identity.<domain>`, `annotation.<domain>`, `corrections.<domain>` | `viking-certs` on the web host, at once |
| Compute host | `segmentation.<domain>`, `segmentationdemo.<domain>`, each model name such as `<prefix>.segmentation.<domain>` | `certs push` |
| IIS host | `websvc.<domain>` (WCF annotation, OData, export, tiles) | `certs push` |

The galleries and the dev box's Identity use other certificates with their own renewers
([Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md)); leave them out
here.

## 4. Read the result (read-only)

Compare each line with step 2:

| What you see | Meaning | Next |
|---|---|---|
| Every line has the web host's fingerprint | Every host sends the new certificate. | Done. Skip step 5. |
| A compute or IIS name has an older date and another fingerprint | That host was not pushed to since the renewal. | Step 5 for that host. |
| A web host name has another fingerprint | A web host service was not restarted after the renewal. | [Troubleshooting](#check-and-push-the-shared-certificate-troubleshooting). |
| Same fingerprint, but the date is under 30 days | The web host's renewal is failing: every host sends the old certificate. | Read `stack.ps1 viking-certs logs`; [Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md), Troubleshooting, lists the renewer's messages. |
| A line with no date | No TLS answer: the name doesn't resolve, the service is down, or a firewall is in the way. | Check the service first ([Troubleshoot the server hosts](troubleshoot-server-hosts.md)). |

To see the copy of the files a host has, rather than what it sends, run `stack.ps1 certs status -Target compute` (or
`-Target iis`) from the machine with `targets.psd1`. On the IIS host that is only the copied files: IIS sends the
certificate in its own store, so step 3 is the check that counts.

## 5. Push to the hosts that differ (changes those hosts)

Pushing changes no certificate on the web host and does not restart Identity, so nobody is signed out. The
segmentation servers restart (a few seconds; a request in flight fails), and IIS is rebound to the new certificate.

1. Push. On the web host, to every host with `CertPush = $true` in `targets.psd1`:

   ```bash
   stack.ps1 certs push
   ```

   From the dev box, fetch it from the web host first: `stack.ps1 certs push -From web`. To push to one host only,
   add `-Target compute` or `-Target iis`. Each host prints `[<host>] scp <name> -> <root>/Certs/<name>`; a
   `WARNING: [<host>] certs <verb> exited <n>` line means the copy worked but the restart or the IIS import did not.
   A Linux host whose own `viking-certs` runs prints
   `[<host>] viking-certs runs there: it restarts the TLS containers itself within its cycle (about 5 min).` instead
   of restarting them: the push leaves the restart to that renewer.

2. On the IIS host, finish by hand. `certs push` runs `certs install-iis`, which imports the new certificate but
   leaves the old one in the store. Follow
   [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 2 to 4: remove the old
   certificate with `Deploy-VikingIis.ps1 -Action Certificate`, and change the serial number if the annotation
   server finds its certificate by serial.

3. If the IIS annotation service signs people in through the web host's Identity, recycle its application pool.
   The renewal changed that Identity's signing key, and the service reads Identity's key list at most every 12 hours
   ([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md)).

4. After 5 minutes, run step 3 again. Every name has the web host's fingerprint. The compute host's own
   `viking-certs` (manual mode) notices the new files at its next poll and restarts the segmentation servers then.

5. Open a volume in Viking and segment one cell; that uses the IIS host and the compute host together
   ([Check the services each day](check-the-services-each-day.md), step 4).

(check-and-push-the-shared-certificate-troubleshooting)=

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `certs push: pass -Target <name> or set CertPush = $true on targets in targets.psd1` | No `targets.psd1` on this machine, or no target with `CertPush`. | Add the hosts to `<root>/Run/_host/targets.psd1` (from `host/example.targets.psd1` in connectomes-deploy), or pass `-Target`. |
| `certs push -From: unknown target 'web'` | `targets.psd1` on the dev box has no `web` entry. | Add it, as in the example file. |
| `[web] could not fetch <root>/Certs/<name>/privkey.pem` | The account that fetches can't read the key: `TLS_KEY_GID` is set on the web host and the account is not in that group. | Run the push on the web host instead, or add the account to that group. |
| `[compute] scp failed` or `[compute] could not create .../Certs/<name>` | SSH from this machine to that host asks for a password or fails. | Test `ssh <user>@<host>`; set up the key ([Accounts and tokens](accounts-and-tokens.md)). |
| `Permission denied` from scp for `cert.pfx` (or `privkey.pem`), then `[compute] scp failed`; no `certs reload` follows | Before connectomes-deploy e5b5d73: the compute host's `viking-certs` (root) rewrote `cert.pfx` (and, with `TLS_KEY_GID`, `privkey.pem`) as root-owned files, which the deploy user's next scp couldn't overwrite. Fixed in e5b5d73: the push stages the files and a root container moves them into place, `privkey.pem` and `fullchain.pem` last. | Update connectomes-deploy on the machine you push from, then push again. |
| A web host name sends an older fingerprint than the file | That service lacks the `viking.tls-reload=true` label, or was stopped when `viking-certs` restarted the others. (`viking-proxy` needs no label: it reads the files at each new connection.) | `stack.ps1 certs reload` on the web host restarts every labelled container; this restarts Identity too, so everyone is signed out. |
| A compute name still sends the old fingerprint after the push | The segmentation server was not restarted. | Wait 5 minutes for the compute host's `viking-certs`, or run `stack.ps1 certs reload -Target compute`. |
| `websvc.<domain>` still sends the old fingerprint after the push | IIS was not rebound: the IIS import failed, or the https binding points elsewhere. | [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 1 and 3. |
| HTTP 500 on every `Service.svc` after the push, `Found multiple X.509 certificates` | The old certificate is still in the IIS store. | Step 5.2. |

## Related pages

- [Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md)
- [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md)
- [Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md)
