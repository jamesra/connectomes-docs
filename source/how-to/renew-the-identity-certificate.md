---
page-kind: how-to
sources:
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/cloudflare.ini.template
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
  - "Dev box, read-only: docker ps; the mounts of identityserver-identity-all-services-1 and viking-certs-viking-certs-1; D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml; the viking-certs log and its certbot certificates output; D:/Docker/Run/viking-certs/ (viking-certs.run.env without its secrets, compose.workstation.yaml)"
---

# Renew the Identity certificate, and fix a failed renewal

Check that the TLS certificate of the working Identity (`identity.codepharm.net`) is current, renew it by hand when
needed, and get the automatic renewal working again when it fails.

If the certificate expires, Viking, the segmentation galleries and every service refuse to talk to Identity, so
nobody can sign in or open a volume. It renews by itself; this page is for when it doesn't.

This page is about the Identity on the [dev box](../reference/host-layout.md#dev-box). The certificate of the
`stack.ps1` hosts is renewed by `viking-certs` too ([Troubleshoot the server hosts](troubleshoot-server-hosts.md),
"Certificates and DNS"); the dev box runs its own copy of that container.

## How it renews

The container `viking-certs-viking-certs-1` (compose project `viking-certs`) renews one certificate for
`identity.codepharm.net` and `corrections.codepharm.net`. Certbot names it `codepharm.net`; below it is `<name>`. The
container:

1. at start, and then every 12 hours (`TLS_RENEW_INTERVAL_HOURS`), runs certbot. Certbot renews only when fewer than
   30 days are left;
2. proves to Let's Encrypt that it controls the names with a DNS-01 challenge: it writes a TXT record in the
   Cloudflare zone, using the Cloudflare API token in `D:\Docker\Builds\cloudflare.ini` (mounted read-only at
   `/run/secrets/cloudflare.ini`). No port has to be open for this;
3. publishes the certificate to `D:\Docker\Certs\<name>\` (`fullchain.pem`, `privkey.pem`, `cert.pfx` and others).
   Identity mounts that folder read-only at `/certs` and loads `/certs/<name>/fullchain.pem` and
   `/certs/<name>/privkey.pem`;
4. restarts every running container labelled `viking.tls-reload=true`, because Identity reads the certificate only at
   start. Identity carries that label, so sign-in is down while it restarts (the first minute or so; the container
   reports `healthy` once it is fully up).

Its compose files are `D:\src\git\Viking\Servers\certbot\docker-compose.yml` and
`D:\Docker\Run\viking-certs\compose.workstation.yaml`, with the settings in
`D:\Docker\Run\viking-certs\viking-certs.run.env`. That env file holds a contact address; leave it unprinted in
chats and tickets. The old per-service renewer for Identity no longer exists.

Every command below runs on the dev box, in PowerShell 7. The Cloudflare token is a secret:
never print the `cloudflare.ini` file, paste it into chat or put it in a log.

## 1. Check the certificate

% check: skip runs on the dev box

```powershell
docker exec viking-certs-viking-certs-1 certbot certificates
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
docker logs --timestamps --tail 100 viking-certs-viking-certs-1
```

Normal, after each check: `[viking-certs] certbot certonly (dns-cloudflare) for identity.codepharm.net,corrections.codepharm.net as lineage <name>.`,
`Certificate not yet due for renewal; no action taken.` and `[viking-certs] Certificate unchanged.` After a renewal:
`[viking-certs] Published <name> to /certs/<name>` and `[viking-certs] Restarting identityserver-identity-all-services-1 to load the new certificate.`
A failure ends in `[viking-certs] Cycle failed; retrying in 10 minutes.`; the lines above it give the cause (the
Troubleshooting table, and [Read viking-certs' renew log](read-viking-certs-renew-log.md)). Certbot's full log is
`D:\Docker\Logs\viking-certs\letsencrypt.log`.

## 3. Run a check now

Restart the container. At start it repeats its start checks and runs certbot:

% check: skip runs on the dev box

```powershell
docker restart viking-certs-viking-certs-1
docker logs --follow viking-certs-viking-certs-1
```

Stop following with Ctrl+C once the certbot result and `[viking-certs] Certificate unchanged.` (or `Published`) have
printed. This renews only if the certificate is due.

## 4. Renew before it is due

Only when the current certificate must go now (its key leaked, or it was revoked). Let's Encrypt allows a handful of
certificates for the same name per week, so don't repeat this in a loop. Everyone is signed out when Identity
restarts ([Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md)).

**Untested on the dev box**; it follows `renew-loop.sh` (the reissue run of `stack.ps1 certs reissue`, which the dev
box does not have):

% check: skip runs on the dev box

```powershell
docker exec -e TLS_REISSUE=1 viking-certs-viking-certs-1 bash /opt/identity-certbot/renew-loop.sh --once
```

It copies the published files to `D:\Docker\Certs\<name>\previous-<UTC stamp>\`, issues a certificate with a new
key, publishes it, restarts the labelled containers and revokes the old certificate. Check as in step 1.

## 5. Replace the Cloudflare token

When the log says the token is wrong or lacks rights (Troubleshooting), whoever runs the Cloudflare account makes a new
API token with the **Edit zone DNS** permission (`Zone:DNS:Edit`) on the zone that holds `identity.codepharm.net`.

1. Open `D:\Docker\Builds\cloudflare.ini` in an editor and replace the value on its one line,
   `dns_cloudflare_api_token=<token>` (the format of `Servers/cloudflare.ini.template` in Viking). Save it.
2. Restart the container (step 3) to check at once; it copies the file at each check.
3. When step 2's log shows no Cloudflare error, delete the old token in Cloudflare.

(recreate-the-renewer)=

## Recreate the renewer

If the container is gone (`docker ps -a` doesn't list it), start it again from its compose files. Its certificates
live in the Docker volume `viking-certs_letsencrypt` and in `D:\Docker\Certs`, which outlive the container:

% check: skip runs on the dev box

```powershell
$r = 'D:\Docker\Run\viking-certs'
docker compose -p viking-certs -f D:\src\git\Viking\Servers\certbot\docker-compose.yml -f "$r\compose.workstation.yaml" --env-file "$r\viking-certs.run.env" up -d
```

## Troubleshooting

| Message in the renewer's log | Cause | Fix |
|---|---|---|
| `Error determining zone_id: 9109 ... (Did you enter a valid Cloudflare Token?)` | The token was deleted, expired or mistyped. | Step 5. |
| `Error determining zone_id: 6003 ...` `(Did you copy your entire API token/key? ...)` | The token in the file is cut short. | Step 5, then check the line has no spaces or quotes. |
| `Error communicating with the Cloudflare API: ... (Does your API token have "Zone:DNS:Edit" permissions?)` | The token can read the zone but not write DNS records. | Step 5 with the **Edit zone DNS** permission. |
| `Unable to determine zone_id for identity.codepharm.net using zone names: ...` | The token is not scoped to that zone. | Step 5, scoped to the zone that holds the name. |
| `[viking-certs] Cloudflare credentials file not found at /run/secrets/cloudflare.ini.` | The host file `D:\Docker\Builds\cloudflare.ini` is missing. | Put the file back (step 5.1), then restart the container. |
| `[viking-certs] Could not restart identityserver-identity-all-services-1.` | The restart failed after the certificate was published. | `docker restart identityserver-identity-all-services-1`, then step 1. |
| `[viking-certs] No running container carries viking.tls-reload=true; nothing to restart.` | Identity was not running when the files changed. | Start Identity; it reads the new files at start. |
| `too many certificates` in a certbot error | Let's Encrypt's weekly limit for this name. | Wait for the date in the message; don't force renewals until then. |
| Sign-in fails with a certificate error, the log is clean | Identity is still serving the old certificate. | Step 1; then `docker restart identityserver-identity-all-services-1`. |
