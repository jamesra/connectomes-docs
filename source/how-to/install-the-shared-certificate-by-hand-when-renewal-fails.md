---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at 4d388f1 (Invoke-CertsTool: certs manual runs Install-DockerHostCertificate with TLS_KEY_GID, then Restart-TlsReloadContainers -CertDir, list only on Windows; refuses without TLS_CERT_NAME or VIKING_DOMAIN; certs status; certs push)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at 4d388f1 (Install-DockerHostCertificate: its checks and messages; on Linux staged files installed by Get-CertificateInstallShell's root container, previous-<stamp>/ backup, key files 640 with TLS_KEY_GID; 'Installing into <dir> failed ...'; the TLS_MODE=manual reminder; Restart-TlsReloadContainers: only containers that mount the certificate folder or a parent, 'Not restarted (they don't mount ...)')"
  - "connectomes-deploy:lib/StackLib.ps1 (Get-CertificateHostnames: TLS_HOSTNAMES or every VIKING_HOSTNAME_*, plus names.d/*.names)"
  - "Viking:Servers/certbot/renew-loop.sh at f8dddf017 (publish_lineage keeps a published certificate whose notBefore is later than the lineage's, 'Keeping the published certificate ...', after a failed or a successful certbot run; acme_cycle; manual_cycle and publish_manual: TLS_MANUAL_POLL_SECONDS 300, derives cert.pem, chain.pem, cert.pfx, appends the cross-certificates and restarts the labelled containers when the files changed; the start line mode=... cert=...)"
  - "Viking:Servers/certbot/docker-compose.yml (TLS_MODE default manual, TLS_MANUAL_POLL_SECONDS)"
  - "connectomes-docs:source/reference/viking/server/deployment/tls.rst (Modes, Cross-certificates, Switching modes)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (ConfigureSigningCredentials: Identity signs tokens with its TLS certificate; no other server signs with it)"
  - "Step 5's install over root-owned files: the owner's WSL Ubuntu test for connectomes-deploy 4d388f1 (root-owned and 0:<gid> 640 files replaced, key 640, backup kept, staging removed). The other steps follow the code; no live certificate, container or host was touched."
---

# Install the shared certificate by hand when renewal fails

Put a certificate you obtained yourself on the web host, keep `viking-certs` from overwriting it, push it to the
other hosts, and go back to automatic renewal later.

Use this when the web host's renewals fail (`stack.ps1 certs status` shows `[WARN]` or `[FAIL] ... - renew now`) and
you can't fix the cause before the certificate expires, or when your IT department issues the certificate. Fix the
renewal itself when you can:
[Recover from an expired certificate on one host, step 3](recover-from-an-expired-certificate-on-one-host.md). How
the files travel: [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md).

The working Identity on the dev box has its own certificate and renewer; this page doesn't cover it
([Renew the Identity certificate](renew-the-identity-certificate.md)).

Commands run on the web host in the layout root (`/srv/docker`, written `<root>`) unless a step says otherwise.
`<name>` is `TLS_CERT_NAME` (the domain unless set). Every option is in
[stack.ps1 commands](../reference/stack-commands.md).

```{warning}
A new certificate has a new private key. The Identity on the web host (`viking-identity`) signs its tokens with
that key, so when it restarts with the new one, **everyone signed in through that Identity is signed out**
([Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md) says
why). The working Identity on the dev box signs with its own certificate; its users stay signed in. If people sign in
through the web host's Identity, post a notice before step 4 ([Tell users about a change](tell-users-about-a-change.md)).
```

The private key unlocks every service's traffic. Never print it, paste it into chat or a ticket, or e-mail it. Every
command below reads only the certificate, which is public.

## Why switch the renewer to manual mode

`viking-certs` never replaces a published certificate with an older one of its own, so a certificate you install
stays even while its renewals fail. Switch it to `manual` anyway (step 3), for two reasons:

- In `manual` mode the renewer finishes your files within 5 minutes: it adds the cross-certificates that old gRPC
  clients, among them the released Viking client, need ([TLS](../reference/viking/server/deployment/tls.rst),
  Cross-certificates), rebuilds `cert.pfx`, and restarts the TLS services so they load the result.
- In `letsencrypt` or `acme-eab` mode, the first renewal that works replaces your certificate at once, at whatever
  hour that happens, and signs out the web host's Identity users. In `manual` mode you choose that moment (step 7).

## 1. List the names the certificate must cover (read-only)

```bash
openssl x509 -in /srv/docker/Certs/<name>/fullchain.pem -noout -subject -enddate -ext subjectAltName
cat /srv/docker/Data/viking-certs/names.d/*.names
```

The certificate must cover every name `stack.ps1` expects: `TLS_HOSTNAMES` when set in `host.env`, otherwise every
`VIKING_HOSTNAME_*`, plus each name in `names.d` (segmentation models). `certs manual` refuses one that misses a name
(step 4). A wildcard covers one level only ([Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md)).

## 2. Get the certificate

Ask your certificate issuer (your IT department, or any ACME client you run elsewhere) for a certificate with every
name from step 1, an RSA key, and the issuer's intermediate chain. You need three PEM files:

| File | Holds | Notes |
|---|---|---|
| `<name>.crt` | The certificate | PEM text (`-----BEGIN CERTIFICATE-----`). Convert DER or PFX first. |
| `<name>.key` | The private key | Unencrypted PEM. |
| `<name>-chain.pem` | The intermediate certificates | Without it gRPC clients and the Viking desktop client refuse the connection. |

If the issuer wants a signing request, make the key and request on the web host, so the key never leaves it.
Put one `DNS:` entry per name from step 1:

```bash
mkdir -m 700 ~/cert-in && cd ~/cert-in
openssl req -new -newkey rsa:2048 -nodes -keyout <name>.key -out <name>.csr \
  -subj "/CN=<first name>" -addext "subjectAltName=DNS:<first name>,DNS:<second name>"
```

Send only `<name>.csr`. Put the certificate and chain you get back in `~/cert-in` too. If the issuer made the key,
copy all three files into `~/cert-in` with `scp` and `chmod 600 ~/cert-in/*`.

Check the certificate before going on (dates and names, not the key):

```bash
openssl x509 -in ~/cert-in/<name>.crt -noout -subject -issuer -enddate -ext subjectAltName
```

## 3. Switch the renewer to manual mode

1. In `<root>/Run/_host/host.env`, note the current `TLS_MODE` line, then set:

   ```text
   TLS_MODE=manual
   ```

   A `TLS_MODE` line in `Run/viking-certs/viking-certs.run.env` wins over `host.env`; change it there if it has one.

2. Recreate the renewer so it reads the new mode:

   ```bash
   stack.ps1 viking-certs restart
   stack.ps1 viking-certs logs -Tail 20
   ```

   The first line after the restart reads `[viking-certs] mode=manual cert=<name> ...`. Nothing else changes: the
   renewer keeps the current files and restarts nothing.

## 4. Install the certificate

At the time you announced:

```bash
stack.ps1 certs manual -Cert ~/cert-in/<name>.crt -Key ~/cert-in/<name>.key -Chain ~/cert-in/<name>-chain.pem
```

It changes nothing when a check fails (see Troubleshooting). When the checks pass, it:

1. writes the new files and `cert.pfx` (for IIS) to a private staging folder in your home folder, then a throwaway
   root container copies the old files to `Certs/<name>/previous-<stamp>/` and moves the new ones in, so files the
   renewer made root-owned are no obstacle. With `TLS_KEY_GID` set, the key files get that group and mode 640;
2. prints `Installed <name> (<names>), expires <date> (<n> days), chain: <n> cert(s).`, a reminder to set
   `TLS_MODE=manual` (done in step 3), and `Previous files saved to ...`;
3. restarts the containers labelled `viking.tls-reload=true` that mount the certificates folder
   (`Restarting: <names>`), Identity among them; it lists the labelled ones it leaves alone. Everyone signed in
   through the web host's Identity is signed out now.

Within 5 minutes the renewer sees the new files, rebuilds `cert.pem`, `chain.pem` and `cert.pfx` from them with the
cross-certificates, and restarts the same containers once more, so they load the finished files. Its log shows
`[viking-certs] manual mode: new PEMs in /certs/<name> (notAfter=...)`. The second restart costs a few seconds per
service and no second sign-out.

## 5. Check the web host

```bash
stack.ps1 certs status
```

Normal: `[OK  ]` on the `cert <name> issued by '...', expires <date> (<n> days)` line and
`[OK  ] certificate covers all <n> hostnames`. Then delete your working copies: `rm -r ~/cert-in`. Keep the issued
files where your certificate issuer or password safe keeps them, not on the host.

## 6. Push to the other hosts

From the dev box, as after any renewal:
[Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md),
steps 3 to 5.

```powershell
stack.ps1 certs push -From web
```

For the IIS host, finish with [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md),
steps 2 to 4.

## 7. Go back to automatic renewal

A hand-installed certificate is not renewed. Put a reminder in the calendar for 30 days before it expires, and go
back to automatic renewal before then:

1. Fix the cause of the failed renewals ([Read viking-certs' renew log](read-viking-certs-renew-log.md)).
2. Put the `TLS_MODE` line from step 3 back in `host.env`.
3. At a time you announced, `stack.ps1 viking-certs restart`, then `stack.ps1 viking-certs logs -Follow`.

| The log shows | Meaning |
|---|---|
| `[viking-certs] Published <name> to /certs/<name> (notAfter=...).` and `Restarting <container> ...` lines | The renewal worked and replaced your certificate; the web host's Identity signs its users out again. Push it (step 6). |
| `[viking-certs] certbot failed; ...`, then `Keeping the published certificate (issued <date>); the lineage's is older (<date>).` | The renewal still fails; your certificate stays. Fix the cause, or set `TLS_MODE=manual` again (step 3). |
| `Keeping the published certificate ...` without a failure | The renewer's own certificate is not due yet; it renews, and replaces yours, when it is. |

## Troubleshooting

| Message from `certs manual` | Cause | Fix |
|---|---|---|
| `Certificate SAN (<names>) does not cover: <names>. Ask the issuer for a SAN/wildcard cert, or set TLS_HOSTNAMES to the names this cert should serve.` | A name from step 1 is missing. | Ask the issuer again with every name. Narrow `TLS_HOSTNAMES` only for a name no service uses any more. |
| `Certificate and key do not match (or key format unsupported): ...` | The key belongs to another request, or is in a format .NET can't read. | Use the key made with the request. |
| `The private key is encrypted. Decrypt it first (openssl pkey -in key.pem -out key.dec.pem).` | The issuer sent a password-protected key. | Decrypt it in `~/cert-in`, then delete the encrypted copy. |
| `<file> contains no PEM certificate (convert DER/PFX first: ...)` | The certificate is DER or PFX. | Convert it as the message says. |
| `Certificate expired on <date>` or `Certificate is not valid until <date>` | Wrong file, or the host's clock is wrong. | Check the dates in step 2; for the clock see [Clock sync on the hosts](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md). |
| `Installed certificate expires later (<date>) than the new one (<date>). Use -Force to replace it anyway.` | The folder holds a certificate that lasts longer. | Check you have the right file. Add `-Force` only when the installed one is the one to replace. |
| `WARNING: No intermediate certificates supplied (-Chain). ...` | No chain file. | Run again with `-Chain`. |
| `Installing into <folder> failed (exit <n>); the old files are untouched unless the rename step ran.` | The throwaway root container could not run: Docker is down, or the `alpine:3.20` image can't be pulled. | Check `docker ps` works for you, then run it again. |
| `TLS_CERT_NAME (or VIKING_DOMAIN) must be set in host.env` | Run on a machine whose `host.env` isn't the web host's (the dev box). `certs manual` is not for the dev box. | Run it on the web host. |

| What you see later | Cause | Fix |
|---|---|---|
| A renewal replaced the certificate, and signed out the web host's Identity users, at an hour you did not choose | The renewer still ran in `letsencrypt` or `acme-eab` mode: a `TLS_MODE` line in `viking-certs.run.env` won, or step 3's restart was skipped. | Push the new certificate (step 6); it is valid. Do step 3 next time. |
| `[viking-certs] manual mode: waiting for /certs/<name>/fullchain.pem and privkey.pem (stack.ps1 certs manual).` | `TLS_CERT_NAME` differs between `host.env` and the renewer's run env, so they look at different folders. | Make them the same. |
| `[viking-certs] openssl could not write cert.pfx (does privkey.pem match fullchain.pem?).` | The folder holds a key and certificate that don't match (a half-finished copy). | Install again with `certs manual`, which checks the pair. |
