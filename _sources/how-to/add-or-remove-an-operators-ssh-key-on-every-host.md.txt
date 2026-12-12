---
page-kind: how-to
sources:
  - "connectomes-deploy:lib/StackLib.ps1 at ec3887d (Import-DockerTargets: Import-PowerShellDataFile of <root>/Run/_host/targets.psd1, its Targets table; Invoke-Ssh: SshOptions, then Ssh, then the command)"
  - "connectomes-deploy:host/example.targets.psd1 at ec3887d (Ssh, SshOptions, Os; the Windows target logs in as an administrator whose OpenSSH DefaultShell is pwsh)"
  - "connectomes-deploy:bootstrap-ubuntu.sh at ec3887d (--harden-ssh turns password login off only when authorized_keys is not empty)"
  - "Rehearsal 2026-12-07 on the dev box: the listing loop against a scratch targets.psd1 (three entries, one with SshOptions, one windows) with ssh replaced by an argument printer; ssh-keygen -lf, the grep -vF removal and the PowerShell Add-Content and removal lines on scratch key files under D:/nornir-test-output. No host was contacted and no real key file was touched."
---

# Add or remove an operator's SSH key on every host

Add a new operator's public key to the deploy login of every host in your {term}`targets file`, or remove one, and check
the result on each host.

`stack.ps1 -Target` logs in with the `Ssh` login of each entry in `targets.psd1`. A key in that login's key file can
run any `stack.ps1` command on the host, and on Linux any `docker` command too. So every host gets the same keys,
each key names one person and one machine, and a key leaves every host the day its owner stops deploying.

Which file holds the keys:

| Host | `Os` in `targets.psd1` | Key file of the `Ssh` login |
|---|---|---|
| Ubuntu hosts (web, compute) | `linux` | `~/.ssh/authorized_keys` of the deploy account |
| IIS host | `windows` | `C:\ProgramData\ssh\administrators_authorized_keys` (the login is an administrator; a non-administrator's keys would be in its own `.ssh\authorized_keys`) |

You need a login that already works on every host. Lost the key of a machine that may be in someone else's hands?
Use [Recover from a lost or stolen operator machine](recover-from-a-lost-or-stolen-operator-machine.md) instead: it
starts with this removal and goes on to revoke and rotate. Handing your hosts to someone:
[Hand a host over to another operator](hand-a-host-over-to-another-operator.md).

Placeholders: `D:\Docker` is the {term}`operator machine`'s layout root (use yours), `<host>` a target key, `<login>` its
`Ssh` value.

## 1. Check the public key

The new operator sends you their `.pub` file (how they make it: SSH access in
[Ports and remote access](../reference/ports-and-remote-access.md)). Check it before it goes anywhere:

```powershell
ssh-keygen -lf .\new-operator.pub
```

It prints one line: `256 SHA256:<fingerprint> <comment> (ED25519)`. Check that:

- it is one line, and the file starts with `ssh-ed25519` (a file starting with `-----BEGIN OPENSSH PRIVATE KEY-----`
  is a private key: don't use it, and tell the sender to make a new key pair);
- the comment names the person and the machine (`deploy from <name> <machine>`); you will find the key by it later;
- the fingerprint matches the one the operator reads to you from their own machine, by phone or in person.

Write the fingerprint down. To remove a key, you need its fingerprint or its `.pub` line instead.

## 2. List every host's keys (read-only)

This reads the targets file and prints, for each host, the login and the key file, then the fingerprint and
comment of every key in it. It never prints a key. With `$run = $false` it only prints the `ssh` command it would run
for each host; check those, then set `$run = $true`:

```powershell
$run = $false
$targets = (Import-PowerShellDataFile D:\Docker\Run\_host\targets.psd1).Targets
foreach ($name in $targets.Keys | Sort-Object) {
    $t = $targets[$name]
    $file = '.ssh/authorized_keys'
    if ($t.Os -eq 'windows') { $file = 'C:\ProgramData\ssh\administrators_authorized_keys' }
    Write-Host "==== $name ($($t.Ssh)) $file"
    if ($run) { ssh @($t.SshOptions) $t.Ssh ssh-keygen -lf $file }
    else { Write-Host 'ssh' @($t.SshOptions) $t.Ssh 'ssh-keygen -lf' $file }
}
```

Each host's section lists one line per key. Every comment must belong to a person you can name. Keep this output: it
is the "before" you compare with in step 5.

## 3. Add the key

Log in to each host from the list (`ssh <login>`) and add the `.pub` line there. Keep that session open until
step 5 has passed on that host.

On a Linux host:

1. Check it isn't there already (prints `0`):

   ```bash
   grep -cF '<the key part of the .pub line, after ssh-ed25519>' ~/.ssh/authorized_keys
   ```

2. Add the whole line, in single quotes, then list:

   ```bash
   echo '<the whole .pub line>' >> ~/.ssh/authorized_keys
   ssh-keygen -lf ~/.ssh/authorized_keys
   ```

On the IIS host (its SSH shell is PowerShell 7):

```powershell
$f = 'C:\ProgramData\ssh\administrators_authorized_keys'
Add-Content -Path $f -Value '<the whole .pub line>'
ssh-keygen -lf $f
```

Use `Add-Content` in PowerShell 7. `>>` in Windows PowerShell 5.1 writes the line as UTF-16, which the SSH server
can't read. `Add-Content` keeps the file's permissions (administrators and SYSTEM only).

## 4. Remove a key

Remove by the key itself (the long middle part of the `.pub` line, `<blob>` below), not by the comment: two keys
can share a comment. If you only have the fingerprint, find the line in the step 2 listing and copy its key part
from the host's file.

On a Linux host, back the file up, write it back without that key, then list:

```bash
f=~/.ssh/authorized_keys; b="$f.bak-$(date +%F)"
grep -cF '<blob>' "$f"
cp -p "$f" "$b"
grep -vF '<blob>' "$b" > "$f"
ssh-keygen -lf "$f"
```

`grep -c` must print `1` before you go on. After the last line, the key you are logged in with must still be listed.

On the IIS host:

```powershell
$f = 'C:\ProgramData\ssh\administrators_authorized_keys'
$b = "$f.bak-$(Get-Date -Format yyyy-MM-dd)"
(Select-String -SimpleMatch '<blob>' $f).Count
Copy-Item $f $b
Get-Content $b | Where-Object { -not $_.Contains('<blob>') } | Set-Content $f
ssh-keygen -lf $f
```

Delete the backup after step 5 has passed on that host (`rm "$b"`, or `Remove-Item $b`).

## 5. Check

1. Run the step 2 loop again. Each host lists the added key, or no longer lists the removed one, and everything else
   is as before.
2. **After an add:** the new operator, on their own machine, with their targets file
   ([Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md)):

   ```powershell
   stack.ps1 doctor -Target all
   ```

   Every host's section runs without a password or passphrase prompt (their SSH agent holds the key).
3. **After a removal**, while your session on each host is still open, log in once from a new window to prove your
   own key still works:

   ```powershell
   ssh <login> true
   ```

   If the removed key's owner still has it (a handover, not a loss), they run the same command with that key and get
   `Permission denied (publickey).`
4. Other accounts on a host can hold keys too, and `sudo` or `docker` group members control the host: check them
   with [Take over a host from another operator](take-over-a-host-from-another-operator.md), section 6.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `<file> is not a public key file.` from `ssh-keygen -lf` (step 1) | The file is empty, wrapped onto several lines, or not a key. | Ask for the `.pub` file itself, unedited. |
| `Permission denied (publickey).` for the new operator | The line is not in that host's file, has a typo or a line break, or their agent doesn't hold the key. | Step 2 on that host; compare the fingerprint with step 1. They check their agent with `ssh-add -l`. |
| The new key works on Linux hosts but not on the IIS host | The line went into the login's own `.ssh\authorized_keys`, which an administrator login ignores, or the file was written as UTF-16. | Add it to `C:\ProgramData\ssh\administrators_authorized_keys` with `Add-Content` in PowerShell 7. |
| `Authentication refused: bad ownership or modes for file ...` in the host's `/var/log/auth.log` | The file or `~/.ssh` became writable by others. | `chmod 700 ~/.ssh; chmod 600 ~/.ssh/authorized_keys` |
| You get `Permission denied (publickey).` after a removal | You removed your own key. | In the session you kept open: `cp -p "$b" "$f"` (IIS: `Copy-Item $b $f`), then step 4 again. |
| `grep -c` prints `0` in step 4 | The key is not on this host, or the `<blob>` you copied is incomplete. | Skip the host if step 2 doesn't list it; otherwise copy the whole key part again. |
| `grep -c` prints `2` or more | The same key was added twice. | The removal deletes every copy; go on. |
| `ssh: Could not resolve hostname <name>: ...` in step 2 | The `Ssh` value of that entry is wrong on this machine. | [Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md), troubleshooting. |
