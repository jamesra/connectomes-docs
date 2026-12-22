---
page-kind: how-to
sources:
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/cloudflare.ini.template
  - "Dev box, read-only: docker ps; the mounts of viking-certs-viking-certs-1; D:/Docker/Run/viking-certs/compose.workstation.yaml"
---

# Rotate the Cloudflare token and the Let's Encrypt account

Replace the Cloudflare API token that the [dev box](../reference/host-layout.md#dev-box)'s certificate renewers share, and change or replace their
Let's Encrypt accounts, without a gap in certificate renewal and without showing either secret.

If a renewer can't renew, its service's certificate expires and Viking, the galleries or the corrections service
refuse the connection. Renewal of one renewer is described in
[Renew the Identity certificate](renew-the-identity-certificate.md); this page is about the two things the renewers
hold in common.

Every command runs on the dev box, in PowerShell 7. The `stack.ps1` hosts use `viking-certs`
instead; see the last section.

## The renewers

Four containers on the dev box each renew one certificate, with certbot and a DNS-01 check through Cloudflare:

| Container | Compose file | Env files |
|---|---|---|
| `viking-certs-viking-certs-1` (Identity and corrections names) | `D:\src\git\Viking\Servers\certbot\docker-compose.yml` and `D:\Docker\Run\viking-certs\compose.workstation.yaml` | `D:\Docker\Run\viking-certs\viking-certs.run.env` |
| `segmentation-certbot-renewer` | `D:\Docker\Builds\SegmentationServer\docker-compose.legacy.yml` | `.env` there |
| `section-correction-certbot-renewer` | `D:\src\git\Viking\docker-compose.yml` | `D:\Docker\Builds\SectionCorrectionService\.env.Docker` |
| `annotation-gallery-certbot-renewer` | `D:\src\git\Sam2Trainer\docker\compose.cursor-dev.yaml` | Sam2Trainer `docker\.env` and its extra env files |

List them, and the name each certificate is for:

% check: skip runs on the dev box

```powershell
$renewers = docker ps -a --filter name=certbot-renewer --filter name=viking-certs-viking-certs --format '{{.Names}}'
foreach ($c in $renewers) { "$c " + (docker exec $c sh -c 'echo $LETSENCRYPT_PRIMARY_DOMAIN $LETSENCRYPT_ADDITIONAL_DOMAINS $TLS_HOSTNAMES; ls /etc/letsencrypt/renewal') }
```

Each line ends with the renewer's certificate name (`<name>.conf`); `<name>` below is that name.

What they share and what they don't:

- **One Cloudflare token.** All four mount the same file, `D:\Docker\Builds\cloudflare.ini`, as
  `/run/secrets/cloudflare.ini`, and copy it at start. Changing the file changes it for all four, after a restart.
- **Four Let's Encrypt accounts.** Each renewer keeps its own account key in its own `*-letsencrypt` Docker volume
  (`/etc/letsencrypt/accounts`). Each renewal file names the account it renews with (`account = <id>` in
  `/etc/letsencrypt/renewal/<name>.conf`).
- **The contact address** is `LETSENCRYPT_EMAIL` in each legacy renewer's env files and `TLS_EMAIL` in `viking-certs.run.env`. Certbot uses it only when it registers
  an account; changing it later changes nothing at Let's Encrypt (part B does).

Never print `cloudflare.ini`, an env file or anything under `/etc/letsencrypt/accounts`.

## A. Replace the Cloudflare token

Do this when the token leaked, is about to expire, or a renewer's log shows a Cloudflare error
([Renew the Identity certificate, Troubleshooting](renew-the-identity-certificate.md)).

1. Whoever runs the Cloudflare account creates a new API token with the **Edit zone DNS** permission
   (`Zone:DNS:Edit`), limited to the zone that holds the renewers' names. Nothing else.
2. Check that every renewer reads the same file:

   % check: skip runs on the dev box

   ```powershell
   foreach ($c in $renewers) { "$c " + (docker inspect $c --format '{{range .Mounts}}{{if eq .Destination "/run/secrets/cloudflare.ini"}}{{.Source}}{{end}}{{end}}') }
   ```

   Each line should end in `/d/Docker/Builds/cloudflare.ini` (Docker Desktop's name for
   `D:\Docker\Builds\cloudflare.ini`). A renewer that names another file needs that file changed too.
3. Open `D:\Docker\Builds\cloudflare.ini` in an editor and replace the value on its one line,
   `dns_cloudflare_api_token=<token>` (the format of `Servers/cloudflare.ini.template` in Viking). Save it. Don't use
   the terminal: the token would land in the shell history.
4. Restart the renewers. Each copies the file again at start and runs a renewal check; it renews only a certificate
   that is due:

   % check: skip runs on the dev box

   ```powershell
   foreach ($c in $renewers) { docker restart $c }
   ```

5. Test the new token on each renewer against Let's Encrypt's staging server (nothing is replaced, nothing restarts):

   % check: skip runs on the dev box

   ```powershell
   foreach ($c in $renewers) {
       $name = docker exec $c sh -c 'basename $(ls /etc/letsencrypt/renewal/*.conf) .conf'
       "== $c"; docker exec $c certbot renew --dry-run --cert-name $name 2>&1 | Select-String 'simulated renewals|Error|failed'
   }
   ```

   Expect `Congratulations, all simulated renewals succeeded` for each.
6. Delete the old token in Cloudflare.

## B. Change the Let's Encrypt contact address

1. In each renewer's env files (the table above), set `LETSENCRYPT_EMAIL=<new address>` in an editor. Use a group
   mailbox, not a person's.
2. Update the accounts that already exist:

   % check: skip runs on the dev box

   ```powershell
   $mail = '<new address>'
   foreach ($c in $renewers) { "== $c"; docker exec $c certbot update_account --email $mail --no-eff-email -n }
   ```

   Each prints `Your e-mail address was updated to <new address>.`
3. Recreate each renewer with its compose file and env files, so the new value is in its environment for any future
   registration. For `viking-certs`:
   [Renew the Identity certificate, Recreate the renewer](renew-the-identity-certificate.md#recreate-the-renewer).

## C. Replace a Let's Encrypt account key

Only when an account key leaked (a copy of a `*-letsencrypt` volume or its backup went where it shouldn't). Whoever
holds the key can revoke that renewer's certificates. Certificates issued under the old account stay valid; the next
renewal uses the new one.

Do one renewer at a time. Set `$c` to its name, then:

1. Write down the current account and register a new one. Certbot refuses to register while an account exists, so
   the old one is moved aside for a moment:

   % check: skip runs on the dev box

   ```powershell
   $c = '<renewer>'
   $mail = '<group mailbox>'
   docker exec -e MAIL=$mail $c sh -c '
     A=/etc/letsencrypt/accounts/acme-v02.api.letsencrypt.org/directory; H=/etc/letsencrypt/accounts-hold
     old=$(ls $A); mkdir -p $H; mv $A/$old $H/
     certbot register --agree-tos --no-eff-email -m "$MAIL" -n || { mv $H/$old $A/; exit 1; }
     new=$(ls $A); echo "old=$old new=$new"
     sed -i "s/^account = .*/account = $new/" /etc/letsencrypt/renewal/*.conf
     grep "^account" /etc/letsencrypt/renewal/*.conf'
   ```

   The last line must show the new id. Renewals now use the new account.
2. Deactivate the old account at Let's Encrypt. With two accounts present certbot asks which one, so the new one is
   held aside while the old one is deactivated:

   % check: skip runs on the dev box

   ```powershell
   docker exec $c sh -c '
     A=/etc/letsencrypt/accounts/acme-v02.api.letsencrypt.org/directory; H=/etc/letsencrypt/accounts-hold
     new=$(sed -n "s/^account = //p" /etc/letsencrypt/renewal/*.conf)
     mv $A/$new $H/; mv $H/* $A/
     certbot unregister -n
     mkdir -p $A; mv $H/$new $A/; rmdir $H
     certbot show_account | grep "Account URL"'
   ```

   Expect `Account deactivated.`, then one `Account URL`. `certbot unregister` also deletes the old key files.
3. Check renewal with the new account. A dry run uses the staging server and its own account, so it doesn't test this;
   the next real renewal does. Watch the renewer's log at that time
   ([Renew the Identity certificate, step 2](renew-the-identity-certificate.md)), or, if the certificate must be proven
   now, force one renewal (`certbot renew --cert-name <name> --force-renewal`; Let's Encrypt limits how often).

The register, hold-aside and deactivate sequence was checked against Let's Encrypt's staging server in a throwaway
container of the renewer image (certbot 2.10); it has not been run on the live renewers.

## On `stack.ps1` hosts

The web host's `viking-certs` renews by HTTP-01 (`TLS_MODE=letsencrypt`) or ACME with an account key
(`acme-eab`) and then needs no Cloudflare token. A `viking-certs` in `dns-cloudflare` mode uses one: part A applies
to it as to the old renewers. Its contact address is `TLS_EMAIL` in `Run/_host/host.env`
([Accounts and tokens](accounts-and-tokens.md)), and its account lives in the stack's `letsencrypt` volume. Parts B
and C apply inside it (`docker compose -p viking-certs exec viking-certs sh`), except that an `acme-eab` account must
be registered with the EAB key (`--server`, `--eab-kid`, `--eab-hmac-key`). Not tested there.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `There is an existing account; registration of a duplicate account with this command is currently unsupported.` | `certbot register` with an account already present. | Part C, step 1 moves it aside first. |
| `Select the appropriate number [1-2] then [enter]` then `EOFError` | Two accounts present; certbot asks which one and `-n` can't answer. | Hold one aside (part C, step 2). |
| `Account at /etc/letsencrypt/accounts/... does not exist` during renewal | The renewal file names an account that was removed. | Point `account =` at the account that is there (part C, step 1). |
| `Could not find an existing account for server ...` | The account folder was moved and not put back. | Move it back from `/etc/letsencrypt/accounts-hold`. |
| `Error determining zone_id: 9109 ...` | The renewer still has the old or a wrong token. | Part A, steps 3 and 4. |
| `Error communicating with the Cloudflare API: ... (Does your API token have "Zone:DNS:Edit" permissions?)` | The token lacks the DNS edit right. | A new token with **Edit zone DNS** (part A). |
