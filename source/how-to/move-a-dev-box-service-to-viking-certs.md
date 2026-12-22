---
page-kind: how-to
sources:
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-certs.run.env
  - Viking:.claude/skills/docker-letsencrypt-sidecar/SKILL.md
  - Viking:Documentation/source/deployment/tls.rst
  - Sam2Trainer:docker/compose.cursor-dev.yaml
  - Sam2Trainer:docker/gallery-router/gallery.conf
  - connectomes-deploy:stack.ps1
---

# Move a dev box service from its own certificate renewer to viking-certs

Replace one of the [dev box](../reference/host-layout.md#dev-box)'s three per-service certificate renewers with the single `viking-certs` renewer, one
service at a time, without a gap in HTTPS.

```{important}
Untested as a whole: no service has been moved this way yet. Each step follows the code named in `sources:`; the
legacy compose files and scripts under `D:\Docker\Builds` are not in git, so read yours before editing them.
```

The dev box serves section correction, the segmentation models and the galleries from legacy deploys, and each has
its own renewer with its own certificate. The working Identity already takes its certificate from `viking-certs`
([Renew the Identity certificate](renew-the-identity-certificate.md)), which runs on the dev box from its own compose
files. The `stack.ps1` hosts use the same renewer ([TLS](../reference/viking/server/deployment/tls.rst)); this page
brings the remaining services to it, so each name is renewed and checked in one place.

| Old renewer | Deploy | Certificate path the service reads now | Change in step 3 |
|---|---|---|---|
| `annotation-gallery-certbot-renewer` | Sam2Trainer `docker\compose.cursor-dev.yaml` | `gallery-letsencrypt` in `gallery-router` | Change `gallery.conf` to `/tls/`, the compose router mount, and recreate `gallery-router`, all in one step (see below) |
| `segmentation-certbot-renewer` | `D:\Docker\Builds\SegmentationServer\` (`docker-compose.legacy.yml`, `docker-compose.models.yml`, `rebuild-and-start.ps1`) | `/etc/letsencrypt/live/<name>/` from the `segmentation-letsencrypt` volume | `SEGMENTATION_SSL_CERT_CONTAINER_PATH`, `SEGMENTATION_SSL_KEY_CONTAINER_PATH` |
| `section-correction-certbot-renewer` | `D:\Docker\Builds\SectionCorrectionService\docker-compose.legacy.yml` | `/etc/letsencrypt/live/<name>/` from `section-correction-letsencrypt` | `SECTION_CORRECTION_SSL_CERT_CONTAINER_PATH`, `SECTION_CORRECTION_SSL_KEY_CONTAINER_PATH` |

Move each service in one step: its config, its mount and the container recreation together, only after `viking-certs`
holds a certificate with that service's live names. Changing the config alone takes the service down: on 2026-12-06
the gallery's HTTPS was down for ten hours that way (Sam2Trainer `docs/status.md`).

Move them in that order: the gallery first (least used). Every command runs on the dev box in PowerShell 7. The
Cloudflare token is a secret: never print `cloudflare.ini`.

## 1. Collect every name the old renewers cover

The shared certificate must cover every name the three old ones do, and the names it covers now
(`identity.codepharm.net`, `corrections.codepharm.net`):

% check: skip runs on the dev box
```powershell
foreach ($r in 'annotation-gallery','segmentation','section-correction') {
  docker exec "$r-certbot-renewer" certbot certificates 2>$null | Select-String 'Certificate Name|Domains|Expiry'
}
```

Write down every name on the `Domains:` lines. The gallery's are not the `viking-certs` defaults (it uses
`tem.gallery.<domain>`, not `gallery-tem.<domain>`). The stack defaults are one level deep on purpose, so one
`*.<domain>` wildcard covers them; the dev box's two-level names are not covered. Either set
`VIKING_HOSTNAME_TEM_GALLERY` and `VIKING_HOSTNAME_SEM_GALLERY` to the dev box's names (DNS-01 issues them
explicitly), or rename the sites.

## 2. Add the names to the running viking-certs

`viking-certs` on the dev box is described in [Renew the Identity certificate](renew-the-identity-certificate.md). It
uses the DNS-01 mode (`TLS_MODE=dns-cloudflare`), so no port has to be open, which suits the dev box, whose ports 80
and 443 belong to its {term}`reverse proxy`; it reads the same Cloudflare token file the old renewers use.

1. In `D:\Docker\Run\viking-certs\viking-certs.run.env`, add every name from step 1 to the comma-separated
   `TLS_HOSTNAMES` line (keep the names already there). Leave the contact address unprinted in chats and tickets.

2. Recreate the container so it reads the new list, with the command under
   [Recreate the renewer](renew-the-identity-certificate.md#recreate-the-renewer), and watch the issue:

   % check: skip runs on the dev box
   ```powershell
   docker logs --follow viking-certs-viking-certs-1
   ```

   Normal: `certbot certonly (dns-cloudflare) for <names> as lineage <domain>.`, then `Published <domain> to
   /certs/<domain>` and a restart of Identity, which carries the reload label. Stop following with Ctrl+C. Identity
   restarts because the certificate changed: [tell annotators](tell-users-before-an-identity-certificate-renewal.md)
   first.

3. Check the published certificate covers every name:

   % check: skip runs on the dev box
   ```powershell
   docker exec viking-certs-viking-certs-1 certbot certificates
   ```

   The `Domains:` line lists every name. The old renewers keep running meanwhile; nothing has changed for the
   services yet.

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
correction, `docker-build.ps1` in Sam2Trainer `docker\` for the gallery).

## 4. Check the service serves the new certificate

Compare the certificate the service sends with the published one (Git Bash; `<port>` is 443 for names behind the
reverse proxy):

```bash
openssl x509 -in /d/Docker/Certs/<domain>/fullchain.pem -noout -fingerprint -sha256
openssl s_client -connect <name>:<port> -servername <name> </dev/null 2>/dev/null | openssl x509 -noout -fingerprint -sha256 -enddate
```

The two fingerprints match. Then open the service as a user would (Viking for segmentation and section correction,
a browser for the gallery). Check from off campus as in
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

When all three are gone, delete the old token copy (`D:\Docker\Builds\SegmentationServer\cloudflare.ini`; keep
`D:\Docker\Builds\cloudflare.ini`, which `viking-certs` reads) and the old renewers' rows in
[Rotate the Cloudflare token](rotate-the-cloudflare-token-and-lets-encrypt-account.md), then the volumes.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `[viking-certs] Cloudflare credentials file not found at /run/secrets/cloudflare.ini.` | `D:\Docker\Builds\cloudflare.ini` is missing. | Put the file back, then `docker restart viking-certs-viking-certs-1`. |
| `certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).` then `Cycle failed; retrying in <n> minutes.` | A name not in the Cloudflare zone, or the token lacks DNS edit rights. | Read `D:\Docker\Logs\viking-certs\letsencrypt.log`; fix `TLS_HOSTNAMES` or the token. |
| `[FAIL] certificate does not cover: ...` from `stack.ps1 certs status` | A name missing from `TLS_HOSTNAMES`. | Add it to `TLS_HOSTNAMES` (step 2); the next cycle reissues (`--expand`). |
| nginx `cannot load certificate "/tls/fullchain.pem": BIO_new_file() failed` in `gallery-router`, which keeps restarting | The gallery config reads `/tls/`, but `D:\Docker\Certs\<domain>\` is empty or the container still has the old mounts. | Point `gallery.conf` back at `gallery-letsencrypt` and recreate `gallery-router`; then do step 2 and move it again in one step. |
| A service still sends the old certificate | Not recreated, or still mounting the old volume. | `docker inspect <container>` mounts; recreate it. |
| `No Docker socket at /var/run/docker.sock; restart the TLS services yourself.` | The renewer can't restart labelled services. | Restart the labelled services yourself after each renewal, and check the container's Docker socket mount. |
