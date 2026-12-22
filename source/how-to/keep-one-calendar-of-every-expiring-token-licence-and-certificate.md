---
page-kind: how-to
sources:
  - "connectomes-deploy:host/example.host.secrets.env at 226e8fa (GITHUB_TOKEN is a classic personal access token; read:packages on servers, write:packages on the publishing machine)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at 226e8fa (Test-DockerHostCertificate: 'cert <name> issued by ..., expires <date> (<n> days)'; FAIL under 14 days, WARN under 30)"
  - "connectomes-deploy:stack.ps1 at 226e8fa (certs status)"
  - "connectomes-deploy:host/example.targets.psd1 at 226e8fa (which hosts take the certificate by push)"
  - "Viking:Servers/certbot/renew-loop.sh and Servers/certbot/docker-compose.yml at f7af95b39 (TLS_MODE letsencrypt, acme-eab, dns-cloudflare, manual; the dns-cloudflare token file is Run/viking-certs/secrets/cloudflare.ini, mounted at /run/secrets/viking-certs)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerStandalone.csproj at f7af95b39 (Duende.IdentityServer 7.3.2)"
  - "Duende.IdentityServer 7.3.2 assembly strings: 'You have a valid license key ... The license expires on {licenseExpiration}.', 'Your IdentityServer license is expired. ... In a future version, license expiration will be enforced after a grace period.'; the key file is a JWT whose payload has an exp claim"
  - "Cloudflare API: GET /client/v4/user/tokens/verify returns result.status (active, disabled, expired) and result.expires_on when the token has one"
  - "GitHub changelog 2021-07-26: API responses carry GitHub-Authentication-Token-Expiration for a token with an expiry"
  - "Microsoft Learn: LOGINPROPERTY (DaysUntilExpiration, PasswordLastSetTime); sys.sql_logins (is_expiration_checked)"
  - "The Duende and Cloudflare date commands were run on a dummy key and a dummy token; the AD, SQL and code-signing commands were not run. No token, licence, certificate, host or account was changed for this page."
---

# Keep one calendar of every expiring token, licence and certificate

List every credential in the deployment that has an end date, read each date with a command that prints only the
date, and put a reminder in one shared calendar well before it, with who renews it and the page to follow.

Most of these expire quietly. A host's registry token only stops the next pull; an expired Cloudflare token only
stops the next certificate renewal, and the certificate itself fails weeks later; an expired service-account password
stops every IIS pool at its next recycle, and annotators can no longer save traced locations and links. One calendar,
read once a month, turns each of these into a planned task.

```{important}
The calendar holds names and dates only: never a token, password, key or licence text. Every command below prints a
date, a status, a count or an account name, never the secret itself.
```

## The calendar

One row per kind. Some kinds have one entry per host or per service: make one calendar entry for each.

| What | Where it is | Read the end date (read-only) | Renews | Page that renews it |
|---|---|---|---|---|
| GitHub pull token, one per Linux host (`GITHUB_TOKEN`, `read:packages`) | The host's {term}`host secrets file` and the deploy account's Docker login | [Check and renew the hosts' registry tokens](check-and-renew-the-hosts-registry-tokens.md), step 1, item 2 (on the host) | The operator, on their own GitHub account | [Check and renew the hosts' registry tokens](check-and-renew-the-hosts-registry-tokens.md) |
| GitHub publish token (`write:packages`) | The machine that publishes images | The same command, on that machine | The person who publishes images | [Release Nornir images](release-nornir-images.md) |
| Docs publishing token (`NORNIR_ORG_GITHUB_IO_DEPLOY_TOKEN`) | A GitHub Actions secret on the Nornir repository | Command C (the owner's token list) | The token's owner | [Set up accounts and tokens](accounts-and-tokens.md), "Less common" |
| Cloudflare API token | The {term}`dev box`'s certificate renewers, `viking-certs` among them; `viking-certs` on a host in `dns-cloudflare` mode | Command A | Whoever runs the Cloudflare account | [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md), part A |
| Duende IdentityServer licence | Each Identity: the dev box's, and any `viking-identity` stack | Command B | The licence holder, from Duende | [Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md) |
| Shared TLS certificate, and its pushed copies | The web host (`viking-certs`), the compute host and the IIS host | `stack.ps1 certs status -Target <host>` on each Linux host; the IIS host from outside: [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), step 1 | `viking-certs`, by itself (in `manual` mode, the operator, with a file from IT); the operator pushes the copies | [Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md); [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md) |
| Dev box certificates: Identity | `viking-certs` on the dev box | `docker exec viking-certs-viking-certs-1 certbot certificates` (the `Expiry Date` line) | `viking-certs`, by itself | [Renew the Identity certificate](renew-the-identity-certificate.md) |
| Dev box certificates: segmentation, section correction, gallery | One certbot renewer container each on the dev box | `docker exec <renewer> certbot certificates` (the `Expiry Date` line); the renewers' names: [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md), "The renewers" | Each renewer, by itself | [Move a dev box service from its own certificate renewer to viking-certs](move-a-dev-box-service-to-viking-certs.md) |
| ACME EAB key (`acme-eab` mode only) | `Run/viking-certs/secrets/` on the web host | No command: ask IT for the end date when they issue it | Pitt IT | [Switch the web host between Let's Encrypt and ACME-EAB](switch-the-web-host-between-lets-encrypt-and-acme-eab.md) |
| Domain {term}`service account` passwords (IIS pools, NAS) | Active Directory; copies in IIS, services, tasks and `.cred` files | {ref}`See when the password expires <see-when-the-password-expires>` (`Get-ADUser`) | The account's owner, with the domain administrator | [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md) |
| NAS share login that is not a domain account | `Run/nornir-net-mounts/secrets/net-creds/*.cred` | No command: ask the NAS owner | The NAS owner | [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md), step 5.5 (the `.cred` files) |
| SQL Server logins (Identity, annotation) | The run envs and the IIS application settings | Command D (the SQL Server owner runs it) | The SQL Server owner | [Rotate a secret](rotate-a-secret.md), "Other secrets" |
| SMTP relay login, if the relay needs one | Identity's `secrets.json`, `Email` section | No command: ask IT | Pitt IT | [Rotate a secret](rotate-a-secret.md), "Other secrets" (edit by hand like the SQL passwords) |
| Viking code-signing certificate | The maintainer's hardware key | Command E | The maintainer, from the certificate authority | [Release a Viking client build](release-a-viking-client-build.md) |

Not on the calendar, because nothing expires on a date or the software replaces it by itself:

- Shared client secrets (`VIKING_<CLIENT>_CLIENT_SECRET`), the dashboard and demo tokens: no end date; rotate them
  after a leak ([Rotate a secret](rotate-a-secret.md)).
- Identity's token-signing keys and data-protection keys: Identity replaces them itself
  ([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md),
  [Rotate Identity's data-protection keys](rotate-identitys-data-protection-keys.md)).
- SSH keys: no end date. Review who holds one when an operator leaves
  ([Take over a host from another operator](take-over-a-host-from-another-operator.md), section 6).
- Let's Encrypt accounts: no end date.

## When to put each reminder

| Kind | Reminder |
|---|---|
| Certificates that renew themselves | 25 days before the end date: by then the renewer has had five days in which to renew (it starts at 30 days left). Check that it did, and push the copies. |
| Tokens and the Duende licence | 30 days before. |
| Domain and SQL passwords | 14 days before, plus the window to change them ([Change an IIS pool account's password](change-an-iis-pool-accounts-password.md), step 3). |
| The code-signing certificate | 60 days before: a new one comes from an outside certificate authority, on its schedule. |

Each entry says what, where (host or service), who renews, and the page. Example:

% check: skip a calendar entry, not a command
```text
Renew: Cloudflare token (dev box renewers). Owner: Cloudflare account holder.
Page: Rotate the Cloudflare token and the Let's Encrypt account, part A.
```

Use a calendar more than one person reads (the lab's shared calendar), so the reminder outlives one person's
mailbox.

## Read the dates each month

1. Run the command in the table for every row and every host.
2. Compare each date with the calendar. Move an entry when a renewal has happened; add one for a new host or service.
3. An entry with no command ("ask IT", "ask the NAS owner"): ask again when the calendar entry comes due.

Also add or move entries the day you renew something, add a host
([Add a new host to the deployment](add-a-new-host-to-the-deployment.md)) or take over from another operator.

## The read commands

### A. Cloudflare token

On the dev box, in PowerShell 7. It reads the token from the renewers' file, asks Cloudflare's own API about it, and
prints only the status and the end date:

% check: skip runs on the dev box
```powershell
$f = 'D:\Docker\Builds\cloudflare.ini'
$t = ((Get-Content -LiteralPath $f | Where-Object { $_ -match '^\s*dns_cloudflare_api_token\s*=' }) -split '=', 2)[1].Trim()
$r = Invoke-RestMethod -Uri https://api.cloudflare.com/client/v4/user/tokens/verify -Headers @{ Authorization = "Bearer $t" } -SkipHttpErrorCheck
Remove-Variable t
if ($r.success) { $r.result | Select-Object status, expires_on } else { $r.errors | Select-Object code, message }
```

A working token prints `active` and its end date. An empty `expires_on` means the token never expires: ask the
account holder to replace it with one that does.

On a host whose `viking-certs` runs in `dns-cloudflare` mode, as the deploy account:

% check: skip runs on the host
```bash
curl -s -H @<(printf 'Authorization: Bearer %s\n' "$(sed -n 's/^[[:space:]]*dns_cloudflare_api_token[[:space:]]*=[[:space:]]*//p' /srv/docker/Run/viking-certs/secrets/cloudflare.ini)") https://api.cloudflare.com/client/v4/user/tokens/verify | jq '.result | {status, expires_on}'
```

### B. Duende licence

The licence key file carries its own end date (the `exp` field). This prints only that date. On the dev box:

% check: skip runs on the dev box
```powershell
$p = (Get-Content -Raw -LiteralPath 'D:\Docker\mounted-configs\IdentityServer\Duende_License.key').Trim().Split('.')[1].Replace('-', '+').Replace('_', '/')
$p += '=' * ((4 - $p.Length % 4) % 4)
[DateTimeOffset]::FromUnixTimeSeconds(([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($p)) | ConvertFrom-Json).exp).UtcDateTime.ToString('yyyy-MM-dd')
Remove-Variable p
```

On a host that runs `viking-identity`:

% check: skip runs on the host
```bash
python3 -c 'import sys,json,base64,datetime; p=open(sys.argv[1]).read().strip().split(".")[1]; print(datetime.datetime.fromtimestamp(json.loads(base64.urlsafe_b64decode(p+"="*(-len(p)%4)))["exp"], datetime.timezone.utc).date())' /srv/docker/Run/viking-identity/secrets/Duende_License.key
```

Check also what the running server loaded: it says so in its log at start. This counts the lines that say the
licence has expired (the lines themselves also print the licence holder's contact, so print only the count):

% check: skip runs on the dev box
```powershell
(docker logs identityserver-identity-all-services-1 2>&1 | Select-String 'license is expired').Count
```

`0` is right. Any other number: the server runs with an expired licence. Sign-in still works (Duende logs an error
and says a later version will enforce the end date after a grace period); put a new key in place with
[Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md), which needs an Identity
restart.

### C. Docs publishing token

The token lives in GitHub Actions, where nobody can read it back. `gh secret list -R jamesra/nornir` shows only
when the secret was last set. The end date is on the owner's token list: on github.com, signed in as the owner,
**Settings > Developer settings > Personal access tokens**, the token named for the docs deploy.

### D. SQL Server logins

The SQL Server owner runs this on the server. It prints the login names, whether the password policy expires them,
and the days left:

% check: skip runs on the SQL Server
```sql
SELECT name, is_expiration_checked,
       LOGINPROPERTY(name, 'DaysUntilExpiration') AS days_left,
       LOGINPROPERTY(name, 'PasswordLastSetTime') AS last_set
FROM sys.sql_logins
WHERE is_disabled = 0;
```

`is_expiration_checked = 0` means the password never expires. Logins that use Windows sign-in (the IIS pools) follow
the domain account instead (the service account row).

### E. Code-signing certificate

On the maintainer's machine, with the hardware key plugged in:

% check: skip needs the hardware key
```powershell
Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Select-Object Subject, NotAfter
```

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| Command A prints `1000 Invalid API Token` or `6003 Invalid request headers` | The token in the file is wrong, deleted or expired, or the line is not `dns_cloudflare_api_token = <token>`. | [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md), part A. |
| Command A prints `expired` or `disabled` | The token can no longer renew certificates. | The same page, part A, today: the next renewal fails. |
| Command B fails with `Get-Content: Cannot find path` or `No such file or directory` | No licence file there, or it is elsewhere. | [Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md), "Which file the server reads". |
| Command B fails in `FromBase64String` or `json` | The file is not a licence key (empty, or a placeholder). | The same page, step 1. |
| Command B prints a date later than today, but the log count is not `0` | The new key is on disk, but Identity has not restarted since. | The same page, steps 3 to 5. |
| `[WARN] cert <name> ...` from `certs status` | Under 30 days left; the renewal is late. | [Read viking-certs' renew log](read-viking-certs-renew-log.md). |
| `[FAIL] cert <name> ... - renew now` or `... - EXPIRED` | Under 14 days, or past the date. | [Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md). |
| A token's end date is the same on two hosts | The two hosts share one token, or two tokens were made the same day. | Give each host its own token with its own date ([Check and renew the hosts' registry tokens](check-and-renew-the-hosts-registry-tokens.md), "The token each host needs"). |
