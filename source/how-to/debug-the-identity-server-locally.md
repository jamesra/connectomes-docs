---
page-kind: how-to
sources:
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.json
  - Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Development.json
  - Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Local.json
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/appsettings.Development.json
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/appsettings.json
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/appsettings.Development.json
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Properties/launchSettings.json
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AccountController.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityAuthentication.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SSL/Certs.cs
  - Viking:Servers/IdentityServer/.env.Development
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/DevTest/Config.cs
  - Viking:Servers/Identity.DataContext/Startup.cs
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
---

# Debug the Identity server and management site locally

Run the three Identity apps (the sign-in server, the permissions WebApi and the management site) from source on your
own machine, against your own throwaway databases, and step through them in a debugger.

Identity decides who may open, annotate and review each volume. A local copy lets you change that code without
touching anyone's accounts or grants.

## Which Identity to use

| Identity | What it is | Use it for |
|---|---|---|
| **DevTest Identity** (`Servers/IdentityServer/DevTest`) | A small sign-in server with one test user and the test clients, all in memory. It has no management site and no WebApi. | Tests of the annotation server and client code: [run the servers locally](run-the-servers-locally.md). |
| **Local Identity from source** (this page) | The real three apps with their own SQL databases on your machine. | Changing Identity, the management site or permissions. |
| **Live Identity**, `identity.codepharm.net` | The working Identity, deployed from the lab workstation with the `deploy-identity-server` skill in the Viking repository (`.cursor/skills/deploy-identity-server/SKILL.md`). | Never for debugging. Deploy to it only after the change works here ([update the Identity server safely](update-the-identity-server-safely.md)). |

The three apps are in Viking `dev`, `Servers/IdentityServer`:

| App | Project | Local address |
|---|---|---|
| Sign-in server (Duende IdentityServer, the token issuer) | `IdentityServerStandalone` | `https://localhost:5001` |
| Permissions WebApi | `Viking.Identity.Server.WebApi` | `https://localhost:6001` |
| Management site (login page, users, groups, volumes) | `Viking.Identity.Server.WebManagement` | `https://localhost:4001` |

The sign-in server sends people to the management site to log in. The two share a login cookie, so to test sign-in
from a client you run both.

## Before you start

- The Viking `dev` checkout and the .NET 9 SDK ([build and test from source](build-and-test-from-source.md)).
- Docker Desktop, for a throwaway SQL Server.
- Ports 4001, 5001 and 6001 free. The ports come from the committed `Servers/IdentityServer/.env.Development`,
  which the apps load at start and which overrides your shell's values, so you cannot move them from the shell.
  A machine that runs the Identity container itself already uses them.
- No user secrets left over from older instructions. The sign-in server reads .NET user secrets after its
  environment variables, so an old `ConnectionStrings:IdentityConnection` secret would win and point your debug
  run at a real database. In each of the three project folders, check:

  % check: skip needs a Windows shell with the .NET SDK

  ```powershell
  dotnet user-secrets list
  ```

  It must print `No secrets configured for this application.` or only values that point at your own machine.

## 1. Start a throwaway SQL Server

Use the test stack's SQL Server container (`viking-annotation-sql` on `localhost,1433`):

```powershell
Viking/Servers/GrpcAnnotationService/scripts/Start-AnnotationTestStack.ps1
```

Its `sa` password is in `D:\Docker\Builds\AnnotationSql\.env` ([run the servers locally](run-the-servers-locally.md),
step 1). On first start the sign-in server creates two databases there by migration: `IdentityViking` (accounts,
groups, volumes, grants) and `IdentityPersistedGrants` (tokens and signing keys). The names are fixed in
`appsettings.json`.

## 2. Make a certificate for localhost

All three apps serve HTTPS with the certificate in their `SSL` settings. Without one, the sign-in server falls back to
the .NET development certificate, but the WebApi and the management site log `SSL certificate not found` and
answer plain HTTP, and sign-in between them fails. Export the .NET development certificate as PEM files and trust it:

% check: skip needs a Windows shell with the .NET SDK

```powershell
New-Item -ItemType Directory -Force $env:USERPROFILE\identity-dev
dotnet dev-certs https --trust
dotnet dev-certs https --export-path $env:USERPROFILE\identity-dev\localhost.pem --format Pem --no-password
```

The last command writes `localhost.pem` and `localhost.key`. Trusting it lets your browser and the apps' own calls
to each other (token checks, discovery) accept it.

## 3. Write the local settings file

Create `Viking/Servers/IdentityServer/.env`. Git ignores it; the apps find it by searching up from their folder.
Every `${NAME}` in the `appsettings*.json` files must have a value (empty is allowed), or the app stops at start.

```text
SQL_SERVER_HOST=localhost
SQL_SERVER_PORT=1433
SQL_SERVER_USER=sa
SQL_SERVER_PASSWORD=<the sa password from step 1>

IDENTITY_STANDALONE_HTTPS_PORT=5001
IDENTITY_WEBAPI_HTTPS_PORT=6001
IDENTITY_MANAGEMENT_HTTPS_PORT=4001

# Client secrets: any local random strings. Empty VIKING_* secrets leave those clients unregistered.
IDENTITY_SERVER_SECRET=<random>
IDENTITY_SERVER_API_SECRET=<random>
IDENTITY_SERVER_MVC_SECRET=<random>
IDENTITY_SERVER_RO_VIKING_SECRET=<random>
VIKING_SBFSEM_TOOLS_CLIENT_SECRET=
VIKING_CORRECTIONS_CLIENT_SECRET=
VIKING_SEGMENTATION_CLIENT_SECRET=
VIKING_GALLERY_TEM_CLIENT_SECRET=
VIKING_GALLERY_SEM_CLIENT_SECRET=
VIKING_REVIEW_CLIENT_SECRET=
VIKING_REVIEW_AGENT_WORKSTATION_SECRET=
VIKING_REVIEW_AGENT_BUILD2_SECRET=

# The certificate from step 2 (forward slashes)
SSL__CertificatePath=C:/Users/<you>/identity-dev/localhost.pem
SSL__KeyPath=C:/Users/<you>/identity-dev/localhost.key

# The appsettings files name identity.codepharm.net; point every URL at this machine instead.
VikingIdentityServerOptions__Authority=https://localhost:5001/
VikingIdentityServerOptions__ManagementPublicUrl=https://localhost:4001/
JwtBearerOptions__Authority=https://localhost:5001/
OAuth2IntrospectionOptions__Authority=https://localhost:5001/
WebApiOptions__BaseUrl=https://localhost:6001/
```

Leave `HOSTING_ENVIRONMENT` unset (it then means `Local`) and run as `Development`. Only that pair lets the apps
start without the production signing certificate and keep their data-protection keys unencrypted on disk.

## 4. Share one key ring between the sign-in server and the management site

Each app keeps its data-protection keys in a `DataProtectionKeys` folder under the folder it runs from. The
management site writes the login cookie and the sign-in server must read it, so both need the same keys. Point the
management site's folder at the sign-in server's with a junction:

% check: skip needs a Windows shell

```powershell
$id = Resolve-Path Viking/Servers/IdentityServer
New-Item -ItemType Junction -Path "$id/Viking.Identity.Server.WebManagement/DataProtectionKeys" -Target "$id/IdentityServerStandalone/DataProtectionKeys"
```

The sign-in server's folder holds a `.gitignore`, so the keys stay out of git.

## 5. Start the three apps

Open three PowerShell windows. In each, go to the project folder and start it in `Development`:

% check: skip needs a Windows shell with the .NET SDK

```powershell
Set-Location Viking/Servers/IdentityServer/IdentityServerStandalone
$env:ASPNETCORE_ENVIRONMENT = 'Development'
dotnet run --no-launch-profile
```

Then the same in `Viking.Identity.Server.WebApi` and in `Viking.Identity.Server.WebManagement`. Start the sign-in
server first: it applies the database migrations. Expect `Starting IdentityServer` and no `Fatal` line.

Check each one answers:

% check: skip needs the local Identity apps running

```powershell
curl.exe https://localhost:5001/.well-known/openid-configuration
curl.exe -o NUL -w "%{http_code}\n" https://localhost:4001/Account/Login
```

The first prints a discovery document whose `issuer` is `https://localhost:5001`. If it names
`identity.codepharm.net`, the URL overrides in step 3 did not load.

Without a Duende licence file the sign-in server runs unlicensed and says so in the log. That is fine on your
machine.

## 6. Make yourself the administrator

Open `https://localhost:4001/Account/Register` and register. The first account in an empty database becomes
**Admin**, and in `Development` its e-mail counts as confirmed, so you are signed in at once. Create organizations,
volumes and grants from the menus as on [manage users and permissions](manage-users-and-permissions.md).

## 7. Debug

In Visual Studio or Rider, **Attach to Process** and pick the `IdentityServerStandalone`,
`Viking.Identity.Server.WebApi` or `IdentityManagementWebsite` process. Attaching avoids the committed launch
profiles: the management site's `IdentityServer` profile sets a working folder (`workingDirectory`) that does not
exist on most machines.

Logs go to the console and, beside each project, to a daily JSON file (`IdentityServerApiLogs*.json`,
`IdentityManagerLogs*.json`, `IdentityServerManagement*.json`).

To stop, press Ctrl+C in each window. To start from empty databases, drop `IdentityViking` and
`IdentityPersistedGrants` in the SQL container and delete the `*.xml` files in `IdentityServerStandalone/DataProtectionKeys`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `No value found for configuration variable ...` | A `${NAME}` in an `appsettings*.json` file has no value. | Add `NAME=` to `.env` (step 3). |
| `IdentityServer signing certificate is missing or unusable. Refusing to start with developer signing credentials outside local Development.` | `ASPNETCORE_ENVIRONMENT` is not `Development`, or `HOSTING_ENVIRONMENT` is `Docker`. | Set `Development` and leave `HOSTING_ENVIRONMENT` unset. |
| `Data Protection requires the SSL certificate to encrypt keys at rest outside local Development.` | Same cause, in the management site. | Same fix. |
| `SSL certificate not found` (WebApi or management site), then the site answers on `http://` | No certificate in the `SSL` settings. | Step 2 and the two `SSL__*` lines of step 3. |
| `Failed to bind to address https://[::]:5001: address already in use.` | Another Identity (often the container) holds the port. | Debug on a machine without it; the ports cannot be moved from the shell. |
| `A network-related or instance-specific error occurred while establishing a connection to SQL Server.` | The SQL container is not running, or `SQL_SERVER_HOST`/`SQL_SERVER_PORT` are wrong. | `docker ps`, then step 1. |
| Logging in at the management site works, but a client's sign-in returns to the login page | The two apps do not share a key ring. | Step 4, then restart both. |
