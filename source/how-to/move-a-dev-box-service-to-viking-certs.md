---
page-kind: how-to
sources:
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-certs.run.env
  - Viking:.claude/skills/docker-letsencrypt-sidecar/SKILL.md
  - Viking:Documentation/source/deployment/tls.rst
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs
  - Sam2Trainer:docker/compose.cursor-dev.yaml
  - Sam2Trainer:docker/gallery-router/gallery.conf
  - connectomes-deploy:stack.ps1
---

# Move a dev box service from its own certificate renewer to viking-certs

Replace one of the [dev box](../reference/host-layout.md#dev-box)'s four per-service certificate renewers with the single `viking-certs` renewer, one
service at a time, without a gap in HTTPS.

```{important}
Untested as a whole: no service has been moved this way yet. Each step follows the code named in `sources:`; the
legacy compose files and scripts under `D:\Docker\Builds` are not in git, so read yours before editing them.
```

The dev box still serves Identity, section correction, the segmentation models and the galleries from legacy
deploys, and each has its own renewer with its own certificate. Four renewers mean four places to check, four
copies of the Cloudflare token and four ways to fail. The `stack.ps1` hosts already use one renewer, `viking-certs`
([TLS](../reference/viking/server/deployment/tls.rst)); this page brings the dev box's services to it.

| Old renewer | Deploy | Certificate path the service reads now | Change in step 3 |
|---|---|---|---|
| `annotation-gallery-certbot-renewer` | Sam2Trainer `docker\compose.cursor-dev.yaml` | `gallery-letsencrypt` in `gallery-router` | Change `gallery.conf` to `/tls/`, the compose router mount, and recreate `gallery-router`, all in one step (see below) |
| `segmentation-certbot-renewer` | `D:\Docker\Builds\SegmentationServer\` (`docker-compose.legacy.yml`, `docker-compose.models.yml`, `rebuild-and-start.ps1`) | `/etc/letsencrypt/live/<name>/` from the `segmentation-letsencrypt` volume | `SEGMENTATION_SSL_CERT_CONTAINER_PATH`, `SEGMENTATION_SSL_KEY_CONTAINER_PATH` |
| `section-correction-certbot-renewer` | `D:\Docker\Builds\SectionCorrectionService\docker-compose.legacy.yml` | `/etc/letsencrypt/live/<name>/` from `section-correction-letsencrypt` | `SECTION_CORRECTION_SSL_CERT_CONTAINER_PATH`, `SECTION_CORRECTION_SSL_KEY_CONTAINER_PATH` |
| `identity-certbot-renewer` | `D:\Docker\Builds\IdentityServer\docker-compose.legacy.yml` | `/etc/letsencrypt/live/<name>/` from `identity-letsencrypt` | `SSL_CERT_PATH`, `SSL_KEY_PATH`, `SSL__CertificatePath`, `SSL__KeyPath` (set in the file) |

Move each service in one step: its config, its mount and the container recreation together, only after `viking-certs`
holds a certificate with that service's live names. Changing the config alone takes the service down: on 2026-12-06
the gallery's HTTPS was down for ten hours that way (Sam2Trainer `docs/status.md`).

Move them in that order: the gallery first (least used), Identity last (everyone signs in through
it). Every command runs on the dev box in PowerShell 7. The Cloudflare token is a secret: never print
`cloudflare.ini`.

## 1. Collect every name the old renewers cover

The one new certificate must cover every name the four old ones do:

% check: skip runs on the dev box
```powershell
foreach ($r in 'annotation-gallery','segmentation','section-correction','identity') {
  docker exec "$r-certbot-renewer" certbot certificates 2>$null | Select-String 'Certificate Name|Domains|Expiry'
}
```

Write down every name on the `Domains:` lines. The gallery's are not the `viking-certs` defaults (it uses
`tem.gallery.<domain>`, not `gallery-tem.<domain>`). The stack defaults are one level deep on purpose, so one
`*.<domain>` wildcard covers them; the dev box's two-level names are not covered. Either set
`VIKING_HOSTNAME_TEM_GALLERY` and `VIKING_HOSTNAME_SEM_GALLERY` to the dev box's names (DNS-01 issues them
explicitly), or rename the sites.

## 2. Start viking-certs on the dev box (once)

1. In `D:\Docker\Run\_host\host.env` set (keep any line already there):

   ```text
   VIKING_DOMAIN=<domain>
   TLS_CERT_NAME=<domain>
   TLS_MODE=dns-cloudflare
   TLS_EMAIL=<lab address for expiry notices>
   TLS_HOSTNAMES=<every name from step 1, comma-separated>
   ```

   `dns-cloudflare` is the DNS-01 mode the old renewers use: no port has to be open, which suits the dev box,
   whose ports 80 and 443 belong to its reverse proxy. `renew-loop.sh` keeps this mode but Viking's TLS page does
   not list it, so the `Unsupported TLS_MODE` message names only the other three. Leave `TLS_KEY_GID` unset on Docker
   Desktop: the files are then readable by every container user (Identity runs as uid 1654).

2. Copy the Cloudflare token file to where `viking-certs` reads it, `/run/secrets/viking-certs/cloudflare.ini`:

   % check: skip runs on the dev box
   ```powershell
   New-Item -ItemType Directory -Force D:\Docker\Run\viking-certs\secrets | Out-Null
   Copy-Item D:\Docker\Builds\cloudflare.ini D:\Docker\Run\viking-certs\secrets\cloudflare.ini
   ```

   This is a fifth copy until the old renewers are gone; [Rotate the Cloudflare
   token](rotate-the-cloudflare-token-and-lets-encrypt-account.md) must then include it.

3. Start it, and watch the first issue:

   ```powershell
   stack.ps1 viking-certs up
   stack.ps1 viking-certs logs -Follow
   ```

   Normal: `certbot certonly (dns-cloudflare) for <names> as lineage <domain>.`, then `Published <domain> to
   /certs/<domain> (notAfter=<date>).` and `No running container carries viking.tls-reload=true; nothing to
   restart.` Stop following with Ctrl+C.

4. Check the published files cover every name:

   ```powershell
   stack.ps1 certs status
   ```

   Normal: every line `[OK  ]`, including `certificate covers all <n> hostnames`. The old renewers keep running
   meanwhile; nothing has changed for the services yet.

## 3. Point one service at the shared certificate

For each service, in the table's order. In its compose file:

1. Replace the mount of its `*-letsencrypt` volume (`- <x>-letsencrypt:/etc/letsencrypt:ro`) with the shared
   folder, read-only:

   ```yaml
   - D:/Docker/Certs:/certs:ro
   ```

2. Set the variables in the table's last column to `/certs/<domain>/fullchain.pem` and
   `/certs/<domain>/privkey.pem`.
3. Add the label that lets `viking-certs` restart it after each renewal (it reads the PEMs only at start):

   ```yaml
   labels:
     viking.tls-reload: "true"
   ```

4. Remove the old renewer from `depends_on`, and stop the deploy from starting it again: for segmentation, drop
   `--profile letsencrypt` from `rebuild-and-start.ps1`; for the others, delete the renewer's service block.

Then recreate only that service with its usual deploy script (`rebuild-and-start.ps1` for segmentation and section
correction, the compose commands in [Update the Identity server safely](update-the-identity-server-safely.md) for
Identity, `docker-build.ps1` in Sam2Trainer `docker\` for the gallery).

```{warning}
Identity signs its tokens with this certificate's key and wraps its data-protection key ring with it. A new key, as
at every renewal, signs everyone out, and makes access tokens signed with the old key fail (`IDX10503`) until they
expire, within an hour. The IIS annotation service may also refuse the new tokens for up to 12 hours. Identity may
also log `Deleting IdentityServer signing key <kid> ...` at start-up; those automatic keys sign nothing, so that line
alone is harmless ([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md)).
Move Identity at a quiet time and [tell annotators](tell-users-before-an-identity-certificate-renewal.md) they will
have to sign in again.
```

## 4. Check the service serves the new certificate

Compare the certificate the service sends with the published one (Git Bash; `<port>` is 443 for names behind the
reverse proxy, 5001 for Identity's sign-in):

```bash
openssl x509 -in /d/Docker/Certs/<domain>/fullchain.pem -noout -fingerprint -sha256
openssl s_client -connect <name>:<port> -servername <name> </dev/null 2>/dev/null | openssl x509 -noout -fingerprint -sha256 -enddate
```

The two fingerprints match. Then open the service as a user would (Viking for segmentation and section correction,
a browser for the gallery and Identity's discovery document). Check from off campus as in
[Check the services each day](check-the-services-each-day.md), step 4.

## 5. Retire the old renewer

Only when step 4 passes:

% check: skip runs on the dev box
```powershell
docker stop <x>-certbot-renewer
docker container rm <x>-certbot-renewer
```

Keep its `*-letsencrypt` volume until `viking-certs` has renewed once (about 60 days): it is the way back. To roll
back, restore the compose file, recreate the service and start the old renewer again.

When all four are gone, delete the old token copies (`D:\Docker\Builds\cloudflare.ini`,
`D:\Docker\Builds\SegmentationServer\cloudflare.ini`) and their rows in
[Rotate the Cloudflare token](rotate-the-cloudflare-token-and-lets-encrypt-account.md), then the volumes.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Cloudflare credentials file not found at /run/secrets/viking-certs/cloudflare.ini.` | Step 2.2 not done. | Copy the file, then `stack.ps1 viking-certs restart`. |
| `certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).` then `Cycle failed; retrying in <n> minutes.` | A name not in the Cloudflare zone, or the token lacks DNS edit rights. | Read `D:\Docker\Logs\viking-certs\letsencrypt.log`; fix `TLS_HOSTNAMES` or the token. |
| `[FAIL] certificate does not cover: ...` from `certs status` | A name missing from `TLS_HOSTNAMES`. | Add it; the next cycle reissues (`--expand`). |
| nginx `cannot load certificate "/tls/fullchain.pem": BIO_new_file() failed` in `gallery-router`, which keeps restarting | The gallery config reads `/tls/`, but `D:\Docker\Certs\<domain>\` is empty or the container still has the old mounts. | Point `gallery.conf` back at `gallery-letsencrypt` and recreate `gallery-router`; then do step 2 and move it again in one step. |
| A service still sends the old certificate | Not recreated, or still mounting the old volume. | `docker inspect <container>` mounts; recreate it. |
| `No Docker socket at /var/run/docker.sock; restart the TLS services yourself.` | The renewer can't restart labelled services. | `stack.ps1 certs reload` after each renewal, and check `DOCKER_SOCKET_PATH`. |
