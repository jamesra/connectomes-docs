---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at 626ce0f (Invoke-OnTargets: '==== <key> (<Ssh>) ====', Stacks used only by `all` with -Images load (Send-ImagesToTarget) and -Images ghcr (pull first when Stacks is not empty), 'WARNING: [<key>] exit <n>', 'Unknown target'; Sync-TargetRepos: git pull --ff-only in each Repos path, '[<host>] git sync of <path> failed (exit <n>)'; Get-HostStackKeys: a host's `all` is its own NORNIR_DOCKER_HOST_STACKS; Show-Targets; Show-List: ThisHost column and 'Layout root:' line; Invoke-Doctor: host/os and layout root lines, one [<stack>] line per stack in NORNIR_DOCKER_HOST_STACKS, \"stack '<stack>' in NORNIR_DOCKER_HOST_STACKS is not in any registry\")"
  - "connectomes-deploy:lib/StackLib.ps1 at 626ce0f (Import-DockerTargets: Import-PowerShellDataFile of <root>/Run/_host/targets.psd1; Get-RemotePwshCommand: Os picks pwsh -Command with '/' or pwsh -File with '\\'; Get-DockerHostLayout: <root>/Run/_host/host.env)"
  - "connectomes-deploy:lib/DotEnv.ps1 at 626ce0f (Parse-NornirEnvLine: KEY=VALUE, spaces around '=', one pair of quotes stripped, later line wins)"
  - "connectomes-deploy:host/example.targets.psd1 and host/example.host.env at 626ce0f (the fields; *_REPO_ROOT_HOST keys)"
  - "Rehearsal 2026-12-07 on the dev box: a scratch operator layout under D:/nornir-test-output (Initialize-DockerHost.ps1 -Role operator -Root, NORNIR_DOCKER_USER_ROOT set for the process only) with a targets file of three .invalid hosts (one windows, one with SshOptions): stack.ps1 targets, doctor, doctor -Target all and list -Target all (each stopped at DNS with exit 255), list -Target <unknown key>; the step 4 script with $run = $false, then with ssh replaced by a function returning canned host.env lines; the grep -E and Select-String patterns on a scratch host.env; the step 5 fingerprint. No host was contacted."
---

# Check that every operator machine's targets file agrees with the hosts

Compare the `Os`, `Root`, `Stacks` and `Repos` of each entry in your `targets.psd1` with what each host really has,
read-only, and make every {term}`operator machine`'s file agree.

Each operator machine keeps its own `<root>/Run/_host/targets.psd1`
([Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md)). When a stack is added
to or retired from a host, a checkout moves or a host is rebuilt, the host changes but the files on the operator
machines don't. Nothing warns: a stale entry deploys old code or the wrong images without an error. Run this check
after any such change, before a handover, and once a month.

The host is right and the file follows it. Only `Ssh`, `SshOptions` and `Tunnels` may differ between operators
(your own login alias or port forwards).

What `-Target` does with each field, and what a wrong value does:

- **`Os`** picks the remote command: `pwsh -Command` with `/` paths (`linux`) or `pwsh -File` with `\` paths
  (`windows`). Wrong: every command on that host fails.
- **`Root`**: the host runs `<Root>/stack.ps1`. Wrong: every command fails with "not recognized".
- **`Stacks`** is read only by `all` with `-Images load` (which images to send) and `-Images ghcr` (pull first only
  when `Stacks` is not empty). What `all` deploys is always the host's own `NORNIR_DOCKER_HOST_STACKS`. Wrong: `load`
  sends the wrong images; with an empty list, `ghcr` skips the pull and deploys the images already on the host, after the warning
  `-Images ghcr: target '<key>' has no Stacks in targets.psd1, so no images are pulled or sent there.`
- **`Repos`**: `-Sync` runs `git pull --ff-only` in exactly these paths before any command. Wrong: a missing checkout
  is never updated, so the host runs older code from it; a wrong path stops `-Sync`.

Every command below runs on your operator machine in PowerShell 7 and only reads. Never add `-Sync` to them.
`D:\Docker` is your machine's layout root (use yours).

## 1. Read your own file

```powershell
stack.ps1 targets
```

One row per entry: `Target`, `Ssh`, `Os`, `Root`, `Stacks`. Keep it next to the output of the next steps.

## 2. Check `Os` and `Root` with doctor

```powershell
stack.ps1 doctor -Target all
```

For each host, under `==== <host> (<login>) ====`:

| Line | Compare with |
|---|---|
| `[INFO] host: <name>  os: <description>  pwsh: <version>` | `Os`: a Windows description is `windows`, anything else `linux`. |
| `[INFO] layout root: <path>` | `Root`: the same path. |
| `[OK  ] [<stack>] configuration complete` or `[FAIL] [<stack>] ...` | `Stacks` (step 3): one line per stack in the host's list. |
| `[FAIL] stack '<stack>' in NORNIR_DOCKER_HOST_STACKS is not in any registry` | The host lists a stack none of its checkouts defines: a typo in the host's list, or the checkout that defines it is not set in the host's `host.env`. Tell the host's operator. |

A section that ends in `WARNING: [<host>] exit 255` with no `[INFO]` lines never reached the host: check `Ssh`
(troubleshooting below). `exit 1` after `[INFO]` lines means the host's own checks failed, not the file:
[Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md).

## 3. Check `Stacks` with list

```powershell
stack.ps1 list -Target all
```

Each host prints its stack table and `Layout root: <path>    host.env: present`. The rows with `yes` in `ThisHost`
are the host's list. `Stacks` in your file must name the same stacks: none missing, none extra. A stack the doctor
reported as "not in any registry" has no row here.

## 4. Compare `Stacks` and `Repos` field by field

This reads two kinds of line from each host's `host.env` (the stack list and the `*_REPO_ROOT_HOST` checkout paths;
settings only, no secrets) and compares them with your entry. With `$run = $false` it only prints the `ssh` command
for each host; read those, then set `$run = $true`:

```powershell
$run = $false
$targets = (Import-PowerShellDataFile D:\Docker\Run\_host\targets.psd1).Targets
foreach ($name in $targets.Keys | Sort-Object) {
    $t = $targets[$name]
    if ($t.Os -eq 'windows') {
        $file = "$($t.Root)\Run\_host\host.env"
        $cmd = "Select-String -Path '$file' -Pattern '^\s*(NORNIR_DOCKER_HOST_STACKS|\w+_REPO_ROOT_HOST)\s*=' | ForEach-Object Line"
    }
    else {
        $file = "$($t.Root)/Run/_host/host.env"
        $cmd = "grep -E '^[[:space:]]*(NORNIR_DOCKER_HOST_STACKS|[A-Z0-9_]+_REPO_ROOT_HOST)[[:space:]]*=' '$file'"
    }
    Write-Host "==== $name ($($t.Ssh)) $file"
    if (-not $run) { Write-Host 'ssh' @($t.SshOptions) $t.Ssh $cmd; continue }
    $lines = @(ssh @($t.SshOptions) $t.Ssh $cmd)
    if ($LASTEXITCODE -ne 0) { Write-Host "  [FAIL] could not read $file (exit $LASTEXITCODE)"; continue }
    $onHost = @{}
    foreach ($l in $lines) {
        if ($l -match '^\s*(\w+)\s*=\s*(.*)$') { $onHost[$Matches[1]] = $Matches[2].Trim() -replace '^([''"])(.*)\1$', '$2' }
    }
    $hostStacks = @("$($onHost['NORNIR_DOCKER_HOST_STACKS'])" -split '[,\s]+' | Where-Object { $_ })
    $fileStacks = @($t.Stacks | Where-Object { $_ })
    foreach ($s in $hostStacks) { if ($fileStacks -notcontains $s) { Write-Host "  [DIFF] Stacks: $s runs on the host, missing from this file" } }
    foreach ($s in $fileStacks) { if ($hostStacks -notcontains $s) { Write-Host "  [DIFF] Stacks: $s is in this file, not in the host's list" } }
    $norm = { param($p) "$p".Replace('\', '/').TrimEnd('/') }
    $keys = @($onHost.Keys | Where-Object { $_ -like '*_REPO_ROOT_HOST' }) + @($t.Repos.Keys) | Sort-Object -Unique
    foreach ($k in $keys) {
        $h = & $norm $onHost[$k]; $f = & $norm $t.Repos[$k]
        if ($h -and -not $f) { Write-Host "  [INFO] Repos: $k ($h) is not in this file; -Sync never updates it" }
        elseif ($f -and -not $h) { Write-Host "  [DIFF] Repos: $k is in this file ($f), empty or missing in the host's host.env" }
        elseif ($h -ne $f) { Write-Host "  [DIFF] Repos: $k is $h on the host, $f in this file" }
    }
    Write-Host "  [DONE] $($hostStacks.Count) stacks and $(@($keys).Count) checkouts compared"
}
```

A host that agrees prints only its `====` and `[DONE]` lines. How to read the rest:

| Line | Meaning | Fix |
|---|---|---|
| `[DIFF] Stacks: <stack> runs on the host, missing from this file` | The host gained a stack. | Add it to `Stacks`. |
| `[DIFF] Stacks: <stack> is in this file, not in the host's list` | The stack was retired from the host, or never ran there. | Remove it from `Stacks`. If you think the host should run it, ask the host's operator; don't change the host to match the file. |
| `[INFO] Repos: <KEY> (<path>) is not in this file; -Sync never updates it` | The host has a checkout your file doesn't sync. | Add `<KEY> = '<path>'` to `Repos` if a stack on that host runs from it (for example `SAM2TRAINER_REPO_ROOT_HOST` for `viking-segmentation`); leave it out only on purpose. |
| `[DIFF] Repos: <KEY> is in this file (<path>), empty or missing in the host's host.env` | The host has no such checkout setting. An empty `DEPLOY_REPO_ROOT_HOST` is normal: the host uses the checkout its `stack.ps1` launcher points at. | For `DEPLOY_REPO_ROOT_HOST`, prove the path: `ssh <login> git -C <path> log -1 --oneline`. Otherwise remove the key. |
| `[DIFF] Repos: <KEY> is <path> on the host, <path> in this file` | The checkout moved. | Copy the host's path. |
| `[FAIL] could not read <file> (exit <n>)` | `Root` is wrong (`No such file or directory`, or `Cannot find path` on Windows), or the login failed (exit 255). | Step 2; then troubleshooting. |

Edit only your own `targets.psd1` (the field rules are in
[Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md)), then run steps 1 to 4
again until no `[DIFF]` or `[FAIL]` line is left.

## 5. Compare with the other operators' files

Every operator runs steps 1 to 4 on their own machine. To prove the files agree without sending anyone host names
or paths, each operator also prints one short fingerprint per host of the fields that must match (`Os`, `Root`,
`Stacks`, `Repos`; not `Ssh`, `SshOptions` or `Tunnels`):

```powershell
$targets = (Import-PowerShellDataFile D:\Docker\Run\_host\targets.psd1).Targets
foreach ($name in $targets.Keys | Sort-Object) {
    $t = $targets[$name]
    $repos = @($t.Repos.Keys | Sort-Object | ForEach-Object { "$_=$($t.Repos[$_])" }) -join ';'
    $line = "$name|$($t.Os)|$($t.Root)|$((@($t.Stacks) | Sort-Object) -join ',')|$repos"
    $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($line)))
    '{0,-10} {1}' -f $name, $hash.Substring(0, 12)
}
```

It prints one line per host: the key and 12 hex digits. The same host must give the same digits on every operator
machine. Different digits mean the files differ in one of those fields, even in letter case or a trailing slash:
both operators run step 4, and the one with `[DIFF]` lines fixes their file. A host missing from one list is
missing from that operator's file.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Unknown target '<host>'. Known: ...` | You named a key that is not in your file. | Use a key from `stack.ps1 targets`. |
| `No targets file at <path>` (from `targets`) | No `targets.psd1` in this machine's layout, or `NORNIR_DOCKER_USER_ROOT` points at another root. | [Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md). |
| `[FAIL] <path> has no 'Targets = @{ ... }' table, or it is empty (see host/example.targets.psd1)` (from `doctor`) | The file is there, but the entries are not inside `Targets = @{ ... }`, or that table has no entries. | [Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md), step 1. |
| `Cannot generate a PowerShell object for a ScriptBlock evaluating dynamic expressions.` | A value in the file is a variable or an expression (`$env:...`). | Write the literal string. |
| `ssh: Could not resolve hostname <name>: ...`, then `WARNING: [<host>] exit 255` | `Ssh` names a host this machine can't resolve. | Correct `Ssh` or your `~/.ssh/config` alias. |
| `Permission denied (publickey).` | Your key is not on that host, or not in your SSH agent. | [Add or remove an operator's SSH key on every host](add-or-remove-an-operators-ssh-key-on-every-host.md). |
| `&: The term '<Root>/stack.ps1' is not recognized ...` (Linux) or `The argument '<Root>\stack.ps1' is not recognized as the name of a script file.` (Windows) | `Root` is not the host's layout root. | Read the root from the host's operator, or `ssh <login> ls /srv/docker/stack.ps1`; correct `Root`. |
| Step 4 prints `[FAIL] could not read <file> (exit 1)` for a Linux host that step 2 reached, or `[DONE] 0 stacks` for any host | The file is there but has no `NORNIR_DOCKER_HOST_STACKS` line (`grep` exits `1` when nothing matches). | The host's own `stack.ps1 doctor` reports it too: tell the host's operator. |

The output of steps 1 to 4 names your hosts, logins and folders. Don't paste it into a ticket or a public chat
unedited; redact it first, as in [Find where a stack's setting or secret is set](find-where-a-stacks-setting-or-secret-is-set.md).
