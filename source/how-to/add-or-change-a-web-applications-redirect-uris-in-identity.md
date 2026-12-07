---
page-kind: how-to
sources:
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerVikingClientStore.cs (which clients take their redirect URIs from settings; review-kit is not served without one; mvc, api, Viking and ro.viking use <Authority>/signin-oidc)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/VikingIdentityServerOptions.cs (GalleryTemRedirectUris, GallerySemRedirectUris, ReviewKitRedirectUris, ReviewKitPostLogoutRedirectUris, SbfsemToolsRedirectUris, SbfsemToolsPostLogoutRedirectUris and their defaults)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (options bound once at start from appsettings and environment variables, environment last; ErrorUrl /Home/Error)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Views/Home/Error.cshtml (the page the browser shows)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml and Viking:deploy/examples/example.viking-identity.run.env (VikingIdentityServerOptions__GalleryTemRedirectUris__0 lines)"
  - "Dev box:D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml (env_file .env.All and .env.All.Docker; no redirect-URI lines in either on 2026-12-07, names checked only)"
  - "connectomes-deploy:stack.ps1 (restart is up -d --force-recreate)"
  - "Sam2Trainer:annotation-gallery/server.py (_callback_uri: GALLERY_OIDC_REDIRECT_URI, else the public origin + /callback) and Sam2Trainer:docker/compose.cursor-dev.yaml"
  - "Duende.IdentityServer 7.3.2 message strings: 'Invalid redirect_uri', 'Unknown client or not enabled', 'Unknown client or client not enabled', 'Invalid PostLogoutRedirectUri'"
  - "Checked 2026-12-07 against the working Identity: authorize requests with a wrong, a trailing-slash, an http and an upper-case-host redirect URI (browser page and issuer log lines below); a .NET 9 binding test showing that an __0 setting adds to a default list instead of replacing it"
---

# Add or change a web application's redirect URIs in Identity

Let a web application that signs people in through Identity (a SAM2 gallery, the review site, SBFSEM-tools) send them
back to a new or changed address after the password.

A web application sends the browser to Identity's issuer with its client id and a `redirect_uri`, the address
Identity must send the person back to. Identity sends people only to addresses on that client's list, so an
application that moved to a new name, port or path stops signing anyone in until its new address is on the list.

Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7, against the working Identity
([Which Identity](update-the-identity-server-safely.md#which-identity)), unless a step says otherwise. Steps 1 and 2
only read. Step 4 recreates the Identity container: do it in a window
([Plan a maintenance window](plan-a-maintenance-window.md)).

## Which clients have a list

| Client id | Application | Redirect list setting | Built-in entries |
|---|---|---|---|
| `sam2-gallery-tem` | SAM2 gallery, TEM | `GalleryTemRedirectUris` | `https://tem.gallery.codepharm.net/callback` |
| `sam2-gallery-sem` | SAM2 gallery, SEM | `GallerySemRedirectUris` | `https://sem.gallery.codepharm.net/callback` |
| `review-kit` | Review site | `ReviewKitRedirectUris`; after sign-out `ReviewKitPostLogoutRedirectUris` | None. While the list is empty Identity does not serve `review-kit` at all, even with its secret set. |
| `sbfsem-tools` | SBFSEM-tools (third party) | `SbfsemToolsRedirectUris`; after sign-out `SbfsemToolsPostLogoutRedirectUris` | `https://sbfsem-tools.com/auth/callback` and the same path on `localhost:8765` and `127.0.0.1:8765` over `http` |

The other clients (`mvc` for the management site, `api`, `Viking`, `ro.viking`) have one fixed address,
`signin-oidc` under Identity's own address (`VikingIdentityServerOptions__Authority`). Nothing to set: change the
authority and it follows.

A gallery or SBFSEM-tools client is served only while its client secret is set
([Rotate a secret](rotate-a-secret.md), "Which stacks use which secret").

## How a setting adds an address

Each list is an environment variable per entry, numbered from 0, in Identity's env file:

```text
VikingIdentityServerOptions__GalleryTemRedirectUris__0=https://<new gallery name>/callback
```

- **An entry adds to the built-in ones; it does not replace them.** Setting `__0` gives the list the built-in
  address plus yours. There is no setting that removes a built-in address; that needs a change to
  `VikingIdentityServerOptions.cs` in Viking (ask the Viking Server owner).
- **More entries:** `__1`, `__2` and so on, with no gaps.
- **Matching:** Identity accepts an address only if it equals an entry exactly, apart from upper and lower case.
  `https` and `http`, the port, the path and a trailing `/` all count: `https://tem.gallery.codepharm.net/callback/`
  fails where `.../callback` works.

## 1. Find the address the application sends

The address is in the issuer's log line for the failed sign-in, in the `Raw` block as `redirect_uri`
([Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md), step 2,
pulls it). If nobody has tried yet, read it from the application's settings:

| Application | Where its address comes from |
|---|---|
| SAM2 galleries | `GALLERY_OIDC_REDIRECT_URI` in the gallery's compose file; when that is empty, the gallery's public `https` origin followed by `/callback` |
| Review site | Its own Identity settings; ask its owner |
| SBFSEM-tools | Its users; ask them for the exact callback |

## 2. See what Identity accepts now

Identity writes a client's whole list into the log when it refuses an address. Ask it once with a placeholder
address, then read that line. This writes one `[ERR]` line and changes nothing else:

% check: skip runs on the dev box against the working Identity
```powershell
$client = 'sam2-gallery-tem'
Invoke-WebRequest "https://identity.codepharm.net:5001/connect/authorize?client_id=$client&response_type=code&scope=openid&redirect_uri=https%3A%2F%2Fexample.invalid%2Fcallback" -MaximumRedirection 0 -SkipHttpErrorCheck -ErrorAction SilentlyContinue | Select-Object StatusCode
$day = (Get-Date).ToUniversalTime().ToString('yyyyMMdd')
docker exec identityserver-identity-all-services-1 sh -c "grep -h -A1 'Invalid redirect_uri: https://example.invalid' /app/identity-standalone/IdentityServerApiLogs$day.json | tail -n 1" | ConvertFrom-Json | Select-Object ClientId, AllowedRedirectUris
```

Expect `302`, then the client id and its list. The path of the log file depends on the build
([Find and read Identity's log files](find-and-read-identitys-log-files.md), step 1). No `Invalid redirect_uri` line
but an `Unknown client or not enabled: <client>` line: Identity does not serve that client. Set its secret, and for
`review-kit` also its first redirect address, then go on.

If the list already holds the exact address from step 1, Identity is not the cause: compare the two character by
character (scheme, port, trailing `/`).

## 3. Add the address

Open Identity's env file in an editor. It holds secrets: never print it in a terminal.

| Identity | File |
|---|---|
| Working Identity on the dev box | `D:\Docker\Builds\IdentityServer\.env.All.Docker` |
| A `viking-identity` stack (the web host placeholder) | `Run/viking-identity/viking-identity.run.env` under the host's root ([Host layout](../reference/host-layout.md)) |

Add one line per address, numbered after any the file already has for that list:

```text
VikingIdentityServerOptions__GallerySemRedirectUris__0=https://<new gallery name>/callback
```

For the review site, set both lists:

```text
VikingIdentityServerOptions__ReviewKitRedirectUris__0=https://<review site>/auth/callback
VikingIdentityServerOptions__ReviewKitPostLogoutRedirectUris__0=https://<review site>/
```

To take out an address you added earlier, delete its line and renumber the ones after it.

## 4. Load it into Identity

Identity reads the lists once, at start. Recreate the container; sign-in fails for everyone for about 30 seconds.

On the dev box (the same command as [Rotate a secret, step 2a](rotate-a-secret.md); it does not rebuild the image):

% check: skip runs on the dev box
```powershell
$d = 'D:\Docker\Builds\IdentityServer'
$env:DUENDE_KEY_PATH = 'D:\Docker\mounted-configs\IdentityServer\Duende_License.key'
$env:IDENTITY_BUILD_CONTEXT = 'D:/src/git/Viking/Servers'
docker-compose -f "$d\docker-compose.legacy.yml" --env-file "$d\.env.All" --env-file "$d\.env.All.Production" --env-file "$d\.env.All.Docker" up -d --force-recreate identity-all-services
```

On a `viking-identity` stack host: `stack.ps1 viking-identity restart` (it recreates the container).

## 5. Check it

1. Wait for the container to be healthy:
   `docker inspect identityserver-identity-all-services-1 --format '{{.State.Health.Status}}'` prints `healthy`.
2. Repeat step 2. The new address is in `AllowedRedirectUris`.
3. Open the application and sign in. After the password you land back in the application. In the issuer's log there
   is no new `Invalid redirect_uri` line for that client.

## What a wrong address looks like

In the browser, Identity's issuer (port 5001) shows its own page instead of going back to the application:

| Page shows | Issuer log line (`[ERR]`) | Cause |
|---|---|---|
| **Error**, `invalid_request`, `Invalid redirect_uri` | `Invalid redirect_uri: <address>`, then a JSON line with `ClientId`, `AllowedRedirectUris` and, under `Raw`, the `redirect_uri` the application sent | The address is not on the list (steps 1 to 4) |
| **Error**, `unauthorized_client`, `Unknown client or client not enabled` | `Unknown client or not enabled: <client>` | The client is not served: its secret is empty, or for `review-kit` its redirect list is empty |
| After sign-out, Identity's own signed-out page instead of the application | `Invalid PostLogoutRedirectUri: <address>` | The address is not on the post-logout list (`review-kit` and `sbfsem-tools` only) |

Each is followed by `Request validation failed` and a `Token Issued Failure` event with the same error. Other
browser sign-in lines, such as a login that keeps coming back or ending on the management site's home page:
[Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md#browser-sign-in-cookies-and-redirects).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| The new address is still refused after step 4 | The line went into another file than the one in step 3, or the container was not recreated | Put it in the file in step 3 and recreate with `--force-recreate` |
| Identity throws at start after the edit | A typo in another line of the env file | Read the start-up error (`docker logs --tail 50 identityserver-identity-all-services-1`), fix the line, recreate |
| A built-in codepharm address is still accepted after a move | Settings add to the built-in list; they cannot remove from it | A Viking change to the defaults in `VikingIdentityServerOptions.cs` |
| Sign-in works, but the application then fails with a token error | The redirect worked; the code exchange or the token check failed | [Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md), client id and secret |

<!-- media wanted: a top-to-bottom diagram: application -> issuer /connect/authorize with redirect_uri -> list check (on the list: management login, then back to the application; not on the list: issuer Error page "Invalid redirect_uri"); short labels, readable at 768 px. -->
