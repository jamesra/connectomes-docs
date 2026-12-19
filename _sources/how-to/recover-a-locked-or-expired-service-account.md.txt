---
page-kind: how-to
sources:
  - connectomes-docs:source/how-to/change-an-iis-pool-accounts-password.md
  - connectomes-docs:source/how-to/check-the-iis-host.md
  - connectomes-docs:source/how-to/accounts-and-tokens.md
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - connectomes-deploy:stacks/nornir-build/example.net-creds.cred
  - "Microsoft Learn: Get-ADUser (LockedOut, PasswordExpired, AccountExpirationDate, msDS-UserPasswordExpiryTimeComputed)"
  - "Microsoft Learn: security events 4625 (Status/Sub Status codes), 4740 (Caller Computer Name), 4771"
  - "Microsoft Learn: WAS events 5021, 5057; SQL Server errors 18486, 18487, 18488"
---

# A service account is locked or expired

A runbook for the moment a volume stops saving or answering because a service account can't sign in: find which
account and why, stop whatever keeps trying the wrong password, have it unlocked, then bring the services back.

One domain account usually runs every IIS pool of the volumes whose databases are on another machine
([Change an IIS pool account's password](change-an-iis-pool-accounts-password.md) explains why). When that account
is locked or expired, every pool on it stops at its next restart: annotators can't save traced locations and links,
and OData and Export stop answering. What was already saved is safe; ask annotators to stop tracing until step 6
passes.

```{important}
Steps 1 to 3 change nothing. Steps 4 to 6 are done by, or with, the domain administrator, change accounts, IIS or
services, and are **untested** as written here: they follow the Microsoft documentation in `sources:`. Report what
happens to the Docs session so the page can be fixed. Never print a password, `applicationHost.config`, a
`web.config` or a `.cred` file ([Rotate a secret](rotate-a-secret.md)).
```

## Symptoms

| Where | What you see | Page step |
|---|---|---|
| Viking | Saves fail for every annotator of one or more volumes | 1 |
| IIS host, System log | WAS event 5021 or 5057: `The identity of application pool <pool> is invalid` | 1 |
| IIS host, browser | `503` on every application of the pools that use the account | 1 |
| Windows service | `Error 1069: The service did not start due to a logon failure.` | 1 |
| Linux host | `mount error(13): Permission denied` for a NAS share | 1 |
| SQL Server log or a service log | `Login failed for user '<login>' because the account is currently locked out. The system administrator can unlock it.` (error 18486), or `... Reason: The password of the account has expired.` (18487) | The SQL Server row in step 2 |

## 1. Find which account (read-only)

On the IIS host, [Check the IIS host's health](check-the-iis-host.md) steps 1 and 4 list the stopped pools and the
5021/5057 events. Read each stopped pool's account:

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
Get-ChildItem IIS:\AppPools | Where-Object state -ne 'Started' |
  Select-Object name, state, @{ n = 'Account'; e = { $_.processModel.userName } } | Format-Table -AutoSize
```

An empty `Account` means the pool runs as its built-in identity and this page is not the cause.

## 2. Find why (read-only)

Ask Windows for the account's state. On any Windows computer joined to the domain, with the Active Directory module
(RSAT) installed (untested here):

% check: skip needs the domain and the ActiveDirectory module
```powershell
Get-ADUser '<account name>' -Properties LockedOut, lockoutTime, LastBadPasswordAttempt, BadLogonCount,
  PasswordExpired, PasswordLastSet, 'msDS-UserPasswordExpiryTimeComputed', AccountExpirationDate, Enabled |
  Select-Object Name, Enabled, LockedOut, LastBadPasswordAttempt, BadLogonCount, PasswordExpired, PasswordLastSet,
    @{ n = 'PasswordExpires'; e = { [datetime]::FromFileTime($_.'msDS-UserPasswordExpiryTimeComputed') } },
    AccountExpirationDate
```

Without that module, `net user <account name> /domain` shows `Account active`, `Account expires`, `Password last set`
and `Password expires`, but not every lockout.

The failed sign-ins on the IIS host say the same thing, and need no domain tools (Security log, administrator;
untested here):

% check: skip runs on the IIS host
```powershell
Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4625; StartTime = (Get-Date).AddDays(-1) } -MaxEvents 200 |
  Where-Object { $_.Properties[5].Value -eq '<account name>' } |
  Group-Object { '{0:X8}' -f $_.Properties[9].Value } | Select-Object Count, Name
```

`Name` is the 4625 event's Sub Status:

| Sub Status | Account state | Go to |
|---|---|---|
| `C000006A` | Wrong password: something holds an old one | Step 3, then 4 |
| `C0000234` | Locked out | Step 3, then 4 |
| `C0000071` | Password expired | Step 5 |
| `C0000193` | Account expired | Step 4 (the administrator extends it) |
| `C0000072` | Account disabled | Step 4 (ask why it was disabled before enabling it) |

Other accounts the services use, and where each goes wrong:

| Account | Symptom | Fix |
|---|---|---|
| NAS share account in a Linux host's `.cred` file | `mount error(13): Permission denied` | The storage administrator unlocks it; then step 5.5 of [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md) if the password changed. |
| SQL Server login (Identity, annotation databases) | Errors 18486, 18487, 18488 | The SQL Server administrator unlocks the login or sets a new password; then [Rotate a secret](rotate-a-secret.md) for the stacks that hold it. |
| GitHub token on a host | `denied` from `docker pull ghcr.io/...` | Not an account lock: [Set up accounts and tokens](accounts-and-tokens.md), step 2. |

## 3. Find who still uses the old password (read-only)

Do this **before** the account is unlocked. A locked account that is unlocked while something still tries an old
password locks again within minutes, and every pool goes down with it.

1. Run step 1 of [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md) on every Windows
   host that may use the account, and the `.cred` search on each Linux host. That is the list of everything that
   stores the password.
2. Ask the domain administrator which computers the failed sign-ins come from: lockout event 4740 on the domain
   controllers names the `Caller Computer Name`, and Kerberos event 4771 the client address. A computer on their list
   that is not on yours is the culprit: often a forgotten scheduled task, a mapped drive or an old remote desktop
   session signed in as the account.
3. Was the password changed recently (`PasswordLastSet` from step 2)? Then everything on your list that was not
   updated still holds the old one.

## 4. Unlock or re-enable (domain administrator; untested)

The order matters:

1. Stop each culprit from step 3 that you can't fix yet (stop the pool, service or task, sign out the session), so it
   stops trying.
2. The domain administrator unlocks the account (or extends its expiry date, or enables it). You don't need the
   password for this, and it doesn't change.
3. If the password is unchanged and nothing on your list was wrong, go to step 6.
4. If an item on your list holds an old password, give it the current one: step 5 of
   [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md), for that item only.

## 5. Password expired: change it everywhere (untested)

An expired password can only be replaced. Follow [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md)
from step 2 to the end, in one window; its step 1 list is the one you made in step 3 here.

## 6. Start the services and check (changes IIS and services; untested)

1. Start the pools that IIS stopped (`Start-WebAppPool <pool>`) and the services that failed (`Start-Service <name>`);
   on a Linux host, `stack.ps1 nornir-build restart -Target compute` remounts the shares.
2. Step 6 of [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md): every pool `Started`,
   every volume answers, one small save from Viking.
3. An hour later, run step 2's `Get-ADUser` again: `LockedOut` is `False` and `BadLogonCount` has not grown.

## Prevent the next one

- Put the account's password expiry date in the lab calendar two weeks early
  ([Change an IIS pool account's password](change-an-iis-pool-accounts-password.md#see-when-the-password-expires)),
  and change the password with that page before it expires.
- Ask the domain administrator what the domain's lockout threshold is, and tell people never to sign in to a
  computer with the service account.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| The account locks again minutes after the unlock | Something not on the step 3 list still uses the old password | Step 3.2: the 4740 `Caller Computer Name`. |
| Pools start, then stop again with WAS event 5057 | The pool itself holds the old password | Step 5.1 of [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md). |
| `Get-ADUser : The term 'Get-ADUser' is not recognized` | The Active Directory module is not installed | Install RSAT, or use `net user <account name> /domain`, or ask the domain administrator. |
| `Get-WinEvent : No events were found that match the specified selection criteria.` | No failed sign-ins on this host in the last day, or auditing of failed logons is off | Ask the domain administrator for the 4740 and 4771 events. |
| Pools run, but OData or the annotation server answers 500 with `Login failed for user` | The account signs in to Windows but has no rights in SQL Server | Not a lock: the SQL Server administrator checks the account's login on the volume's database. |
