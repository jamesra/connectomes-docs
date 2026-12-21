---
page-kind: how-to
sources:
  - "Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs (key folder /app/DataProtectionKeys in Docker, %LOCALAPPDATA%/Viking/IdentityServer/DataProtectionKeys outside it; ProtectKeysWithCertificate with the TLS certificate; no key lifetime or revocation set, so ASP.NET Core's defaults apply)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityAuthentication.cs (application name VikingIdentityServer, cookie .AspNet.SharedVikingIdentity)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs ('Deleting IdentityServer signing key {Kid} because its data-protection key is not in the key ring.')"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs and Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs (both apps register the same key ring; Duende key management left at its default)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (STACK_DATA_DIR/DataProtectionKeys mounted at /app/DataProtectionKeys)"
  - "Dev box:D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml (D:/src/git/Viking/Servers/IdentityServer/DataProtectionKeys mounted at /app/DataProtectionKeys)"
  - "Viking:Servers/IdentityServer/DataProtectionKeys/.gitignore (*.xml)"
  - "ASP.NET Core data protection defaults: 90-day key lifetime, a new key made about 2 days before the current one expires, expired keys kept for reading, key ring re-read about every 24 hours"
  - "Read-only checks on the dev box, 2026-12-07: creation and expiry dates of the key files (not their contents); issuer and management log lines of 2026-11-22 09:56 UTC ('An exception occurred while processing the key element', 'Unable to retrieve the decryption key.', 'Creating key'); the certificate's notBefore (2026-11-22 08:57 UTC); 'Unprotect ticket failed' lines on 2026-11-23 to 2026-11-25"
---

# Rotate Identity's data-protection keys

Check Identity's key ring, know when it rotates by itself, and replace it on purpose when it may have leaked, with
what each does to people's sign-ins.

The {term}`key ring` is a folder of ASP.NET Core data-protection keys. Identity's issuer (port 5001) and management
site (port 4001) share it: it encrypts the sign-in cookie `.AspNet.SharedVikingIdentity`, the links in confirmation
and password-reset e-mails, and Identity's stored signing keys and grants. Why the TLS certificate is tied to it:
[Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md), "What the key ring protects, and what wraps it".

Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7 against the working Identity
([Which Identity](update-the-identity-server-safely.md#which-identity)). Steps 1 and 2 only read. Step 3 signs
everyone out.

```{warning}
The key files are secrets. Never print one (`Get-Content`, `cat`), copy one into a shared folder or commit one. Key
files written before Identity wrapped its keys with the certificate are not encrypted at all. The commands below read
only each file's dates.
```

## Where the key ring is

| Identity | Folder on the host | In the container |
|---|---|---|
| Working Identity on the dev box | `D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys` (git ignores `*.xml` there) | `/app/DataProtectionKeys` |
| `viking-identity` stack | `<root>/Data/viking-identity/DataProtectionKeys` ([Host layout](../reference/host-layout.md)) | `/app/DataProtectionKeys` |
| Identity run outside Docker (debugging) | `%LOCALAPPDATA%\Viking\IdentityServer\DataProtectionKeys` | |

Each key is one `key-<id>.xml` file. A `revocation-*.xml` file, if present, revokes keys.

## What rotates by itself

| Event | What happens to the ring | What people see |
|---|---|---|
| A key reaches 90 days | About 2 days before, Identity writes a new key and starts encrypting with it. The old key stays in the folder and still decrypts. | Nothing. |
| Identity restarts with a different certificate private key (a renewal; certbot makes a new private key at each one) | Keys wrapped with the old certificate can't be read. Identity logs the error and writes a new key at once. | Their cookie can't be read: browser applications show the login page again. Older e-mail links fail. Services may refuse older tokens (see "What people see after a rotation"). |
| The folder is lost or emptied | Identity starts a new ring. | The same as a certificate change. |

The dev box went through the second row on 2026-11-22: the certificate renewed at 08:57 UTC, Identity restarted at
09:56, both apps logged `An exception occurred while processing the key element` and each wrote a new key, and
`Unprotect ticket failed` lines followed over the next days as people came back.

## 1. List the keys

Read the dates only:

% check: skip runs on the dev box
```powershell
$ring = 'D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys'
Get-ChildItem $ring -Filter key-*.xml | ForEach-Object {
    $k = ([xml](Get-Content -Raw $_.FullName)).key
    [pscustomobject]@{
        Id      = $k.id
        Created = $k.creationDate
        Expires = $k.expirationDate
        Wrapped = [bool]$k.SelectSingleNode('.//*[local-name()="encryptedSecret"]')
    }
} | Sort-Object Created | Format-Table
Get-ChildItem $ring -Filter revocation-*.xml | Select-Object Name, LastWriteTime
```

Expect at least one key whose `Expires` is in the future and `Wrapped` is `True`. Two keys made in the same second
are normal: the issuer and the management site each made one at the same start. Expired keys stay; leave them.

## 2. Check that Identity can read them

Look at the last start. In the issuer's log (path: [Find and read Identity's log files](find-and-read-identitys-log-files.md)):

% check: skip runs on the dev box
```powershell
docker exec identityserver-identity-all-services-1 sh -c "grep -h -A1 -E 'processing the key element|Creating key|Deleting IdentityServer signing key' /app/identity-standalone/IdentityServerApiLogs*.json | cut -c1-160 | tail -n 20"
```

| Line | Meaning |
|---|---|
| Nothing | Every key was read; no new key was needed. |
| `Creating key {<id>} with creation date ...` alone | A scheduled new key (the 90-day row above). |
| `[ERR] An exception occurred while processing the key element '<key id="<id>" .../>'` with `Unable to retrieve the decryption key.` on the next lines | That key was wrapped with a certificate Identity no longer has. Anything it protected is unreadable; people sign in again. |
| `Deleting IdentityServer signing key <kid> because its data-protection key is not in the key ring.` | Identity deleted an automatic signing key it could no longer read and made a new one. Tokens keep working: the TLS certificate signs them, and the automatic keys are published but unused ([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md)). |

## 3. Replace the key ring on purpose

Only when the key files may have been copied by someone who should not have them (a leaked backup, a lost disk). The
code has no way to revoke one key, so the whole ring is replaced. Not run by the writer of this page: read it through
before the window.

1. Plan a window and tell people they will be signed out
   ([Plan a maintenance window](plan-a-maintenance-window.md), [Tell users about a change](tell-users-about-a-change.md)).
2. Take the backups in [Update the Identity server safely, step 2](update-the-identity-server-safely.md), including
   the key folder. They let you go back if the start fails; keep them encrypted, and delete them once step 6
   passes if the reason was a leak.
3. Stop Identity: `docker stop identityserver-identity-all-services-1`.
4. Move the key files out of the folder into the encrypted backup location (keep the folder itself and its
   `.gitignore`):

   % check: skip changes the dev box key ring
   ```powershell
   $ring = 'D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys'
   $out = '<encrypted folder>\DataProtectionKeys-' + (Get-Date -Format yyyyMMdd-HHmm)
   New-Item -ItemType Directory $out | Out-Null
   Move-Item "$ring\key-*.xml", "$ring\revocation-*.xml" $out -ErrorAction SilentlyContinue
   ```

5. Start Identity: `docker start identityserver-identity-all-services-1`. It waits for SQL Server, then starts.
6. Check:
   - Step 1 lists one or two new keys with today's date, `Wrapped` `True`.
   - Step 2 shows `Creating key` and, if older signing keys existed, `Deleting IdentityServer signing key`.
   - Sign in at `https://identity.codepharm.net:4001/` and open **Users & Access > My Access**; open a volume in Viking
     ([Check the services each day, step 4](check-the-services-each-day.md)).

On a `viking-identity` stack host the same steps apply with the stack's folder, `stack.ps1 viking-identity down`
and `stack.ps1 viking-identity up`.

## What people see after a rotation

After step 3, a certificate change or a lost folder; not after a scheduled 90-day key.

| Who | What they see | What to tell them |
|---|---|---|
| People on the management site or any browser application that signs in through Identity | The login page again. The issuer and management logs show `Identity.Application was not authenticated. Failure message: Unprotect ticket failed` at `[INF]`. | Sign in once. |
| Someone with an unanswered confirmation or password-reset e-mail | The link no longer works. | Ask for a new e-mail ([Manage users and permissions](manage-users-and-permissions.md)). |
| Viking desktop and VikingAU users | After step 3 or a lost folder: nothing, because the certificate that signs their tokens is unchanged. After a certificate change: services refuse the token they have (`IDX10503` in the service's log) for up to an hour, and the IIS annotation service may refuse new tokens for up to 12 hours ([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md), Troubleshooting). | Sign in again after a certificate change. |
| Galleries and the review site | Their own page session may continue, but calls with the old token fail until the person signs in again (the issuer logs `Token active: false`). | Sign out and in. |

Accounts, groups and volume grants are not touched: they live in the Identity database, not in the ring. What each
log line means: [Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Identity does not start: `Data Protection requires the SSL certificate to encrypt keys at rest outside local Development.` | It found no certificate to wrap new keys with. | Fix the certificate mount ([Renew the Identity certificate](renew-the-identity-certificate.md)), then start again. |
| `Unprotect ticket failed` for the same person over and over, right after a successful password | The issuer and the management site read different rings (a wrong `DataProtectionKeys` mount). | Compare the mounts: `docker inspect identityserver-identity-all-services-1 --format '{{json .Mounts}}'`; both apps run in this one container and must see one folder. |
| Everyone signed out with no planned change | A certificate renewal followed by a restart (the second row of "What rotates by itself"). | Nothing to repair. Next time, [tell users before the renewal](tell-users-before-an-identity-certificate-renewal.md). Ending these sign-outs needs the code change on [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md), Options, option 4. |
| Step 5 fails and you must go back | | Stop Identity, put the moved files back into the folder, start it. People who signed in during the window sign in again. |
