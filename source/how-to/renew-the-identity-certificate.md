---
page-kind: how-to
sources:
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:Servers/certbot/reload-identity.sh
  - Viking:Servers/certbot/Dockerfile
  - Viking:Servers/identity-all.auto-renew.sample
  - Viking:Servers/cloudflare.ini.template
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
---

# Renew the Identity certificate, and fix a failed renewal

Check that the TLS certificate of the working Identity (`identity.codepharm.net`) is current, renew it by hand when
needed, and get the automatic renewal working again when it fails.

If the certificate expires, Viking, the segmentation galleries and every service refuse to talk to Identity, so
nobody can sign in or open a volume. It renews by itself; this page is for when it doesn't.

This page is about the Identity on the [dev box](../reference/host-layout.md#dev-box). The certificate of the `stack.ps1` hosts is renewed by
`viking-certs` instead ([Troubleshoot the server hosts](troubleshoot-server-hosts.md), "Certificates and DNS").

## How it renews

The container `identity-certbot-renewer` runs next to Identity in the same compose project
(`D:\Docker\Builds\IdentityServer\docker-compose.legacy.yml`, project `identityserver`). It:

1. at start, and then every `CERTBOT_RENEW_INTERVAL_HOURS` (12 by default), runs `certbot renew`. Certbot renews
   only when fewer than 30 days are left;
2. proves to Let's Encrypt that it controls the name with a DNS-01 challenge: it writes a TXT record in the
   Cloudflare zone, using the Cloudflare API token in a `cloudflare.ini` file on the dev box. No port has to be
   open for this;
3. after a renewal, runs `reload-identity.sh`: it copies the newest certificate to
   `/etc/letsencrypt/live/identity.codepharm.net/` (the path Identity loads) and restarts the Identity container,
   because Identity reads the certificate only at start. Sign-in is down for about a minute while Identity restarts.

Certbot keeps the certificate under its own name (`identity.codepharm.net-0001` today); `certbot certificates` shows
it. Below it is `<name>`.

```{warning}
Never rebuild `identity-certbot-renewer` from the current Viking checkout. Its image was built from Viking commit
`9c905e73` (`Servers/certbot`). That folder is now the `viking-certs` renewer, which no longer reads this host's
`LETSENCRYPT_*` and `CERTBOT_*` settings (Viking `d1fa5bc5`). If the image is lost, see
[Recreate the renewer](#recreate-the-renewer).
```

Every command below runs on the dev box, in PowerShell 7. The Cloudflare token is a secret:
never print the `cloudflare.ini` file, paste it into chat or put it in a log.

## 1. Check the certificate

% check: skip runs on the dev box

```powershell
docker exec identity-certbot-renewer certbot certificates
```

The `Expiry Date` line ends in `(VALID: <n> days)`. Thirty days or more is normal; from 30 days down, each 12-hour
check tries to renew.

Then check that Identity serves the same certificate:

% check: skip runs on the dev box

```powershell
$tcp = [Net.Sockets.TcpClient]::new('identity.codepharm.net', 5001)
$ssl = [Net.Security.SslStream]::new($tcp.GetStream(), $false, { $true })
$ssl.AuthenticateAsClient('identity.codepharm.net')
[Security.Cryptography.X509Certificates.X509Certificate2]::new($ssl.RemoteCertificate).NotAfter.ToUniversalTime().ToString('u')
$tcp.Close()
```

The date must match the `Expiry Date`. An older date means the renewal worked but Identity was not restarted (see
Troubleshooting).

## 2. Read the renewer's log

% check: skip runs on the dev box

```powershell
docker logs --tail 100 identity-certbot-renewer
```

Normal, after each check: `Certificate not yet due for renewal` and `No renewals were attempted.` After a renewal:
`[certbot] Promoted ... to /etc/letsencrypt/live/identity.codepharm.net.` and
`[certbot] Certificate changed; restarting ... to pick up new files...`. A failure ends in
`[certbot] Periodic renewal check failed; retrying in 10 minutes.` or
`[certbot] Startup renewal check failed; retrying loop in 10 minutes.`; the lines above it give the cause (the
Troubleshooting table). Certbot's full log is inside the container at `/var/log/letsencrypt/letsencrypt.log`.

## 3. Run a check now

Restart the renewer. At start it copies the Cloudflare file again, repeats the start checks and runs `certbot renew`:

% check: skip runs on the dev box

```powershell
docker restart identity-certbot-renewer
docker logs --follow identity-certbot-renewer
```

Stop following with Ctrl+C once `[certbot] Starting renewal loop every 12 hours.` and the certbot result have
printed. This renews only if the certificate is due.

To test the Cloudflare path without renewing, ask Let's Encrypt's staging server (nothing is replaced, no restart):

% check: skip runs on the dev box

```powershell
docker exec identity-certbot-renewer certbot renew --dry-run --cert-name <name>
```

Expect `Congratulations, all simulated renewals succeeded`.

## 4. Renew before it is due

Only when the current certificate must go now (its key leaked, or it was revoked). Let's Encrypt allows a handful of
certificates for the same name per week, so don't repeat this in a loop.

% check: skip runs on the dev box

```powershell
docker exec identity-certbot-renewer certbot renew --cert-name <name> --force-renewal
```

Certbot saved `reload-identity.sh` as this certificate's renew hook, so the copy and the Identity restart follow by
themselves. Check as in step 1. The new certificate has a new key, but the old certificate is not revoked. For the
shared certificate of the `stack.ps1` hosts, `stack.ps1 certs reissue` does both
([Reissue the shared certificate after a key leak](reissue-the-shared-certificate-after-a-key-leak.md)).

## 5. Replace the Cloudflare token

When the log says the token is wrong or lacks rights (Troubleshooting), whoever runs the Cloudflare account makes a new
API token with the **Edit zone DNS** permission (`Zone:DNS:Edit`) on the zone that holds `identity.codepharm.net`.

1. Find the file the renewer reads; the token goes there, not into the container:

   % check: skip runs on the dev box

   ```powershell
   docker inspect identity-certbot-renewer --format '{{range .Mounts}}{{if eq .Destination "/run/secrets/cloudflare.ini"}}{{.Source}}{{end}}{{end}}'
   ```

   It prints a Docker Desktop path such as `/run/desktop/mnt/host/d/Docker/Builds/cloudflare.ini`, which is
   `D:\Docker\Builds\cloudflare.ini` on Windows.
2. Open that file in an editor and replace the value on its one line,
   `dns_cloudflare_api_token=<token>` (the format of `Servers/cloudflare.ini.template` in Viking). Save it.
3. Restart the renewer (step 3). It reads the file only at start, so without the restart it keeps the old token.
4. Run the dry run of step 3, then delete the old token in Cloudflare.

(recreate-the-renewer)=

## Recreate the renewer

If the container is gone (`docker ps -a` doesn't list it) but its image is there, start it again with the same
compose file and env files as Identity's deploy
([Update the Identity server safely, step 4](update-the-identity-server-safely.md)), naming only the renewer:

% check: skip runs on the dev box

```powershell
$d = 'D:\Docker\Builds\IdentityServer'
$a = '-f', "$d\docker-compose.legacy.yml", '--env-file', "$d\.env.All", '--env-file', "$d\.env.All.Production", '--env-file', "$d\.env.All.Docker"
docker-compose @a up -d --no-build identity-certbot-renewer
```

Its certificates live in the Docker volume `identityserver_identity-letsencrypt`, which outlives the container.

If the image `identity-certbot-renewer:latest` is gone too (`docker image ls identity-certbot-renewer`), build it
from the old source, outside the checkout:

% check: skip runs on the dev box

```powershell
$src = "$env:TEMP\identity-certbot-src"
New-Item -ItemType Directory -Force $src | Out-Null
git -C D:\src\git\Viking archive 9c905e73 Servers/certbot -o "$src\certbot.zip"
Expand-Archive "$src\certbot.zip" $src
docker build -t identity-certbot-renewer:latest "$src\Servers\certbot"
```

Then run the `up -d` above.

## Troubleshooting

| Message in the renewer's log | Cause | Fix |
|---|---|---|
| `Error determining zone_id: 9109 ... (Did you enter a valid Cloudflare Token?)` | The token was deleted, expired or mistyped. | Step 5. |
| `Error determining zone_id: 6003 ...` `(Did you copy your entire API token/key? ...)` | The token in the file is cut short. | Step 5, then check the line has no spaces or quotes. |
| `Error communicating with the Cloudflare API: ... (Does your API token have "Zone:DNS:Edit" permissions?)` | The token can read the zone but not write DNS records. | Step 5 with the **Edit zone DNS** permission. |
| `Unable to determine zone_id for identity.codepharm.net using zone names: ...` | The token is not scoped to that zone. | Step 5, scoped to the zone that holds the name. |
| `[certbot] Cloudflare credentials file not found at /run/secrets/cloudflare.ini.` | The host file of step 5.1 is missing. | Put the file back (step 5.2), then `docker restart identity-certbot-renewer`. |
| `[certbot] LETSENCRYPT_EMAIL and LETSENCRYPT_PRIMARY_DOMAIN are required.` | The env files lost those lines. | Restore `D:\Docker\Builds\IdentityServer\.env.All` from the Identity backup ([Back up the server data](back-up-the-server-data.md)). |
| `[certbot] No running container matched identity-all-services ...` | The renewal worked, but the hook found no Identity container to restart. | `docker restart identityserver-identity-all-services-1`, then step 1. |
| `too many certificates` in a certbot error | Let's Encrypt's weekly limit for this name. | Wait for the date in the message; don't force renewals until then. |
| `[certbot] Canonical certificate is still expired; forcing renewal of lineage <name>.` | The certificate expired before a renewal worked. | Nothing, if the next lines succeed; otherwise fix the cause above. |
| Sign-in fails with a certificate error, the renewer log is clean | Identity is still serving the old certificate. | Step 1; then `docker restart identityserver-identity-all-services-1`. |
