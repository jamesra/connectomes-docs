---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (build_acme_args: letsencrypt adds --server TLS_ACME_SERVER when set; acme-eab needs TLS_ACME_SERVER, TLS_EAB_KID and TLS_EAB_HMAC_KEY or TLS_EAB_HMAC_KEY_FILE, message 'acme-eab needs ...'; certonly --keep-until-expiring --expand with the same --cert-name; no --reuse-key; --publish-only; staging issuer forces one production issue; 'certbot failed; details in ...'; 'Certificate unchanged.')"
  - "Viking:Servers/certbot/docker-compose.yml (TLS_EAB_HMAC_KEY_FILE default /run/secrets/viking-certs/eab_hmac_key; STACK_SECRETS_DIR mounted there; letsencrypt named volume; webroot /var/www/certbot)"
  - "Viking:deploy/examples/example.tls-eab.env (TLS_ACME_SERVER in host.env; TLS_EAB_KID and the HMAC key in Run/viking-certs/secrets/secrets.env)"
  - "Viking:Documentation/source/deployment/tls.rst (Modes, Switching modes)"
  - "connectomes-deploy:stack.ps1 (restart = up -d --force-recreate; exec and shell; certs status, certs letsencrypt|acme-eab run --once then up -d with TLS_MODE overridden for that run only)"
  - "connectomes-deploy:host/example.host.env (TLS_MODE, TLS_ACME_SERVER, TLS_STAGING)"
  - "connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md (CertiNext acme-eab issues without an HTTP-01 challenge; only James enters EAB secrets)"
  - "certbot 2.10 (the image's version): main._handle_identical_cert_request and renewal.should_renew (a lineage with the same names is reissued only when due, forced, or its key type changes; a changed --server alone does not reissue); certonly --dry-run"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (scratch servers49): viking-certs built from Viking Servers/certbot at 44da99fa1, certbot 2.10.0; two Pebble CAs, one without and one with external account binding (Pebble's test EAB keys), validation switched off; a rehearsal-only reload label. Results: switching letsencrypt -> acme-eab while not due registered the EAB account and printed 'Certificate not yet due for renewal; no action taken.' and '[viking-certs] Certificate unchanged.' (no restart); a wrong HMAC key failed registration and left the published certificate alone; once due, the EAB CA issued with a new key and the labelled container restarted; the forced certonly of step 4 inside a running renewer used the new CA without EAB arguments, then --publish-only published and restarted once; the next cycle said 'Certificate unchanged.'; letsencrypt mode with TLS_ACME_SERVER still set kept renewing from the EAB CA; --dry-run left the published files and the renewal file unchanged. The page's own rehearsal blocks were then run as written (in Git Bash, with python for python3 and Windows paths for the bind mounts), kid-2 included, through the clean-up."
  - "Not run on a live host: steps 1-6 of Switch. The live web host was not touched."
---

(switch-the-web-host-between-lets-encrypt-and-acme-eab)=

# Switch the web host between Let's Encrypt and ACME-EAB without a sign-out gap

Change which certificate authority `viking-certs` on the web host asks (`TLS_MODE=letsencrypt` or `acme-eab`, for
example InCommon through your IT department), so that people signed in through the web host's Identity are signed
out once, at a time you chose, and no renewal fails in between.

How the certificate then travels to the other hosts: [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md).
In the commands, `<root>` is the web host's `NORNIR_DOCKER_USER_ROOT`, `<name>` is `TLS_CERT_NAME` and `<domain>`
your domain.

## What changes, and what doesn't

| | Changes | Stays |
|---|---|---|
| Authority and chain | The issuer. A chain that ends at the SSL.com root gets the cross-certificate for old gRPC clients ([TLS](../reference/viking/server/deployment/tls.rst)). | The lineage `<name>`, the files in `<root>/Certs/<name>/`, every service's settings |
| Account | The first check after the switch registers an account at the new authority. With `acme-eab` that is where the EAB key is used and checked. | The old account stays in the stack's `letsencrypt` volume and is used again if you switch back |
| Challenge | `letsencrypt` proves every name over HTTP on port 80. `acme-eab` for a domain your IT department validated asks for none. | |
| Names | `letsencrypt` can't issue wildcards; `acme-eab` can, inside the validated domain ([Add a name](add-a-name-to-the-shared-certificate.md), step 2) | `VIKING_HOSTNAME_*`, `TLS_HOSTNAMES`, `names.d` |
| Key | The first certificate from the new authority has a new private key. The Identity on the web host signs its tokens with it: everyone signed in through that Identity is signed out once. | The working Identity on the dev box, which signs with its own certificate, and its users' sign-ins |

**The switch itself issues nothing.** Certbot reissues a certificate only when it is due (fewer than 30 days left),
when the names change, or when forced. After the switch the renewer says `Certificate not yet due for renewal` and
`[viking-certs] Certificate unchanged.`, and the old authority's certificate keeps being served until then. So you
have two ways:

- **A. Ride on the next renewal.** The new authority's certificate comes at the renewal that would have signed
  out the web host's Identity users anyway. No extra sign-out.
- **B. Bring it forward.** Force one issue from the new authority at an hour you choose (step 4). One sign-out, at
  that hour.

```{warning}
Never set `TLS_STAGING=1` on the live web host to try something. When a renewal is due, the renewer replaces the live
certificate with an untrusted staging one (it passes `--break-my-certs`) and restarts every service. Rehearse in
throwaway containers instead (below).
```

## Before you start

1. Read the current state on the web host (prints no secrets):

   ```bash
   stack.ps1 certs status
   grep -E '^TLS_(MODE|ACME_SERVER|CERT_NAME|HOSTNAMES|STAGING)=' <root>/Run/_host/host.env
   ```

   The first line of `certs status` names the issuer and the expiry. The renewal is due from 30 days before that
   expiry; with way A, the switch happens at the first 12-hourly check after it.

2. Check the target mode can issue every name. List the names: `ls <root>/Data/viking-certs/names.d/` and the
   `names=` part of the renewer's first log line (`stack.ps1 viking-certs logs`).

   **To `acme-eab`:** every name is in the domain your IT department validated for your EAB key. Ask them for the
   ACME directory URL, the EAB key id and the HMAC key.

   **To `letsencrypt`:** no wildcard in the list; each name resolves publicly to the web host and its port 80
   reaches `viking-proxy` ([Get and renew a certificate for an nginx volume server](get-and-renew-a-certificate-for-an-nginx-volume-server.md),
   Troubleshooting); and the domain's CAA records, if any, allow Let's Encrypt:

   % check: skip needs a public name
   ```bash
   dig +short CAA <domain> @8.8.8.8
   ```

   Empty, or a line with `letsencrypt.org`, is fine. A list that names only your other authority stops every
   Let's Encrypt order.

3. Choose way A or B. For B, pick a quiet hour and
   [tell users first](tell-users-before-an-identity-certificate-renewal.md).

## Rehearse it in throwaway containers

On a Linux machine or WSL with Docker, `git`, `python3`, `openssl` and a Viking checkout, not on the web host. It builds the
renewer from the checkout, starts two Pebble test authorities (one plays Let's Encrypt, one requires EAB with
Pebble's published test key), and switches between them. Pebble accepts every name without a challenge, so this
tests the switch, not your DNS or port 80. Everything is named `rehearsal-*`; the renewer only restarts a container
carrying the label `rehearsal.tls-reload`.

1. Set up (run from the Viking checkout):

   % check: skip needs Docker
   ```bash
   export MSYS_NO_PATHCONV=1
   R=$(mktemp -d); cd "$R" && mkdir certs webroot logs names.d secrets
   git clone -q --depth 1 https://github.com/letsencrypt/pebble.git
   python3 - <<'EOF'
   import json
   for src, dst, port in [('pebble-config.json', 'le.json', 14000),
                          ('pebble-config-external-account-bindings.json', 'eab.json', 14001)]:
       c = json.load(open('pebble/test/config/' + src))
       c['pebble']['listenAddress'] = f'0.0.0.0:{port}'
       c['pebble']['managementListenAddress'] = f'0.0.0.0:{port + 1000}'
       # One 90-day profile, so a fresh certificate is not yet due (Pebble may pick its 6-day profile otherwise).
       c['pebble']['profiles'] = {'default': {'description': '90 days', 'validityPeriod': 7776000}}
       json.dump(c, open(dst, 'w'))
       if 'externalAccountMACKeys' in c['pebble']:
           open('secrets/eab_hmac_key', 'w').write(c['pebble']['externalAccountMACKeys']['kid-1'])
   EOF
   docker build -q -t rehearsal-viking-certs <Viking checkout>/Servers/certbot
   docker network create --subnet 10.213.250.0/24 rehearsal-net   # a /24 no other network uses (docker network inspect)
   for ca in le eab; do
     docker run -d --name rehearsal-pebble-$ca --network rehearsal-net -e PEBBLE_VA_ALWAYS_VALID=1 \
       -e PEBBLE_WFE_NONCEREJECT=0 -v "$PWD/$ca.json:/test/config/c.json:ro" \
       ghcr.io/letsencrypt/pebble:latest -config /test/config/c.json
   done
   docker run -d --name rehearsal-service --label rehearsal.tls-reload=true nginx:stable-alpine
   ```

2. Define one renewer run. Pebble's own TLS certificate is for the name `pebble`, so each run maps that name to the
   authority it asks:

   % check: skip needs Docker
   ```bash
   ca_ip() { docker inspect -f '{{(index .NetworkSettings.Networks "rehearsal-net").IPAddress}}' rehearsal-pebble-$1; }
   renew() {  # renew <mode> <le|eab> [docker -e options]
     local mode=$1 ca=$2 port=14000; shift 2; [ "$ca" = eab ] && port=14001
     docker run --rm --network rehearsal-net --add-host "pebble:$(ca_ip $ca)" \
       -e TLS_MODE=$mode -e TLS_CERT_NAME=example.org -e TLS_HOSTNAMES=example.org,annotation.example.org \
       -e TLS_ACME_SERVER=https://pebble:$port/dir -e TLS_EMAIL=ops@example.org \
       -e TLS_EAB_HMAC_KEY_FILE=/run/secrets/viking-certs/eab_hmac_key \
       -e REQUESTS_CA_BUNDLE=/pebble/test/certs/pebble.minica.pem -e TLS_RELOAD_LABEL=rehearsal.tls-reload "$@" \
       -v "$PWD/pebble:/pebble:ro" -v "$PWD/secrets:/run/secrets/viking-certs:ro" -v "$PWD/certs:/certs" \
       -v "$PWD/webroot:/var/www/certbot" -v "$PWD/logs:/var/log/letsencrypt" \
       -v "$PWD/names.d:/etc/viking-certs/names.d:ro" -v rehearsal-le:/etc/letsencrypt \
       -v /var/run/docker.sock:/var/run/docker.sock rehearsal-viking-certs --once
   }
   issuer() { openssl x509 -in certs/example.org/fullchain.pem -noout -issuer -serial -enddate; }
   ```

3. Issue from the Let's Encrypt stand-in, then switch to EAB:

   % check: skip needs Docker
   ```bash
   renew letsencrypt le; issuer
   renew acme-eab eab -e TLS_EAB_KID=kid-1; issuer
   ```

   The second run ends in `Certificate not yet due for renewal; no action taken.` and
   `[viking-certs] Certificate unchanged.`, and `issuer` prints the same serial: the switch alone issued nothing,
   and `rehearsal-service` was not restarted. Try `-e TLS_EAB_KID=kid-2` once to see a wrong key fail
   (Troubleshooting).

4. Bring the switch forward, as step 4 below does on the web host, in a long-running renewer:

   % check: skip needs Docker
   ```bash
   docker run -d --name rehearsal-certs --network rehearsal-net --add-host "pebble:$(ca_ip eab)" \
     -e TLS_MODE=acme-eab -e TLS_CERT_NAME=example.org -e TLS_HOSTNAMES=example.org,annotation.example.org \
     -e TLS_ACME_SERVER=https://pebble:14001/dir -e TLS_EAB_KID=kid-1 -e TLS_KEY_TYPE=rsa \
     -e TLS_EAB_HMAC_KEY_FILE=/run/secrets/viking-certs/eab_hmac_key -e TLS_EMAIL=ops@example.org \
     -e REQUESTS_CA_BUNDLE=/pebble/test/certs/pebble.minica.pem -e TLS_RELOAD_LABEL=rehearsal.tls-reload \
     -v "$PWD/pebble:/pebble:ro" -v "$PWD/secrets:/run/secrets/viking-certs:ro" -v "$PWD/certs:/certs" \
     -v "$PWD/webroot:/var/www/certbot" -v rehearsal-le:/etc/letsencrypt \
     -v /var/run/docker.sock:/var/run/docker.sock rehearsal-viking-certs
   docker exec rehearsal-certs sh -c 'certbot certonly --non-interactive --webroot -w /var/www/certbot --cert-name "$TLS_CERT_NAME" --key-type "$TLS_KEY_TYPE" ${TLS_ACME_SERVER:+--server "$TLS_ACME_SERVER"} --force-renewal'
   docker exec rehearsal-certs bash /opt/identity-certbot/renew-loop.sh --publish-only
   issuer
   ```

   `issuer` now names the other Pebble intermediate and a new serial, and `--publish-only` printed
   `Restarting rehearsal-service to load the new certificate.` once.

5. Clean up (only what the rehearsal made):

   % check: skip needs Docker
   ```bash
   docker container rm -f rehearsal-certs rehearsal-service rehearsal-pebble-le rehearsal-pebble-eab
   docker volume rm rehearsal-le; docker network rm rehearsal-net
   docker image rm rehearsal-viking-certs ghcr.io/letsencrypt/pebble:latest
   cd ~ && rm -r -- "${R:?}"
   ```

## Switch

On the web host. Only the person who holds the EAB credentials enters them, in an editor, never on a command line or
in chat.

1. **Set the mode.** In `<root>/Run/_host/host.env`:

   - To `acme-eab`: `TLS_MODE=acme-eab` and `TLS_ACME_SERVER=<directory URL from IT>`. Then put `TLS_EAB_KID=...`
     and `TLS_EAB_HMAC_KEY=...` in `<root>/Run/viking-certs/secrets/secrets.env` (or the HMAC key alone in the file
     `<root>/Run/viking-certs/secrets/eab_hmac_key`), the layout of `deploy/examples/example.tls-eab.env` in Viking.
   - To `letsencrypt`: `TLS_MODE=letsencrypt` **and delete the `TLS_ACME_SERVER` line**. Left in place, it keeps
     the renewer asking the EAB authority, through the account it already has, although the mode says
     `letsencrypt` (from Viking `dev` 6f34eab71 the renewer logs a line saying so). Keep `TLS_EMAIL` set;
     `TLS_STAGING=0`.

2. **Recreate the renewer** so it reads the new values. This only runs a check; with the certificate not due, it
   restarts nothing:

   ```bash
   stack.ps1 viking-certs restart
   stack.ps1 viking-certs logs
   ```

   Expect the first line with the new `mode=`, then `Certificate not yet due for renewal; no action taken.` and
   `[viking-certs] Certificate unchanged.` With `acme-eab`, that line also proves the EAB key worked: the account
   was registered before certbot looked at the certificate. Any other ending: Troubleshooting. Nothing has
   changed for users yet; to undo, put the old lines back and restart again.

3. **With way A, stop here.** The new authority's certificate arrives at the next renewal; follow
   [Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md) as for
   any renewal, then do step 5 after it.

4. **With way B, at the hour you announced,** test first when going to Let's Encrypt. A dry run asks Let's Encrypt's
   staging server to check every name over HTTP, and replaces nothing:

   ```bash
   stack.ps1 viking-certs shell
   certbot certonly --dry-run --non-interactive --agree-tos --register-unsafely-without-email --webroot -w /var/www/certbot --cert-name "$TLS_CERT_NAME"
   ```

   Expect `The dry run was successful.` (An EAB authority usually has no staging server; step 2 already tested its
   account.) Then, in the same shell, issue from the new authority and publish:

   ```bash
   certbot certonly --non-interactive --webroot -w /var/www/certbot --cert-name "$TLS_CERT_NAME" --key-type "$TLS_KEY_TYPE" ${TLS_ACME_SERVER:+--server "$TLS_ACME_SERVER"} --force-renewal
   bash /opt/identity-certbot/renew-loop.sh --publish-only
   exit
   ```

   The first command ends in `Successfully received certificate.`; the account registered in step 2 is used, so no
   EAB values are typed. The second prints `Published <name> ...` and one `Restarting <container> ...` line per
   labelled service: that is the web host's Identity's sign-out. Certbot saves the new authority in the lineage's renewal file, so later
   renewals go there too.

5. **Check and copy it on.**

   ```bash
   stack.ps1 certs status
   stack.ps1 certs push
   ```

   `certs status` names the new issuer and every line is `[OK  ]`. `certs push` copies it to the compute host and
   the IIS host ([How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md)).
   On the IIS host, check the WCF annotation server's certificate setting and recycle its pool
   ([Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 2 and 4): a new
   authority may also change the certificate's subject.

6. **Check from outside**, the way users reach the names:

   % check: skip needs a public name
   ```bash
   openssl s_client -connect annotation.<domain>:443 -servername annotation.<domain> </dev/null 2>/dev/null |
     openssl x509 -noout -issuer -enddate
   ```

   The issuer is the new authority's. Then sign in to Viking once and open a volume.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `[viking-certs] acme-eab needs TLS_ACME_SERVER, TLS_EAB_KID and TLS_EAB_HMAC_KEY (or TLS_EAB_HMAC_KEY_FILE).` | One of the three is empty, or the key file is not in `Run/viking-certs/secrets/`. | Step 1, then step 2. |
| `Unable to register an account with ACME server. Error returned by the ACME server: ...`, then `certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).` | The authority refused the EAB key id or HMAC key (the wording after the colon is the authority's). The old certificate stays published and served. | Check the values with IT; a key id is often single-use. Fix and restart. Meanwhile the renewer retries every 10 minutes (`Cycle failed; retrying in 10 minutes.`). |
| `Certificate not yet due for renewal; no action taken.` and the issuer did not change | Expected after the switch (way A). | Nothing, or step 4. |
| A new certificate from the old authority after switching to `letsencrypt` (from 6f34eab71 the log says letsencrypt mode uses `TLS_ACME_SERVER`) | `TLS_ACME_SERVER` is still in `host.env`. | Delete it, restart (step 2), and use step 4 if the new certificate must come now. |
| `The dry run was successful.` fails with `Some challenges have failed.` | A name does not reach `viking-proxy` on port 80, or its DNS points elsewhere. | [Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md), Troubleshooting. |
| An error with `CAA record for <name> prevents issuance` (from Let's Encrypt) | The domain's CAA records allow only the other authority. | Ask whoever runs the DNS to add `letsencrypt.org`, or stay on `acme-eab`. |
| `Client with the currently selected authenticator does not support any combination of challenges that will satisfy the CA.` | A wildcard in the list with `letsencrypt`. | Replace it with plain names, or stay on `acme-eab`. |
| `[viking-certs] The current certificate is from a staging CA; forcing a production issuance.` | The live certificate came from a staging server. | Nothing: the next lines issue a real one. Then step 5. |
| Users of the web host's Identity signed out, services that trust it log `IDX10503` for up to an hour | The expected effect of the new key. | [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md). |
