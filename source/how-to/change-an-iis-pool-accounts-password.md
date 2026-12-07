---
page-kind: how-to
sources:
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Servers/ConnectomeODataV4/Web.config
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config
  - connectomes-deploy:stacks/nornir-build/example.net-creds.cred
  - connectomes-deploy:stack.ps1
  - "Microsoft Learn: Application pool identities; processModel identityType values (SpecificUser = 3)"
  - "Microsoft Learn: WAS event IDs 5021, 5057; Win32_Service Change method; Set-ScheduledTask"
  - "Microsoft Learn: Get-ADUser; msDS-UserPasswordExpiryTimeComputed (constructed, follows fine-grained password policies)"
---

# Change an IIS pool account's password

Change the password of the domain account that the IIS application pools run as, and give the new password to every
pool, folder, service and scheduled task that stores it, in one short window, so no volume stops saving or answering.

A volume's pools run as a domain account when its database is on another machine: the connection strings use
Windows sign-in (`Integrated Security`), so the pool's account is what SQL Server sees
([IIS legacy services](../reference/viking/server/deployment/iis_legacy_services.rst)). IIS keeps its own copy of
that account's password. When the password changes in the domain and not in IIS, the running worker processes carry
on until their next recycle (a nightly or idle-timeout restart), then fail to start: the volume stops saving traced
locations and links, and OData and Export stop answering. Doing every step in one window keeps that gap to minutes.

```{important}
Steps 1 and 2 change nothing. Steps 4 to 6 change IIS, services and scheduled tasks and are **untested** as written
here: they follow the Microsoft documentation in `sources:`. Report what happens to the Docs session so the page can
be fixed.
```

Every Windows command runs in PowerShell 7 as administrator on the host named in the step. Never print a password,
`applicationHost.config`, a `web.config` or a `.cred` file: [Rotate a secret](rotate-a-secret.md) has the rules.

(see-when-the-password-expires)=

## See when the password expires (read-only)

Change the password before the domain expires it: an expired password stops every pool on the account at its next
recycle ([A service account is locked or expired](recover-a-locked-or-expired-service-account.md)). On any Windows
computer joined to the domain, with the Active Directory module (RSAT) installed (untested here):

% check: skip needs the domain and the ActiveDirectory module
```powershell
$u = Get-ADUser '<account name>' -Properties PasswordLastSet, PasswordNeverExpires, PasswordExpired, 'msDS-UserPasswordExpiryTimeComputed'
$t = $u.'msDS-UserPasswordExpiryTimeComputed'
[pscustomobject]@{
  Account         = $u.SamAccountName
  PasswordLastSet = $u.PasswordLastSet
  PasswordExpired = $u.PasswordExpired
  PasswordExpires = if ($u.PasswordNeverExpires -or $t -ge [long]::MaxValue) { 'never' } elseif (-not $t) { 'must change at next sign-in' } else { [datetime]::FromFileTime($t) }
  DaysLeft        = if ($t -gt 0 -and $t -lt [long]::MaxValue -and -not $u.PasswordNeverExpires) { [int]([datetime]::FromFileTime($t) - (Get-Date)).TotalDays } else { '' }
}
```

`PasswordExpires` is computed by the domain controller and follows whichever password policy applies to the account
(the domain's, or a fine-grained policy). It reads nothing from IIS and prints no password.

Without the module, `net user <account name> /domain` prints `Password last set` and `Password expires`; on a domain
with fine-grained password policies its date can be wrong, so ask the domain administrator when the two differ.

Put the date in the lab calendar two weeks early, and run this page from step 1 in a quiet window before then.

## 1. Find everything that uses the account (read-only)

Run this on each Windows host that may use the account: the IIS host first, then the annotation SQL Server host and
any other Windows machine that runs jobs for the volumes. Put the account name in the first line, without the domain.

% check: skip runs on the IIS host
```powershell
$account = '<account name, without the domain>'
$match = "(^|\\)$([regex]::Escape($account))(@|$)"   # DOMAIN\name or name@domain, any case

# IIS: pools, "Connect as" folders, anonymous sign-in. Prints where the account is set, never a password.
$config = "$env:windir\System32\inetsrv\config\applicationHost.config"
if (Test-Path $config) {
  [xml]$x = Get-Content $config -Raw
  foreach ($n in $x.SelectNodes('//*[@userName]') | Where-Object { $_.userName -match $match }) {
    $where = @(); $p = $n
    while ($p -and $p.NodeType -eq 'Element') {
      $id = $p.GetAttribute('name'); if (-not $id) { $id = $p.GetAttribute('path') }
      if ($id) { $where = ,"$(if ($p.LocalName -eq 'add') { $p.ParentNode.LocalName } else { $p.LocalName })=$id" + $where }
      $p = $p.ParentNode
    }
    [pscustomobject]@{ Kind = "IIS $($n.LocalName)"; Name = $where -join ' > '; State = '' }
  }
}
# Windows services.
Get-CimInstance Win32_Service | Where-Object StartName -match $match | ForEach-Object {
  [pscustomobject]@{ Kind = 'Service'; Name = $_.Name; State = $_.State }
}
# Scheduled tasks that store a password.
Get-ScheduledTask | Where-Object { $_.Principal.UserId -match $match -and $_.Principal.LogonType -in 'Password', 'InteractiveOrPassword' } | ForEach-Object {
  [pscustomobject]@{ Kind = 'Scheduled task'; Name = "$($_.TaskPath)$($_.TaskName)"; State = $_.State }
}
```

Example output (made-up names):

% check: skip output, not a command
```text
Kind                        Name                                                       State
----                        ----                                                       -----
IIS processModel            applicationPools=RC1
IIS processModel            applicationPools=RC1Annotation
IIS virtualDirectory        site=Default Web Site > application=/RC1/Tiles > virtualDirectory=/
IIS anonymousAuthentication location=Default Web Site/RC1
Scheduled task              \Viking\Nightly report                                     Ready
```

| Kind | What it is | Where to set the password (step 5) |
|---|---|---|
| `IIS processModel` | An application pool's identity | 5.1 |
| `IIS virtualDirectory` | A folder IIS opens as that account (**Basic Settings > Connect as**), for example tiles on a file share | 5.2 |
| `IIS anonymousAuthentication` | The account anonymous visitors run as on that path | 5.2 |
| `Service` | A Windows service that logs on as the account | 5.3 |
| `Scheduled task` | A task set to run whether the user is logged on or not | 5.4 |

On Linux hosts, a NAS share may be mounted with the same account. This prints only the names of the files that name
it (run on each Linux host, in the stack root):

% check: skip runs on a Linux host
```bash
sudo grep -l -i -E '^username=(.*\\)?<account name>$' Run/nornir-net-mounts/secrets/net-creds/*.cred
```

Write the list down, host by host. It is your checklist for step 5. Anything that uses the account and is not on it
will fail at its next start.

## 2. Back up the IIS configuration (read-only for IIS)

Take step 3 of
[Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md)
(`appcmd add backup`). It writes a copy of the configuration with the old password; it changes nothing in IIS.

## 3. Pick the window

Choose a time when nobody is tracing, and tell the annotators that saves may fail for a few minutes. Have every
host from step 1 open in its own session before you go on: the steps from 4 to 6 should take minutes, not hours.

Many failed logons with the old password can lock the account, and a locked account stops every pool on it at once.
That is why everything is changed together, right after the password.

## 4. Change the password in the domain (untested)

The domain administrator, or you if you hold the right, sets the new password on the account. Keep it in your
password manager only. From here on, anything not yet updated fails when it next starts.

## 5. Give the new password to each item (changes IIS; untested)

Ask for the password once per host and keep it in a credential object, not in a command line or history:

% check: skip runs on the IIS host
```powershell
$cred = Get-Credential '<DOMAIN>\<account name>'
```

### 5.1 Application pools

In IIS Manager: **Application Pools >** pool **> Advanced Settings > Identity > ... > Custom account > Set**, type
the account and new password, **OK**. Or, for every pool from step 1:

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
foreach ($pool in '<pool>', '<pool>') {
  Set-ItemProperty "IIS:\AppPools\$pool" -Name processModel -Value @{
    userName = $cred.UserName; password = $cred.GetNetworkCredential().Password; identityType = 3 }   # 3 = SpecificUser
  Restart-WebAppPool $pool
}
```

The restart makes each pool sign in with the new password now, while you are watching, rather than at its next
recycle.

### 5.2 Folders and anonymous sign-in

In IIS Manager, for each `virtualDirectory` row: select the application, **Basic Settings > Connect as > Specific
user > Set**. For each `anonymousAuthentication` row: select the path, **Authentication > Anonymous Authentication >
Edit > Specific user > Set**.

### 5.3 Windows services

In `services.msc`: the service **> Properties > Log On**, type the new password twice, **OK**, then restart the
service. Or:

% check: skip runs on the host from step 1
```powershell
$svc = Get-CimInstance Win32_Service -Filter "Name='<service>'"
(Invoke-CimMethod -InputObject $svc -MethodName Change -Arguments @{
  StartName = $cred.UserName; StartPassword = $cred.GetNetworkCredential().Password }).ReturnValue
Restart-Service '<service>'
```

`0` means the password was stored; any other number is a failure (the codes are in the `Win32_Service` `Change`
documentation).

### 5.4 Scheduled tasks

% check: skip runs on the host from step 1
```powershell
Set-ScheduledTask -TaskPath '<task path>' -TaskName '<task name>' -User $cred.UserName -Password $cred.GetNetworkCredential().Password
```

### 5.5 Linux `.cred` files

On each Linux host whose file step 1 listed: `sudoedit` the file, replace the `password=` line, save, then restart the
stack that mounts it (`stack nornir-build restart`). Don't `cat` the file.

When every host is done: `Remove-Variable cred`.

## 6. Check (read-only)

1. On the IIS host, steps 1, 2 and 4 of [Check the IIS host's health](check-the-iis-host.md): every pool is
   `Started`, every volume answers `200`, and no WAS event 5021 or 5057 is newer than your change.
2. Each service from step 1 is `Running` (`Get-Service '<service>'`).
3. Each scheduled task: run it once (`Start-ScheduledTask`) if that is safe, or wait for its next run, then
   `(Get-ScheduledTaskInfo -TaskPath '<task path>' -TaskName '<task name>').LastTaskResult` is `0`.
4. Open a volume in Viking and save one small edit ([Check the services each day](check-the-services-each-day.md)).
5. Run step 1 again a day later: the same list, and the account is not locked.

To undo, the domain administrator sets the old password back; nothing in IIS needs restoring.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| A pool starts, then stops; System log WAS event 5021 or 5057 (`The identity of application pool ... is invalid`) | The pool still holds the old password, its identity was reset by hand, or the pool was restored on a new host whose keys can't read the stored password | Step 5.1 for that pool, then `Start-WebAppPool <pool>`. |
| `503` on every application of one pool | IIS stopped the pool after repeated logon failures | As above. |
| `Error 1069: The service did not start due to a logon failure.` | The service holds the old password | Step 5.3. |
| `Set-ScheduledTask : The user name or password is incorrect.` | The password typed into `Get-Credential` is wrong, or the domain has not replicated it yet | Wait a minute, run `Get-Credential` again, repeat step 5.4. |
| `mount error(13): Permission denied` on a Linux host | A `.cred` file still holds the old password | Step 5.5. |
| The account locks again after it was unlocked | Something not on your list still uses the old password | Run step 1 on every Windows host again; the domain administrator can read which computer the failed logons come from. |
| HTTP 500 from OData or the annotation server with `Login failed for user` in the event log | The pool runs, but the account has no rights in SQL Server | Not a password problem: the SQL Server administrator checks the account's login on the volume's database. |

<!-- media wanted: an IIS Manager screenshot of Advanced Settings > Identity > Custom account > Set, from a test host
     with a made-up account name. -->
