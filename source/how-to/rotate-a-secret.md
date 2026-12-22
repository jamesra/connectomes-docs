---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-identity.run.env
  - Viking:deploy/examples/example.viking-annotation.run.env
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Docker.json
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:Servers/WebAppSettings/AppSettings.cs
  - Viking:Clients/Viking.Tokens/IdentityClientSecret.cs
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
  - Sam2Trainer:deploy/stacks.psd1
---

# Rotate a secret or client secret

Replace a client secret, token or password that leaked or expired, on the Identity side and on every stack that
uses it, without ever showing the value.

A client secret is shared: Identity holds one copy and the service that signs in with it (the corrections service,
a segmentation server, a gallery) holds another. Both must change together, so the service cannot sign in between
the two steps. Plan a few minutes when that service refuses work.

Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7 unless a step says "on the host". Where each secret lives:
[Accounts and tokens](accounts-and-tokens.md).

## Never show the value

`stack.ps1 secrets new` and `secrets copy` write values to files and never print them. Keep it that way:

- Don't `cat` or `Get-Content` a secrets file. To see which keys a host has and whether each is set, without values:
  `stack.ps1 secrets list <stack> -Target <host>` (the host's `secrets.env` and that stack's files). For a file
  `stack.ps1` doesn't manage (the dev box's Identity env file), print only the names: `grep -o '^[A-Z_0-9]*=' <file>`.
- Don't paste a value into chat, a ticket, a commit or a shell history.
- If a value was shown, treat it as leaked and rotate it.

## Which stacks use which secret

| Secret | Issued by | Used by | Restart after rotating |
|---|---|---|---|
| `VIKING_CORRECTIONS_CLIENT_SECRET` | Identity | `viking-corrections` | Identity, `viking-corrections` |
| `VIKING_SEGMENTATION_CLIENT_SECRET` | Identity | `viking-segmentation` (compute host) | Identity, `viking-segmentation` |
| `VIKING_GALLERY_TEM_CLIENT_SECRET`, `VIKING_GALLERY_SEM_CLIENT_SECRET` | Identity | The SAM2 galleries ({term}`Sam2Trainer` `docker/.env`, same name) | Identity, the gallery |
| Cloudflare API token (DNS check for the Identity certificate) | Cloudflare | The dev box's `viking-certs-viking-certs-1` | See [replace the Cloudflare token](renew-the-identity-certificate.md) (step 5) |
| `VIKING_SBFSEM_TOOLS_CLIENT_SECRET` | Identity | SBFSEM-tools users | Identity; send the new value to them |
| `VIKING_REVIEW_CLIENT_SECRET`, `VIKING_REVIEW_AGENT_WORKSTATION_CLIENT_SECRET`, `VIKING_REVIEW_AGENT_BUILD2_CLIENT_SECRET` | Identity | The review site and its agents | Identity, the review site |
| `VIKING_ANNOTATION_CLIENT_SECRET` | Identity (`IDENTITY_SERVER_API_SECRET`) | The gRPC annotation services | [Its own page](register-or-replace-the-grpc-annotation-introspection-client.md) |
| `IDENTITY_SERVER_API_SECRET` | Identity | Identity's own apps and the gRPC annotation services | Identity, then each annotation service ({ref}`its page <replace-the-introspection-secret>`) |
| `IDENTITY_SERVER_MVC_SECRET`, `IDENTITY_SERVER_RO_VIKING_SECRET` | Identity | Identity's own apps | Identity |
| `IDENTITY_SERVER_SECRET` | Identity | Viking desktop and the IIS services | See Less common, below |
| `NORNIR_DASHBOARD_TOKEN` | `nornir-dashboard` | People who open the dashboard | `nornir-dashboard` |
| `SEGMENTATION_DEMO_TOKEN` | `viking-segmentation` | People who use the demo page | `viking-segmentation` |

## 1. Find the Identity that issues it

The working Identity runs on the dev box ([Which Identity](update-the-identity-server-safely.md#which-identity));
its client secrets are in `D:\Docker\Builds\IdentityServer\.env.All.Docker`. A host that runs the `viking-identity` stack (the web host)
keeps them in `Run/_host/secrets/secrets.env`; that one is a placeholder for network tests.

Each consumer signs in to the Identity named by `VIKING_IDENTITY_URL` in its host's `Run/_host/host.env` (default
`https://<identity host>/` from `VIKING_DOMAIN`). Rotate the secret in that Identity.

## 2a. Rotate a client secret in the dev box's Identity

On the dev box, in PowerShell 7. This writes one new random value into the Identity env file and into this
machine's host secrets file, without printing it. Set `$k` to the secret's name:

% check: skip writes a new secret on the dev box
```powershell
$k = 'VIKING_SEGMENTATION_CLIENT_SECRET'
$b = [byte[]]::new(32); [Security.Cryptography.RandomNumberGenerator]::Fill($b)
$v = [Convert]::ToBase64String($b).TrimEnd('=') -replace '\+', '-' -replace '/', '_'
foreach ($f in 'D:\Docker\Builds\IdentityServer\.env.All.Docker', 'D:\Docker\Run\_host\secrets\secrets.env') {
    $lines = @(if (Test-Path -LiteralPath $f) { Get-Content -LiteralPath $f })
    $hit = $false
    $lines = @($lines | ForEach-Object { if ($_ -match "^\s*$k\s*=") { $hit = $true; "$k=$v" } else { $_ } })
    if (-not $hit) { $lines += "$k=$v" }
    $null = New-Item -ItemType Directory -Force -Path (Split-Path $f)
    Set-Content -LiteralPath $f -Value $lines -Encoding utf8
}
Remove-Variable b, v
```

Then load it into Identity. This recreates the Identity container with the new value; it does not rebuild the
image. Users can't sign in for about 30 seconds:

% check: skip runs on the dev box
```powershell
$d = 'D:\Docker\Builds\IdentityServer'
$env:DUENDE_KEY_PATH = 'D:\Docker\mounted-configs\IdentityServer\Duende_License.key'
$env:IDENTITY_BUILD_CONTEXT = 'D:/src/git/Viking/Servers'
docker-compose -f "$d\docker-compose.legacy.yml" --env-file "$d\.env.All" --env-file "$d\.env.All.Production" --env-file "$d\.env.All.Docker" up -d
```

Go on with step 3.

## 2b. Rotate a client secret in a `viking-identity` stack

On the host that runs `viking-identity`:

1. Empty the old value: in `Run/_host/secrets/secrets.env`, change the line to `<KEY>=` (no value). `secrets new`
   keeps any key that has a value, so this step is what makes it generate a new one.
2. Generate the new value:

   ```bash
   stack secrets new viking-identity <KEY>
   ```

   It prints `generated <KEY> (host secrets.env)`.
3. `stack viking-identity restart`.

## 3. Give the new value to the service that uses it

From the dev box, for a consumer on another host (`-From` and `-To` are names in `Run/_host/targets.psd1`; `local`
is this machine):

```powershell
stack.ps1 secrets copy VIKING_SEGMENTATION_CLIENT_SECRET -From local -To compute
stack.ps1 viking-segmentation restart -Target compute
```

`secrets copy` replaces the value on the receiving host and prints `Copied <KEY> from <from> to <to> (host
secrets.env). Restart the consuming stack on <to> to pick it up.` It moves only `VIKING_<CLIENT>_CLIENT_SECRET`
names. A consumer on the same host as Identity reads the same file; only restart it.

The galleries, the review site and SBFSEM-tools are not `stack.ps1` stacks: put the value in their own env file by
hand (an editor, not the terminal), or send it to their users through an encrypted channel.

## 4. Check it

1. `stack.ps1 doctor -Target all`: no `[FAIL]` and no `... is empty or a placeholder` line. For the one key, on the
   consumer's host: `stack.ps1 secrets list <stack> -Target <host>` shows it `set`, and
   `stack.ps1 <stack> env -Target <host>` shows it `<set>` under both `Config` and `Running`. Both show only that a value is there, not which one; step 2
   shows the new value works.
2. The consumer works again: for `viking-segmentation`, segment one outline in Viking; for `viking-corrections`,
   read its log for `Identity assignments unavailable (attempt ...)`, which must not repeat after the restart
   ([Check the services each day, step 3](check-the-services-each-day.md)).

## Other secrets

- **The annotation service's introspection secret** (`VIKING_ANNOTATION_CLIENT_SECRET`, equal to Identity's
  `IDENTITY_SERVER_API_SECRET`): [Register or replace the gRPC annotation introspection client](register-or-replace-the-grpc-annotation-introspection-client.md).
- **A stack's own token or password** (`NORNIR_DASHBOARD_TOKEN`, `SEGMENTATION_DEMO_TOKEN`, Identity's
  `IDENTITY_SERVER_API_SECRET`, `_MVC_SECRET`, `_RO_VIKING_SECRET`): empty it where it is, then
  `stack secrets new <stack> <KEY>` and `stack <stack> restart` on that host. For the dev box's Identity, use
  step 2a with that name.
- **SQL Server passwords** (`SQL_SERVER_PASSWORD`, `ConnectionStrings__AnnotationConnection`): the SQL Server
  administrator changes the login's password. Then edit each file that holds it by hand (the `viking-identity` and
  `viking-annotation` run envs, the dev box's `.env.All`, the IIS application settings) and restart each
  service. `secrets new` never makes these.
- **The GitHub token** (`GITHUB_TOKEN`): create a new token
  ([Accounts and tokens, step 2](accounts-and-tokens.md)), replace the line in `Run/_host/secrets/secrets.env`, run
  `docker login ghcr.io` again on that host, then delete the old token on github.com.

## Less common

`IDENTITY_SERVER_SECRET` is the secret of the `Viking` client: Viking desktop and the IIS services sign in with it.
Desktop installs that have no secret of their own configured use one built into the program. Rotating it signs out
every such install until a Viking release carries the new value. Agree the rotation with the Viking maintainers
first.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `<KEY> already set; keeping` | `secrets new` never replaces a value. | Empty the line first (step 2b.1). |
| `secrets copy only moves shared client secrets (VIKING_<CLIENT>_CLIENT_SECRET); '<KEY>' is not one.` | The name is not of the form `VIKING_<CLIENT>_CLIENT_SECRET`. | Only shared client secrets move this way; copy any other secret by hand in an editor. |
| `<KEY> is not set on local (run stack.ps1 secrets new viking-identity there first).` | This machine's `Run/_host/secrets/secrets.env` has no value. | Run step 2a, which writes it there too. |
| `The "<name>" variable is not set. Defaulting to a blank string.`, or `<file> line <n>: <KEY> contains $; compose interpolates it unless the value is in single quotes.` | A value typed by hand (a SQL password) contains `$`; compose reads `$name` in a run env as a variable, so the service gets `ab` for `ab$cd`. Values from `secrets new` never contain `$`. | Put the value in single quotes: `KEY='ab$cd'`, then restart the stack. |
| The service is refused by Identity after the restart | Identity and the consumer hold different values, or Identity was not restarted. | Copy again (step 3), then restart both. |
| Identity does not serve a client although its secret is set | A run env also has a line for that key, perhaps empty; the run env is read later and wins. | Delete the line from the run env and restart Identity ([Accounts and tokens, step 4](accounts-and-tokens.md)). |
| You need to show someone the `env` or `secrets list` result | No values are printed, but logins and paths are. | Redact it first: [Redact stack output before you share it](find-where-a-stacks-setting-or-secret-is-set.md#redact-stack-output-before-you-share-it). |
| The dev box Identity throws at start on an unresolved `${VIKING_...}` name | A name used in `appsettings*.json` has no line in `.env.All.Docker`. | Add the line (an empty value is fine), then step 2a's `up -d` again. |
