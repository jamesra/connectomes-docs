---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/WCFTokenInjector/TokenErrorHelper.cs (error_description first; invalid_grant, invalid_client, invalid_request, server_error mapped to the messages below; time-outs and connection failures to 'The identity server did not respond in time...')"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/LoginViewModel.cs ('Login failed: ' prefix)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerVikingClientStore.cs (FindClientByIdAsync returns null for an unknown id and for a client whose secret or redirect URIs are not configured; which clients issue reference tokens; redirect URIs)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (AddAspNetIdentity; RequireConfirmedEmail; UserInteraction.LoginUrl on the management site, ErrorUrl /Home/Error; Duende IdentityServer 7.3.2, the running image reports 7.3.1)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Controllers/HomeController.cs (the issuer's error page, [HttpGet])"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AccountController.cs ('Invalid login attempt.', lockoutOnFailure: true, 'User account locked out.', 'Rejected non-local login ReturnUrl (not issuer authorize).')"
  - "Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs and SharedIdentityAuthentication.cs (cookie .AspNet.SharedVikingIdentity, path /, no Domain; key ring application name VikingIdentityServer, protected with the TLS certificate)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs (introspection as API resource Viking.Annotation; Serilog at Information)"
  - "Viking:Servers/GrpcAnnotationService/Startup.cs ('JWT authentication failed for gRPC request', 'JWT challenge on {Path}. Authorization header present: {HasBearer}'; dotted tokens to JWT bearer, others to introspection)"
  - "Viking:Servers/GrpcAnnotationService/appsettings.json (Microsoft category at Warning: the authentication handlers' Information lines are not written)"
  - "Duende.IdentityServer 7.3.2 and Duende.IdentityServer.AspNetIdentity 7.3.2 message strings (read from the packages); Duende products repository: AuthorizeRequestValidator.cs ('SessionId is missing' does not stop the request), AspNetIdentity/ResourceOwnerPasswordValidator.cs (CheckPasswordSignInAsync with lockout on)"
  - "IdentityModel.AspNetCore.OAuth2Introspection 6.2.0 and Duende.AspNetCore.Authentication.OAuth2Introspection 7.0.1 ('Token is not active.'); Microsoft.IdentityModel.Tokens 8.19.2 (IDX10205, IDX10214, IDX10222, IDX10223, IDX10503)"
  - "ASP.NET Core Identity defaults (MaxFailedAccessAttempts 5, DefaultLockoutTimeSpan 5 minutes; the code sets neither)"
  - "Read-only reads on the dev box, 2026-12-07: issuer files 2026-11-20 to 2026-12-07 inside identityserver-identity-all-services-1, its console log, the management files in Viking/Servers/IdentityServer/logs/identity-server, and the console logs of the gRPC annotation containers (IDX10205, IDX10503 lines). User names, addresses and key ids are left out here."
---

# Troubleshoot Identity sign-in failures by log line

Go from a failed sign-in, or a service that refuses a signed-in user, to the Identity or service log line that
names the cause, and to the fix.

Where each log is and how to read it: [Find and read Identity's log files](find-and-read-identitys-log-files.md).
Turn the reported time into UTC first ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md),
step 1), and save the console log before anything restarts the container (same page, step 3).

Every step on this page reads. The fixes that change something (a secret, a setting, a deploy) are on the pages
the tables link to, and follow their own rules.

## 1. Decide where to look

| What the person saw | Who refused | Read first |
|---|---|---|
| Viking: `Login failed: Incorrect username or password, or the account may be locked or disabled.` | Identity's issuer: the token request was `invalid_grant` | Issuer, [password and account](#password-and-account) |
| Viking: `Login failed: Authentication configuration error. Please contact support.` | Issuer: `invalid_client` | Issuer, [client id and secret](#client-id-and-secret) |
| Viking: `Login failed: Invalid login request. Please try again.` | Issuer: `invalid_request` | Issuer, `[ERR]` lines at that minute |
| Viking: `Login failed: The identity server is temporarily unavailable. Please try again later.`, or sign-in fails for everyone | Issuer: `server_error`, or Identity is down | Issuer, [Identity itself failing](#identity-itself-failing) |
| Viking: `Error: The identity server ({host}) did not respond in time. Check your network and VPN connection, then try again.` (a refused or failed connection reads `Could not connect to the identity server ({host}) ({reason}).`) | Nothing answered | [Check the services each day](check-the-services-each-day.md), "The working Identity" |
| A web page (management site, gallery, review site): `Invalid login attempt.`, a login page that keeps coming back, or a page that says an error occurred | The management site or the issuer | Management file and issuer, [browser sign-in](#browser-sign-in-cookies-and-redirects) |
| Signed in, but a tool or service refuses: VikingAU `Unauthenticated`, a gRPC client fails, the volume list is empty | The service that received the token | That service's log, [tokens refused by a service](#tokens-refused-by-a-service) |

When the issuer sent an `error_description`, Viking shows that text instead of the messages above. Other Viking
messages: [Viking error messages](../reference/viking-error-messages.md) and
[Connect to a volume and log in](connect-to-a-volume.md).

## 2. Pull the candidate lines

One search over the issuer's day finds every line in the tables below. Inside the container (an old build that writes
there; otherwise use the host folder, as in
[Find and read Identity's log files](find-and-read-identitys-log-files.md), step 2):

% check: skip runs on the dev box
```powershell
$c = 'identityserver-identity-all-services-1'
$p = 'Authentication failed for username|No user found matching|Client secret validation failed|No client with id|No client identifier|Token active: false|Failed token introspection|API validation failed|Invalid API secret|Invalid redirect_uri|Rejected non-local|Unprotect ticket failed|Invalid refresh token|valid license key|error occurred using the connection'
docker exec $c grep -h -A2 -E $p /app/identity-standalone/IdentityServerApiLogs20261206.json
```

The management site's day, on the host:

% check: skip runs on the dev box
```powershell
Select-String -Path D:\src\git\Viking\Servers\IdentityServer\logs\identity-server\IdentityServerManagement20261206.json -Pattern 'locked out|Rejected non-local|Unprotect ticket failed|\[(ERR|FTL)\]' -Context 0,2
```

A service that refused a token (here an RC1 gRPC annotation service; names in
[Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md)):

% check: skip runs on the dev box
```powershell
docker logs --timestamps --since 2026-12-06T15:30:00Z viking-annotation-rc1-grpc-annotation-service-1 2>&1 | Select-String 'IDX\d{5}|JWT authentication failed|JWT challenge'
```

Match the user: the issuer's lines name the user name or client id. Copy only the lines you need, and take the names
out before you share them.

## 3. Match the line

(password-and-account)=

### Password and account

The Viking desktop client and VikingAU sign in with a user name and password at the issuer. Every failure here
reaches Viking as `invalid_grant`.

| Issuer line | Cause | Fix |
|---|---|---|
| `Authentication failed for username: <user>, reason: invalid credentials` | Wrong password. | The person retries; a reset is on [Manage users and permissions](manage-users-and-permissions.md). |
| `No user found matching username: <user>` | No account with that name (a typo, or the e-mail address instead of the user name). | Look the account up on the management site. |
| `Authentication failed for username: <user>, reason: not allowed` | The account's e-mail address is not confirmed; Identity refuses sign-in until it is. | [Manage users and permissions](manage-users-and-permissions.md), Troubleshooting: an administrator ticks e-mail confirmed. |
| `Authentication failed for username: <user>, reason: locked out` | Five failed passwords in a row lock the account for five minutes (ASP.NET Identity's defaults; the code changes neither). The management site's login counts toward the same lock. | Wait five minutes. Repeated locks with nobody typing: something is retrying an old password, such as a script or a saved login. |
| Management file: `User account locked out.` | The same lock, reached on the web login page. | As above. |

(client-id-and-secret)=

### Client id and secret

Every program that asks the issuer for a token names its client id and, for most, a secret. A wrong pair reaches the
program as `invalid_client` (Viking: `Authentication configuration error. Please contact support.`).

| Issuer line | Cause | Fix |
|---|---|---|
| `No client with id '<client>' found. aborting` | Identity does not serve that client. Either the id is wrong, or the client's secret (or, for the review site, its redirect URIs) is empty in Identity's settings: Identity then treats the client as not registered. | Check that the setting is present without printing it ([Rotate a secret](rotate-a-secret.md), "Never show the value"); fill it and recreate Identity in a window ([Update the Identity server safely](update-the-identity-server-safely.md)). |
| `Client secret validation failed for client: <client>.` after `No matching hashed secret found.` | The program sends a different secret from the one Identity has for that client: one side was rotated, or the program uses a value meant for another Identity. | Give the program Identity's current value ([Rotate a secret](rotate-a-secret.md)). Local test stack: [Run client code against the local test stack](run-client-code-against-the-local-test-stack.md), Troubleshooting. |
| `No client identifier found` | The request carried no client id at all. | A misconfigured program, or a probe: see whether the client address is one of ours. |

(tokens-refused-by-a-service)=

### Tokens refused by a service

A signed-in user's token is checked by the service that receives it. How depends on the token type
([Clock sync](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md), "What a skewed clock breaks",
lists which clients get which):

- A **JWT** (a long token with dots) is checked by the service itself. Failures are in **that service's** log.
- A **reference token** (a short random string) is sent to the issuer's `/connect/introspect`. The issuer answers
  `active: true` or `active: false`, and logs it.

JWT failures, in the gRPC annotation service log (`JWT authentication failed for gRPC request` and an exception), or
the {term}`WebApi` console (`[API]`):

| Line | Cause | Fix |
|---|---|---|
| `IDX10223: Lifetime validation failed. The token is expired.` | The token is more than an hour old (plus five minutes' grace), or the service's clock is ahead of Identity's. | Sign in again. If brand-new tokens fail, check the clocks: [Clock sync](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md). |
| `IDX10222: Lifetime validation failed. The token is not yet valid.` | The service's clock is more than five minutes behind Identity's. | [Clock sync](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md). |
| `IDX10205: Issuer validation failed. Issuer: '<issuer>'.` | The token came from another Identity than the service trusts, for example the local test Identity's token sent to a real volume. Seen on the dev box's RC1 service. | Sign in against the Identity in the service's `VIKING_IDENTITY_URL`. If the service names the wrong one, fix its env file ([Point VikingAU at a dev box gRPC annotation service safely](point-vikingau-at-a-dev-box-grpc-annotation-service.md)). |
| `IDX10503: Signature validation failed. The token's kid is: '<kid>', but did not match any keys` | Identity no longer publishes the key that signed the token. Identity signs with its TLS certificate (its automatic keys are published but unused), so this follows a certificate renewal; or the token comes from another Identity. | Sign in again. If new tokens fail for more than a few minutes, or on the IIS annotation service (it may keep the old key list for up to 12 hours): [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md), step 4 and Troubleshooting. |
| `IDX10214: Audience validation failed.` | The token was issued for another API (scope) than the service accepts. | The program asks for the wrong scope: report to its owner. |
| `JWT challenge on <path>. Authorization header present: False` | No token was sent. | The program is not signed in; sign in again. |

Reference-token failures:

| Line | Where | Cause | Fix |
|---|---|---|---|
| `Success token introspection. Token active: false, for caller: <api>` | Issuer | The token expired (one hour), was issued by another Identity, or no longer exists in Identity's grants database (the database was restored or reset). Also when the asking service is an API that does not own the token's scope. | Sign in again. If every token is inactive right after a restore, that is the cause: everyone signs in once. |
| `API validation failed.` after `Invalid API secret` or `No API resource with that name found. aborting` | Issuer | The service asked with a wrong introspection id or secret; it gets no answer and refuses every reference token. | [Register or replace the gRPC annotation introspection client](register-or-replace-the-grpc-annotation-introspection-client.md). |
| `Introspection was not authenticated. Failure message: Token is not active.` | WebApi console (`[API]`) | The issuer answered `active: false` (above). | As above. |
| Nothing in the service log, client gets `Unauthenticated` | gRPC annotation service | Its log level hides the introspection handler's lines (`Microsoft` at `Warning`). | Read the issuer's `Token active: false` or `API validation failed.` lines at the same minute. |

(browser-sign-in-cookies-and-redirects)=

### Browser sign-in: cookies and redirects

Web applications (the management site, the galleries, the review site, sbfsem-tools) send the browser to the issuer,
which sends it to the management site's login page (port 4001) and, after the password, back to the issuer
(port 5001) and on to the application. The two ports share one cookie, `.AspNet.SharedVikingIdentity`, which both
decrypt with the same key ring.

| Line | Where | Cause | Fix |
|---|---|---|---|
| `Identity.Application was not authenticated. Failure message: Unprotect ticket failed` | Management file or issuer | The browser holds a cookie made with a key the server no longer has: the key ring was replaced, or Identity's certificate changed so older keys cannot be read. The person sees the login page again. | Usually harmless: the next login replaces the cookie. If it never stops for anyone, the issuer and the management site are reading different key rings: check the `DataProtectionKeys` mount ([Update the Identity server safely](update-the-identity-server-safely.md), "Which Identity"). |
| `Showing login: User is not authenticated` | Issuer | Normal: the first step of every browser sign-in. | Only a fault when it repeats for the same person at once after a successful password: then look for `Unprotect ticket failed` (above). |
| `Rejected non-local login ReturnUrl (not issuer authorize).` | Management file (`[WRN]`) | After the password, the return address did not point to the issuer's `/connect/authorize` at the address Identity is configured with (`VikingIdentityServerOptions__Authority`), so the person lands on the management site's home page instead of back in the application. `ReturnUrl=null` is someone who opened the login page directly: harmless. | If an application's sign-in always ends on the management home page, it reached Identity by another name than the configured authority; use the configured name ([Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md)). |
| `Invalid redirect_uri` with a JSON block naming `ClientId` and `RedirectUri` | Issuer | The application's callback address is not in that client's list (`GalleryTemRedirectUris`, `GallerySemRedirectUris`, `ReviewKitRedirectUris`, `SbfsemToolsRedirectUris` in Identity's settings). The person sees the issuer's error page. | Add the exact address to the list and recreate Identity in a window ([Update the Identity server safely](update-the-identity-server-safely.md)). |
| `Invalid refresh token`, then `Refresh token validation failed. aborting` with the client id | Issuer (`[WRN]`) | An application kept a person signed in longer than the refresh token's life (at most 30 days), or the token was removed. | The person signs in again. Not an Identity fault. |
| `SessionId is missing` with a JSON block naming the client | Issuer (`[ERR]`) | Logged at error level, but the request goes on: the person signed in on the management site, whose cookie carries no session id. | None. |
| `client_id is missing or too long`, then `Request validation failed` | Issuer (`[ERR]`) | Someone opened `/connect/authorize` without parameters: a crawler or a mistyped link. | None. |

(identity-itself-failing)=

### Identity itself failing

When these appear, sign-in fails for everyone until they stop.

| Line | Cause | Fix |
|---|---|---|
| `An error occurred using the connection to database '<database>' on server '<server>'`, then `HTTP POST /connect/token responded 500` | SQL Server is down or unreachable. On the dev box this ran for hours on 2026-11-21. | Bring SQL Server back; Identity recovers by itself. [Update the Identity server safely](update-the-identity-server-safely.md), Troubleshooting. |
| `Exception removing expired grants: A network-related or instance-specific error occurred while establishing a connection to SQL Server` | The same outage, from Identity's clean-up job. | As above. |
| `An exception occurred while processing the key element` | A key-ring key can't be read after a certificate change. | [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 5. |
| `You do not have a valid license key for the Duende software.` at start-up, later `You are using IdentityServer in trial mode and have exceeded the trial threshold of 500 requests` | Identity started without its licence. Sign-in still works today; Duende says a future version will stop. | [Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md). |
| `HTTP GET /Home/Error responded 500` next to the lines above | The issuer's error page failed while the database was down. | Fix the cause above. |

## 4. When nothing matches

1. Widen the search to every `[WRN]`, `[ERR]` and `[FTL]` line of that minute in both files and the console.
2. Check the time conversion: a line an hour off is a time-zone slip.
3. Ask the person to try once more while you watch the issuer:
   `docker logs -f --since 1m identityserver-identity-all-services-1 2>&1 | Select-String '\[IS\]'`. Stop with
   Ctrl+C.
4. Still nothing: the request never reached Identity. Check the name and port the program uses, and the proxy
   ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 4).

<!-- media wanted: a top-to-bottom diagram of the browser sign-in path: application -> issuer /connect/authorize (5001) -> management login (4001) -> issuer callback -> application, with the three places it most often breaks marked by their log lines (Invalid redirect_uri, Unprotect ticket failed, Rejected non-local login ReturnUrl); short labels, readable at 768 px. -->
