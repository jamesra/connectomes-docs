---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (certonly --keep-until-expiring renews an expired lineage like any due one; on a failed certbot run it logs 'certbot failed; details in ...', republishes the last lineage, restarts nothing when it is unchanged, and the loop logs 'Cycle failed; retrying in <n> minutes.'; restart_labelled after a new certificate; manual mode restarts the labelled containers when fullchain.pem or privkey.pem change)"
  - "Viking:Servers/certbot/docker-compose.yml (TLS_RENEW_INTERVAL_HOURS 12, TLS_MANUAL_POLL_SECONDS 300, TLS_RETRY_MINUTES)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (Identity carries viking.tls-reload)"
  - "connectomes-deploy:stack.ps1 (certs status, push, push -From, reload, -Target)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Test-DockerHostCertificate: '... - EXPIRED', '... - renew now'; Send-DockerHostCertificate)"
  - "Viking:deploy/Install-IisCertificate.ps1"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers50-*): viking-certs built from Viking Servers/certbot at 6f34eab71 against Pebble with 240-second certificates; a web stand-in (nginx) restarted by the issuing renewer; a compute stand-in (nginx) with its own viking-certs in manual mode (poll 20 s). Results: a renewal on the web host without a push left the compute stand-in sending the old certificate until it expired; openssl and curl messages below came from that state; copying the six files did not change what nginx sent until the manual-mode renewer restarted it at its next poll; with the authority unreachable, the issuing renewer failed, kept the expired certificate published and restarted nothing; once the authority was reachable it issued, published and restarted the web stand-in, and a push fixed the compute stand-in. The 'Practise it' blocks were then run as written in WSL Ubuntu (Linux file permissions): a plain cp over the compute copy failed on the root-owned cert.pfx the manual-mode renewer had written, hence --remove-destination and the troubleshooting row on the push page. The IIS steps and the Identity sign-out were not rehearsed (no IIS or Identity in the rehearsal); they follow the pages linked."
---

(recover-from-an-expired-certificate-on-one-host)=

# Recover from an expired certificate on one host

Find which host sends an expired certificate, put the current one on it in the right order, and tell people what
happened.

All the `stack.ps1` hosts send one shared certificate, but only the web host renews it
([How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md)). So two things
can go wrong:

- **One host expired (usual).** The web host renewed, but nobody pushed the new certificate to the compute host or
  the IIS host. Their old copy expires about 30 days after the renewal. A push fixes it, and nobody is signed out.
- **The web host expired.** Its renewals have failed for 30 days. Then every host sends the expired certificate,
  because the push had nothing newer to send. Fix the renewal first; the new certificate signs out everyone signed
  in through the web host's Identity (the working Identity on the dev box has its own certificate).

In the commands, `<root>` is the host's `NORNIR_DOCKER_USER_ROOT` ([Host layout](../reference/host-layout.md)),
`<name>` is `TLS_CERT_NAME` and `<domain>` your domain.

## What people see

Browsers, scripts and gRPC clients check the certificate's dates on every new connection, so an expired certificate
stops every service on that host for everyone who reaches it. Nothing is lost on the server: annotations,
volumes and accounts are untouched.

| Expired on | Stops | What a browser or script shows |
|---|---|---|
| Web host | Sign-in to Identity and the management site, the gRPC annotation and correction services, the documentation site | Browser: "Your connection is not private" with `NET::ERR_CERT_DATE_INVALID`; curl: `SSL certificate problem: certificate has expired` |
| Compute host | Segmentation from Viking, and the segmentation demo page | gRPC clients refuse the connection; OpenSSL: `verify error:num=10:certificate has expired` (step 1) |
| IIS host | Volume pages on `websvc.<domain>`: OData, the Export Portal and export URLs, the tile URLs, the WCF annotation service | The same browser and curl messages, for `websvc.<domain>` only |

What the Viking client shows was not tested; ask an annotator for the exact message and add it here.

(recover-from-an-expired-certificate-the-order)=

## The order

```{mermaid}
flowchart TB
    accTitle: Order of recovery from an expired certificate
    accDescr: Find which names send an expired certificate. If the web host's own file is current, push it to the host that expired. If the web host's file is expired, fix its renewal first, which signs out the web host's Identity users, then push. Check from outside and tell people.
    find["Find the expired<br/>names"] --> web{"Web host's<br/>file current?"}
    web -->|"yes"| push["Push to<br/>that host"]
    web -->|"no"| fix["Fix renewal<br/>(sign-out)"]
    fix --> push
    push --> check["Check from<br/>outside"]
    check --> tell["Tell people"]
```

1. Find which names send an expired certificate (step 1).
2. Check the web host's own file (step 2).
3. Only when that file is expired too: fix the web host's renewal (step 3).
4. Push to each host that sends an older certificate than the web host (step 4).
5. Check from outside, then tell people (steps 5 and 6).

## 1. Find which names send an expired certificate (read-only)

Run step 3 of [Check and push the shared certificate](check-and-push-the-shared-certificate-after-each-renewal.md#check-and-push-the-shared-certificate-what-each-host-sends)
from outside the campus network. Its table says which host answers each name. To have OpenSSL say why a name fails,
check it against the trusted roots:

% check: skip needs the live service names
```bash
n=websvc.<domain>
openssl s_client -connect "$n:443" -servername "$n" -verify_return_error </dev/null 2>&1 | grep -E 'verify error|Verify return code'
```

An expired certificate prints `verify error:num=10:certificate has expired`. A current one prints
`Verify return code: 0 (ok)`.

Post a short notice now ([Tell users about a change](tell-users-about-a-change.md)): what is down, and that nothing
is lost.

## 2. Check the web host's file (read-only)

On the web host:

```bash
stack.ps1 certs status
```

| `cert <name> ...` line | Meaning | Next |
|---|---|---|
| `[OK  ]` (30 days or more) | The web host is current; only the other host's copy is old. | Step 4. Nobody is signed out. |
| `[WARN]` (under 30 days) or `[FAIL] ... - renew now` (under 14) | The web host's renewal is failing, but its certificate still works. | Step 3 soon; the other hosts expire on the same day as the web host. |
| `[FAIL] ... - EXPIRED` | The web host's renewal has failed for 30 days. | Step 3 now. |

## 3. Fix the web host's renewal (only when its file is expired or failing)

This step issues a new certificate with a new key. `viking-certs` then restarts every labelled container on the web
host, Identity among them, and **everyone signed in through the web host's Identity is signed out**
([Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md) says why).
The working Identity on the dev box signs with its own certificate; its users stay signed in.
While the certificate is expired nobody can sign in anyway, so don't wait for a quiet hour.

1. Read why the renewal fails:

   ```bash
   stack.ps1 viking-certs logs
   ```

   A failed check ends in `[viking-certs] certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).`
   and `[viking-certs] Cycle failed; retrying in <n> minutes.`. The lines above it name the cause. Certbot's own log
   is `<root>/Logs/viking-certs/letsencrypt.log`.

2. Fix the cause. The usual ones:
   - DNS or port 80 for `TLS_MODE=letsencrypt`:
     [Get and renew a certificate for an nginx volume server](get-and-renew-a-certificate-for-an-nginx-volume-server.md),
     Troubleshooting.
   - A name that can't be issued:
     [Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md), Troubleshooting.
   - The authority's account or EAB key:
     [Switch the web host between Let's Encrypt and ACME-EAB](switch-the-web-host-between-lets-encrypt-and-acme-eab.md),
     Troubleshooting, and
     [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md).

3. Run a check now instead of waiting up to 10 minutes for the next retry:

   ```bash
   stack.ps1 viking-certs restart
   stack.ps1 viking-certs logs -Follow
   ```

   A good run ends in `[viking-certs] Published <name> to /certs/<name> (notAfter=...).` and one
   `[viking-certs] Restarting <container> to load the new certificate.` line per labelled container. An expired
   certificate counts as due, so no force option is needed. Stop following with Ctrl+C.

4. `stack.ps1 certs status` shows `[OK  ]`.

## 4. Push to the host that expired

Run step 5 of [Check and push the shared certificate](check-and-push-the-shared-certificate-after-each-renewal.md),
for that host only:

```bash
stack.ps1 certs push -Target compute
```

or `-Target iis`, or `stack.ps1 certs push -From web -Target compute` from the dev box. A push copies the files, and
the services on that host restart; it does not touch Identity, so it signs nobody out.

- **Compute host:** the compute host's own `viking-certs` (manual mode) sees the new files within 5 minutes and
  restarts the segmentation servers; the push prints `[compute] viking-certs runs there: it restarts the TLS
  containers itself within its cycle (about 5 min).` When no `viking-certs` runs there, the push restarts them
  itself (`certs reload`). A server reads the certificate only when it starts.
- **IIS host:** the push imports the certificate and rebinds IIS, but leaves the expired one in the store. Finish with
  [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 2 to 4.
- **After step 3:** push to both hosts, and recycle the IIS annotation service's pool if it uses the web host's
  Identity: it keeps Identity's old key list for up to 12 hours.

## 5. Check from outside (read-only)

1. Step 1 again: every name prints `Verify return code: 0 (ok)` and the web host's fingerprint.
2. Open a volume in Viking and segment one cell ([Check the services each day](check-the-services-each-day.md),
   step 4).

## 6. Tell people

Post in the same thread ([Tell users about a change](tell-users-about-a-change.md)):

% check: skip message text, not a command
```text
Fixed: <service> works again since <time> <time zone>. Nothing was lost.
```

After step 3, if people sign in through the web host's Identity, add: "Everyone was signed out. Close and reopen
Viking and sign in again; sign in again on any web page that asks." For about an hour after it, services that trust
that Identity may refuse tokens signed with the old key (`IDX10503`); signing in again fixes that
([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md)).

Then make sure it doesn't happen again: push after each renewal
([Check and push the shared certificate](check-and-push-the-shared-certificate-after-each-renewal.md)), and keep the
daily certificate check ([Check the services each day](check-the-services-each-day.md), step 5).

## Practise it in throwaway containers

On a machine with Docker, `openssl`, `python3` and a Viking checkout, not on a live host. This builds the renewer,
starts one Pebble test authority that issues 4-minute certificates, plays the web host and the compute host with two
nginx containers, lets the compute copy expire and recovers it. Everything is named `practice-*`; each renewer
restarts only the containers with its own `practice-*` label. Pebble accepts every name without a challenge, so this
practises the order, not your DNS or port 80.

1. Set up (replace `<Viking checkout>`):

   % check: skip needs Docker
   ```bash
   export MSYS_NO_PATHCONV=1
   R=$(mktemp -d); cd "$R" && mkdir -p web/certs web/webroot compute/certs/example.org
   git clone -q --depth 1 https://github.com/letsencrypt/pebble.git
   python3 - <<'EOF'
   import json
   c = json.load(open('pebble/test/config/pebble-config.json'))
   c['pebble']['profiles'] = {'default': {'description': '4 minutes', 'validityPeriod': 240}}
   json.dump(c, open('pebble.json', 'w'))
   EOF
   printf 'server { listen 443 ssl; ssl_certificate /c/fullchain.pem; ssl_certificate_key /c/privkey.pem; return 200; }\n' > site.conf
   docker build -q -t practice-viking-certs <Viking checkout>/Servers/certbot
   docker network create --subnet 10.213.250.0/24 practice-net   # a /24 no other network uses (docker network inspect)
   docker run -d --name practice-pebble --network practice-net -e PEBBLE_VA_ALWAYS_VALID=1 \
     -v "$PWD/pebble.json:/test/config/c.json:ro" ghcr.io/letsencrypt/pebble:latest -config /test/config/c.json
   ```

2. Define the web host's renewer, the push and the outside check:

   % check: skip needs Docker
   ```bash
   ip() { docker inspect -f '{{(index .NetworkSettings.Networks "practice-net").IPAddress}}' "$1"; }
   renew() {  # renew [address to use for the authority]
     docker run --rm --network practice-net --add-host "pebble:${1:-$(ip practice-pebble)}" \
       -e TLS_MODE=letsencrypt -e TLS_CERT_NAME=example.org \
       -e TLS_HOSTNAMES=identity.example.org,segmentation.example.org \
       -e TLS_ACME_SERVER=https://pebble:14000/dir -e TLS_EMAIL=ops@example.org \
       -e REQUESTS_CA_BUNDLE=/pebble/test/certs/pebble.minica.pem -e TLS_RELOAD_LABEL=practice-web \
       -v "$PWD/pebble:/pebble:ro" -v "$PWD/web/certs:/certs" -v "$PWD/web/webroot:/var/www/certbot" \
       -v practice-le:/etc/letsencrypt -v /var/run/docker.sock:/var/run/docker.sock practice-viking-certs --once
   }
   push() { cp -p --remove-destination web/certs/example.org/* web/certs/example.org/.renewed-at compute/certs/example.org/; }
   served() {
     for h in web compute; do
       printf '%-8s ' $h
       docker run --rm --network practice-net --entrypoint sh alpine/openssl -c \
         "openssl s_client -connect practice-$h:443 </dev/null 2>/dev/null | openssl x509 -noout -enddate -fingerprint -sha256" | tr '\n' ' '
       echo
     done
   }
   ```

   `push` copies the files as `certs push` does, but deletes each old file first: the compute host's renewer
   rewrites `cert.pfx` as root, and a plain copy can't overwrite it
   ([Check and push the shared certificate](check-and-push-the-shared-certificate-after-each-renewal.md),
   Troubleshooting).

3. Issue, push and start both hosts. The compute host's renewer runs in manual mode, as on a real compute host:

   % check: skip needs Docker
   ```bash
   renew; push
   for h in web compute; do
     docker run -d --name practice-$h --network practice-net --label practice-$h=true \
       -v "$PWD/$h/certs/example.org:/c:ro" -v "$PWD/site.conf:/etc/nginx/conf.d/default.conf:ro" nginx:stable-alpine
   done
   docker run -d --name practice-compute-certs -e TLS_MODE=manual -e TLS_CERT_NAME=example.org \
     -e TLS_MANUAL_POLL_SECONDS=20 -e TLS_RELOAD_LABEL=practice-compute \
     -v "$PWD/compute/certs:/certs" -v /var/run/docker.sock:/var/run/docker.sock practice-viking-certs
   served
   ```

   Both lines show the same fingerprint.

4. Renew on the web host without pushing, then wait 4 minutes:

   % check: skip needs Docker
   ```bash
   renew; served
   ```

   The web line has a new fingerprint and `practice-web` was restarted; the compute line keeps the old one. Run
   `served` again after its date has passed: nothing warns you, the compute host simply sends an expired
   certificate.

5. Recover (steps 2 and 4 of this page). The web certificate may have expired as well by now, so renew first:

   % check: skip needs Docker
   ```bash
   renew; push; served
   ```

   The compute line still shows the old certificate: the files are new, but nginx hasn't restarted. Within 20 seconds
   `docker logs practice-compute-certs` prints `manual mode: new PEMs in /certs/example.org` and
   `Restarting practice-compute to load the new certificate.`; then `served` shows one fingerprint again.

6. To see a failed renewal (step 3), point the authority's name somewhere else: `renew "$(ip practice-web)"` ends in
   `certbot failed; details in ...` and leaves the published certificate as it was. `renew` alone then issues again.

7. Clean up (only what this made; the renewers wrote some files as root, so a throwaway container deletes those):

   % check: skip needs Docker
   ```bash
   docker container rm -f practice-compute-certs practice-compute practice-web practice-pebble
   docker volume rm practice-le; docker network rm practice-net
   docker run --rm -v "$PWD:/w" alpine:3.20 rm -rf /w/web /w/compute
   docker image rm practice-viking-certs
   cd ~ && rm -r -- "${R:?}"
   ```

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `verify error:num=10:certificate has expired` on one name | That host sends an old copy. | Step 2, then step 4. |
| `verify error:num=10:certificate has expired` on every name | The web host's renewal failed for 30 days. | Step 3, then step 4. |
| `[FAIL] cert <name> issued by '...', expires <date> (-<n> days) - EXPIRED` from `stack.ps1 certs status -Target compute` | The compute host's files are old: no push since the renewal. | Step 4. |
| The compute host's files are new (`certs status -Target compute` is `[OK  ]`), but it still sends the expired one | The segmentation servers were not restarted. | `stack.ps1 certs reload -Target compute`, or wait 5 minutes for the compute host's own `viking-certs`. |
| `An unexpected error occurred:` `ValueError: Requesting <server>: Connection refused` (or a timeout), then `certbot failed; ...` | The web host can't reach the authority: an outbound firewall, a proxy, or a wrong `TLS_ACME_SERVER`. The last certificate stays published and nothing restarts. | From the web host, `curl -sI` the directory address (`TLS_ACME_SERVER`, or `https://acme-v02.api.letsencrypt.org/directory` for Let's Encrypt); fix the route or the address, then step 3.3. |
| `[viking-certs] Certificate unchanged.` and the file is still expired | Not possible with a working authority: an expired certificate is always due. The run used another lineage or `TLS_MODE=manual`. | Check the first log line's `mode=` and `cert=` against `host.env`. |
| `websvc.<domain>` is current, but `Service.svc` answers 500 | The expired certificate is still in the IIS store beside the new one, or the serial in `web.config` is the old one. | [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 2 to 4. |
| People can sign in, but the IIS annotation service refuses them after step 3 | It still has Identity's old key list. | Recycle its pool (step 4). |
