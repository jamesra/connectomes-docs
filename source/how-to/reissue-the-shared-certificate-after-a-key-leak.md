---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at c515bc0 (image check before reissue; Invoke-CertsTool: certs reissue takes TLS_MODE from the viking-certs environment, refuses an empty or manual mode with 'certs reissue needs TLS_MODE letsencrypt, acme-eab or dns-cloudflare in host.env ...'; compose run --rm -e TLS_MODE -e TLS_REISSUE=1 <service> --once, then up -d; the 'Reissued with a new key ...' line; remote dispatch with -Target; certs push, push -From, -Target)"
  - "Viking:Servers/certbot/renew-loop.sh at 5982a2f84 (TLS_REISSUE honoured only with --once, exit 2 in manual mode; reissue_cycle: backup to /certs/<name>/previous-<UTC stamp>/, certonly --force-renewal --new-key, publish_lineage reissue, restart_labelled, revoke_old with reason superseded, first as the account, then with --key-path; a refusal is logged and the run exits 0; nothing revoked unless the new certificate was published; the backup is removed when certbot fails)"
  - "Viking:Documentation/source/deployment/tls.rst at 5982a2f84 (stack.ps1 certs reissue)"
  - "Viking:deploy/stacks.psd1 (viking-certs is built on the host from VIKING_REPO_ROOT_HOST)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (Identity carries viking.tls-reload)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Install-DockerHostCertificate for certs manual: the same previous-<stamp>/ layout; Send-DockerHostCertificate for certs push)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers77-*): viking-certs built from Viking Servers/certbot at 5982a2f84 against a Pebble test CA (validation switched off), restarting only a container with a rehearsal-only label. A first issue, then TLS_REISSUE=1 --once twice: each saved the published files to previous-<stamp>/, issued a new certificate with a new key, published it, restarted the labelled container, then revoked the old certificate ('Reissue: old certificate revoked.'). With the old certificate revoked by hand first, both revoke attempts failed ('Certificate has already been revoked.') and the run logged the WARNING line below and exited 0. With the authority unreachable it logged the certbot-failed line, removed its backup folder and exited 1. In manual mode it exited 2 with the message below. stack.ps1 itself, the push and the IIS steps were not run (no hosts)."
---

(reissue-the-shared-certificate-after-a-key-leak)=

# Reissue the shared certificate after a key leak

Get a new certificate with a new private key for the `stack.ps1` hosts now, revoke the old one, and copy the new one
to every host.

Every `stack.ps1` host sends the same certificate ([How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md)).
Whoever holds its private key can pose as your Identity, annotation and segmentation services to anyone whose
traffic they can reach, and read the passwords and tokens sent to them, until the certificate expires or is revoked.
So when the key may have left your hosts (a lost {term}`operator machine` with a copy, a backup in the wrong place, a key
pasted somewhere), replace the certificate at once; don't wait for the next renewal.

In the commands, `<root>` is the host's `NORNIR_DOCKER_USER_ROOT` ([Host layout](../reference/host-layout.md)),
`<name>` is `TLS_CERT_NAME` and `<domain>` your domain. They run on the dev box in PowerShell 7, as in
[Deploy and update stacks](deploy-and-update-stacks.md); on the web host itself, leave out `-Target web`.

```{warning}
**Everyone is signed out.** Identity signs tokens with the certificate's key and unwraps its key ring with it. When
`viking-certs` publishes the new certificate it restarts Identity with every other labelled container; browser
sign-ins, e-mailed links and the tokens Viking holds stop working, and services may refuse tokens for up to an hour
(`IDX10503`, [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md)).
Accounts, groups and grants are not touched. After a leak, don't wait for a quiet hour: reissue, then post the
notice ([Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md),
step 3).
```

(reissue-which-page)=

## Which page to use

| The certificate | Use |
|---|---|
| The shared certificate of the `stack.ps1` hosts, `TLS_MODE` `letsencrypt`, `acme-eab` or `dns-cloudflare` | This page |
| The same, `TLS_MODE=manual` (you got it as files from an issuer) | Ask the issuer to revoke it and to issue a new one for a new key, then install it with `stack.ps1 certs manual` ([Install the shared certificate by hand](install-the-shared-certificate-by-hand-when-renewal-fails.md)) and go on at [Push it](#reissue-push) |
| The working Identity on the dev box (`identity.codepharm.net`, renewed by the dev box's own `viking-certs`) | [Renew the Identity certificate](renew-the-identity-certificate.md), step 4 |

(reissue-before)=

## Before you start

1. **Read the mode.** `TLS_MODE` in `<root>/Run/_host/host.env` on the web host (the host that issues; the compute
   host runs `manual` and only receives copies). `certs reissue` uses that mode and refuses `manual` or an empty one.
2. **Update the renewer image.** `viking-certs` is built on the host from its Viking checkout, and only an image from
   Viking `dev` at 5982a2f84 or later knows how to reissue. With an older image `certs reissue` stops before it
   touches the certificate (see [Troubleshooting](#reissue-troubleshooting)). If you are not sure, rebuild it from
   the pushed code:

   ```powershell
   stack.ps1 viking-certs rebuild -Target web -Sync
   ```

   This restarts only the renewer; it issues nothing unless the certificate is due.
3. **Check the push works.** `targets.psd1` on the dev box lists the compute host and the IIS host with
   `CertPush = $true`, and SSH to each works without a password. Between the reissue and the push those hosts send
   the revoked certificate, and clients that check revocation refuse them.
4. **Let's Encrypt limits** (`letsencrypt`, `dns-cloudflare`): the authority issues only a few certificates for the
   same set of names per week. Run this once; don't repeat it in a loop.

## 1. Reissue

```powershell
stack.ps1 certs reissue -Target web
```

It runs the renewer once with the host's mode, then `up -d` for the `viking-certs` stack. The renewer's lines print
in your console. A good run, in order:

```text
[viking-certs] mode=acme-eab cert=<name> names=... out=/certs/<name> staging=0 reissue=1
[viking-certs] Reissue: saved the current files (/certs/<name>) to /certs/<name>/previous-20261207-224250.
[viking-certs] certbot certonly (acme-eab, reissue with a new key) for ... as lineage <name>.
Renewing an existing certificate for ...
Successfully received certificate.
[viking-certs] Published <name> to /certs/<name> (notAfter=...).
[viking-certs] Restarting <container> to load the new certificate.
[viking-certs] Reissue: revoking the old certificate (<SHA-256 fingerprint>).
Congratulations! You have successfully revoked the certificate that was located at /certs/<name>/previous-20261207-224250/cert.pem.
[viking-certs] Reissue: old certificate revoked.
Reissued with a new key (acme-eab); the old certificate was revoked unless the log says the issuer refused. Previous files: Certs/<name>/previous-<stamp>/. Push it to the other hosts: stack.ps1 certs push (from the dev box: stack.ps1 certs push -From <this target>).
```

What it did, in this order:

1. Copied the published files to `<root>/Certs/<name>/previous-<UTC stamp>/` (the same folder `certs manual` uses).
2. Asked the authority for a new certificate with a new private key, due or not.
3. Published it in `<root>/Certs/<name>/` with the usual file modes (`TLS_KEY_GID`), and restarted every container
   on the web host labelled `viking.tls-reload=true`, Identity among them. `viking-proxy` reads the new files at its
   next connection.
4. Revoked the old certificate (reason "superseded"), first as the {term}`ACME` account, then signed with the old key.
   Nothing is revoked unless the new certificate was published.

If the line `Reissue: revoking` is missing, see [Troubleshooting](#reissue-troubleshooting).

(reissue-push)=

## 2. Push it to the other hosts

At once, because the compute host and the IIS host still send the old, now revoked, certificate:

```powershell
stack.ps1 certs push -From web
```

Then finish on the IIS host and check every name as after any renewal:
[Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md),
step 5.2 (remove the old certificate from the IIS store), step 5.3 (recycle the IIS annotation service's pool, which
reads Identity's keys at most every 12 hours), then step 3 (every name sends the web host's new fingerprint).
A fetch from the web host goes through a temporary folder on the dev box, removed after the push.

## 3. Deal with the old files

`previous-<stamp>/` holds the leaked key and the old certificate. Keep it until the old certificate is revoked: a
revocation by hand needs it. Once it is revoked, the folder is of use only to whoever has the key; delete it on the
web host:

% check: skip runs on the web host
```bash
sudo rm -r -- <root>/Certs/<name>/previous-<stamp>
```

A `certs-relay-*` folder or a copy of `Certs/<name>/` anywhere else (an operator machine, a backup) holds the same
old key; it is harmless once the certificate is revoked, but delete it too.

(reissue-refused)=

## If the authority refused the revocation

The run still succeeds and the new certificate is in place, but the old one stays valid until it expires. The log
says:

```text
[viking-certs] WARNING: the CA did not revoke the old certificate (<fingerprint>); the new one is published. Revoke it at the CA by hand if it must not stay valid. Old files: /certs/<name>/previous-<stamp>.
```

The certbot lines above it give the authority's reason (for example `Certificate has already been revoked.`, which
needs nothing more). To revoke by hand:

- **`letsencrypt` or `dns-cloudflare`:** run certbot in the renewer, signed with the old key:

  ```powershell
  stack.ps1 viking-certs exec -Target web -- certbot revoke --non-interactive --no-delete-after-revoke --cert-path /certs/<name>/previous-<stamp>/cert.pem --key-path /certs/<name>/previous-<stamp>/privkey.pem
  ```

  Expect `Congratulations! You have successfully revoked the certificate ...`.
- **`acme-eab`:** ask your IT department, which runs the account with the authority, to revoke it. Give them the
  serial number, which `openssl x509 -in <root>/Certs/<name>/previous-<stamp>/cert.pem -noout -serial` prints.

(reissue-troubleshooting)=

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `certs reissue needs TLS_MODE letsencrypt, acme-eab or dns-cloudflare in host.env (it is 'manual'). For a manual certificate, get a new key and certificate from the issuer and use certs manual.` | The host's certificate comes as files from an issuer, or you ran it on the compute host. | Run it on the web host; for a manual certificate, see [Which page to use](#reissue-which-page). |
| `[viking-certs] TLS_REISSUE=1 needs an ACME mode (letsencrypt, acme-eab, dns-cloudflare); in manual mode install the new certificate with stack.ps1 certs manual.` | The same, seen by the renewer (exit 2). | The same. |
| `The viking-certs image on this host does not support reissue (no TLS_REISSUE in renew-loop.sh). Rebuild it from Viking dev 5982a2f84 or later (stack.ps1 viking-certs rebuild), then retry.` | The host's `viking-certs` image is older than the reissue support. Nothing was changed. | [Before you start](#reissue-before), step 2, then run `certs reissue` again. |
| `[viking-certs] certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host). The published certificate is unchanged and nothing was revoked.` | The authority refused or could not be reached (DNS, port 80, the {term}`EAB` account, the Cloudflare token). The backup folder is removed again. | Read `<root>/Logs/viking-certs/letsencrypt.log`; the renewer's messages are in [Read the viking-certs renew log](read-viking-certs-renew-log.md). Fix the cause and run it again. |
| `too many certificates` in a certbot error | Let's Encrypt's weekly limit for this set of names. | Wait for the date in the message. Until then the leaked key stays valid: revoke the old certificate by hand ([above](#reissue-refused)) so it can't be misused. |
| `[viking-certs] WARNING: the new certificate reuses the old private key (is reuse_key set in renewal/<name>.conf?).` | The renewer's certbot settings keep the key: the new certificate has the leaked key, so the leak is not fixed. | Ask the deployment owner to remove `reuse_key`, then run `certs reissue` again. |
| `[viking-certs] Reissue: publishing the new certificate failed (rc <n>); the old one was not revoked. Old files: ...` | The new files could not be written into `Certs/<name>/`. | Check the disk and the folder's owner on the web host, then run it again. |
| `[viking-certs] Reissue: the old certificate (<fingerprint>) has expired; not revoking it.` | Nothing to revoke. | Nothing. |
| Users are signed out, or services log `IDX10503` | The expected effect of the new key. | [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md). |

## Related pages

- [Recover from a lost or stolen operator machine](recover-from-a-lost-or-stolen-operator-machine.md)
- [Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md)
- [TLS](../reference/viking/server/deployment/tls.rst)
