---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (refresh_hostnames: names.d/*.names read on every cycle, '#' comments, CR stripped, duplicates dropped, a name one label under a listed wildcard left out; certonly --keep-until-expiring --expand; no --reuse-key; restart_labelled; 'certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).'; 'Cycle failed; retrying in <n> minutes.')"
  - "Viking:Servers/certbot/docker-compose.yml (TLS_HOSTNAMES empty = every VIKING_HOSTNAME_*; names.d at /etc/viking-certs/names.d; TLS_RENEW_INTERVAL_HOURS 12)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (Identity carries viking.tls-reload)"
  - "Viking:deploy/stacks.psd1 (viking-certs DataDirs names.d)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (owns names.d/segmentation.names: rewrites it from models.json and restarts viking-certs when it changes)"
  - "connectomes-deploy:stack.ps1 (Invoke-CertsTool: status, push, push -From)"
  - "connectomes-deploy:lib/StackLib.ps1 (Get-CertificateHostnames: TLS_HOSTNAMES or the VIKING_HOSTNAME_* defaults, plus names.d)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Test-CertificateCoversHost: exact name or a one-label wildcard; Test-DockerHostCertificate messages; Send-DockerHostCertificate: scp, then certs install-iis on Windows; on Linux certs reload only when no viking-certs runs there (2024de6))"
  - "Viking:Servers/proxy/docker-compose.yml (bdb2cdb09: viking-proxy carries no viking.tls-reload; templates/identity.conf.template reads ssl_certificate per connection)"
  - "connectomes-deploy:host/example.targets.psd1 (CertPush on the compute and IIS targets)"
  - "connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md (CertiNext acme-eab issues without an HTTP-01 challenge; every public name needs its own DNS record)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only: viking-certs built from Viking Servers/certbot at 51e198392 against a Pebble test CA (validation switched off), restarting only a container with a rehearsal-only label. A name added in names.d was on the next --once certificate although the previous one had 90 days left; each issue had a new private key; a wildcard through the webroot failed with the message below and the old certificate stayed published; removing the file reissued without the name (that certificate was short-lived, so not a clean test of removal). The start line's names= list was checked for comments, CRLF, *.txt files and wildcard collapse in manual mode. certs status coverage messages from lib/DockerHostCerts.ps1 run against the Pebble certificate."
---

(add-a-name-to-the-shared-certificate)=

# Add a name to the shared certificate

Put one more host name on the certificate `viking-certs` keeps for the web host, get it issued, and copy it to the
compute host and the IIS host.

Every service on a `stack.ps1` host serves the same certificate (`<root>/Certs/<TLS_CERT_NAME>/`,
[TLS](../reference/viking/server/deployment/tls.rst)). Viking, the segmentation server and browsers refuse a
connection when the name they asked for is not on it, so a new service name (a volume server, a model, a gallery)
works only once the name is on the certificate the service sends. In the commands, `<root>` is the host's
`NORNIR_DOCKER_USER_ROOT` ([Host layout](../reference/host-layout.md)) and `<domain>` your domain. Routing the name to
its service is a separate step: [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md).

```{warning}
A new certificate has a new private key, and Identity signs tokens with that key. When the certificate changes,
`viking-certs` restarts Identity with every other labelled container, everyone is signed out, and services may refuse
old tokens for up to an hour (`IDX10503`). Keeping the same key would not help: Identity finds its sign-in data
protection keys by the certificate's thumbprint, which changes with every new certificate. Add names at a quiet time and
[tell users first](tell-users-before-an-identity-certificate-renewal.md). A name already covered by a wildcard needs
no new certificate (step 1).
```

## Before you start

1. **Is it already covered?** Look at the names on the current certificate, on the web host:

   ```bash
   openssl x509 -in <root>/Certs/<TLS_CERT_NAME>/fullchain.pem -noout -ext subjectAltName -enddate
   ```

   Then read the name against the list:

   | The certificate has | It covers | It does not cover |
   |---|---|---|
   | `volumes.<domain>` | exactly that name | anything else |
   | `*.<domain>` | one label: `volumes.<domain>`, `annotation.<domain>` | `<domain>` itself; two labels such as `v7.segmentation.<domain>` |
   | `*.segmentation.<domain>` | `v7.segmentation.<domain>` | `segmentation.<domain>` itself |

   Covered: stop here. The service only needs the certificate files and a restart label
   ([Get and renew a certificate for an nginx volume server](get-and-renew-a-certificate-for-an-nginx-volume-server.md), case A).

2. **How is it issued?** Read `TLS_MODE` in `<root>/Run/_host/host.env` on the web host:

   | `TLS_MODE` | Adding a name |
   |---|---|
   | `letsencrypt` (HTTP-01) | Works for a plain name whose DNS points at the web host and whose port 80 reaches `viking-proxy`. Never a wildcard: Let's Encrypt only issues wildcards through a DNS challenge. |
   | `acme-eab` (InCommon through your IT department) | Works for names in the domain your IT department has validated, wildcards included; the authority then asks for no challenge. A name outside that domain needs a challenge, as for `letsencrypt`. |
   | `dns-cloudflare` | Works for any name in the Cloudflare zone, wildcards included. No port has to be open. |
   | `manual` | `names.d` does nothing. Ask the certificate's issuer for a new one with the name, then install it with `stack.ps1 certs manual` ([TLS](../reference/viking/server/deployment/tls.rst), Modes) and go on at step 6. |

3. **DNS.** The name must resolve from the internet before you ask. Each name needs its own record unless your DNS
   has a wildcard record. Check from outside your network's resolver:

   % check: skip needs a public name
   ```bash
   dig +short @8.8.8.8 volumes.<domain>
   ```

   With `letsencrypt`, one name that does not resolve fails the whole order, and the certificate keeps its old names.

## Add the name

Run these on the web host (the host whose `viking-certs` issues, `TLS_MODE` not `manual`).

1. Write the name into a file of your own in `names.d`, one name per line. `#` starts a comment, and only files
   ending in `.names` are read:

   ```bash
   echo 'volumes.<domain>   # nginx volume server, added 2026-12-07' > <root>/Data/viking-certs/names.d/volumes.names
   ```

   Don't edit `segmentation.names`: `stack.ps1 viking-segmentation model` writes it from the model list and would
   remove your line. Don't put the name in `TLS_HOSTNAMES` either: setting that variable replaces the default list
   (every `VIKING_HOSTNAME_*`), so a short list there drops the service names.

   A name one label under a wildcard already in the list is left out of the request, because the wildcard covers it.

2. Check that `stack.ps1` sees the name. This compares the current certificate with every name the host needs:

   ```bash
   stack.ps1 certs status
   ```

   Before the new certificate it reports `[FAIL] certificate does not cover: volumes.<domain> (SAN: ...)`. That is
   expected here.

3. Restart the renewer. It reads `names.d` at every check, but checks only every 12 hours
   (`TLS_RENEW_INTERVAL_HOURS`); a restart checks now:

   ```bash
   stack.ps1 viking-certs restart
   stack.ps1 viking-certs logs -Follow
   ```

   A good run, in order (stop following with Ctrl+C):

   ```text
   [viking-certs] mode=acme-eab cert=<domain> names=...,volumes.<domain> out=/certs/<domain> staging=0
   [viking-certs] certbot certonly (acme-eab) for ...,volumes.<domain> as lineage <domain>.
   Renewing an existing certificate for <domain> and 9 more domains
   Successfully received certificate.
   [viking-certs] Published <domain> to /certs/<domain> (notAfter=...).
   [viking-certs] Restarting <container> to load the new certificate.
   ```

   The `Restarting` lines name every labelled container on the web host, Identity among them. `viking-proxy` is not
   restarted: it reads the new files at the next connection (a proxy created before Viking `bdb2cdb09` still carries
   the label and is listed until `stack.ps1 viking-proxy up` recreates it). If the
   `names=` list in the first line lacks your name, the file name does not end in `.names` or the name is under a
   wildcard already in the list.

4. Check the published certificate:

   ```bash
   stack.ps1 certs status
   ```

   Every line `[OK  ]`, including `certificate covers all <n> hostnames`.

5. Copy it to the other hosts. `certs push` copies `<root>/Certs/<TLS_CERT_NAME>/` over SSH to every target with
   `CertPush = $true` in `targets.psd1` (the compute host and the IIS host in the example). On the IIS host it then
   imports the PFX and rebinds IIS (`certs install-iis`). On a Linux host it leaves the restart to that host's own
   `viking-certs` when one runs, and runs `certs reload` there otherwise:

   ```bash
   stack.ps1 certs push
   ```

   From the dev box instead, fetch it from the web host first: `stack.ps1 certs push -From web`. To push to one
   host only: `stack.ps1 certs push -Target compute`. The compute host's `viking-certs` runs in `manual` mode: the
   push prints `[compute] viking-certs runs there: it restarts the TLS containers itself within its cycle (about 5 min).`,
   and the segmentation servers restart within 5 minutes.

6. Check from outside, the way users reach the name:

   % check: skip needs a public name
   ```bash
   openssl s_client -connect volumes.<domain>:443 -servername volumes.<domain> </dev/null 2>/dev/null |
     openssl x509 -noout -enddate -ext subjectAltName
   ```

   The names include the new one, and the end date matches step 4. A service that still sends the old certificate
   was not restarted: it lacks the `viking.tls-reload=true` label.

## Remove a name

Delete the file (or its line) and restart `viking-certs` as in step 3. The certificate is issued again without the
name, with a new key, so the same sign-out applies. Then push it (step 5).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Client with the currently selected authenticator does not support any combination of challenges that will satisfy the CA.`, then `certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).` | A wildcard with `TLS_MODE=letsencrypt`: the authority wants a DNS challenge, and this mode answers only HTTP challenges. The last good certificate stays published. | Use plain names, or a mode that issues wildcards (`dns-cloudflare`, or `acme-eab` for a validated domain). |
| `Some challenges have failed.` with `no such host`, or a `404` or timeout on `/.well-known/acme-challenge/...` | The name does not resolve to the web host yet, or port 80 does not reach `viking-proxy`. One bad name fails the whole order. | Fix DNS or port 80 first; until then, remove the file and restart. Details: [Get and renew a certificate for an nginx volume server](get-and-renew-a-certificate-for-an-nginx-volume-server.md), Troubleshooting. |
| `[viking-certs] Cycle failed; retrying in 10 minutes.` repeating | Any failed request. The renewer retries every 10 minutes; each failure counts against the authority's failed-validation limit for that name. | Read `<root>/Logs/viking-certs/letsencrypt.log`, fix the cause, then restart. |
| `[FAIL] certificate does not cover: <name> (SAN: ...)` after the restart | The request failed (see the log), the name is in a file not ending in `.names`, or `TLS_MODE` is `manual`. | Check the first log line's `names=` list and `TLS_MODE`. |
| `[viking-certs] Certificate unchanged.` and the name is missing | The name was not in the request: the file was written after the check, or is not read. | Fix the file name, restart again. |
| `certs push: pass -Target <name> or set CertPush = $true on targets in targets.psd1` | No `targets.psd1` on this machine, or no target with `CertPush`. | Add the hosts to `<root>/Run/_host/targets.psd1` (copy `host/example.targets.psd1` in connectomes-deploy). |
| `[compute] could not create .../Certs/<name>` or `[compute] scp failed` | SSH to that host does not work without a password from this machine. | Test `ssh <user>@<host>`; set up the key ([Accounts and tokens](accounts-and-tokens.md)). |
| `[compute] could not set privkey.pem and cert.pfx to group <gid>, mode 640` | `CertKeyGid` is set for the target, and the throwaway container that changes the owner could not run there. | Check Docker on that host; the files are copied, but the segmentation server may not read the key. |
| Users report being signed out, or services log `IDX10503` | The expected effect of a new key. | [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md). |
