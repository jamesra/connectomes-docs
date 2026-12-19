---
page-kind: explanation
sources:
  - Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs
  - "Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs (9f6da2d5b: deletes unreadable keys only when at least one stored key is readable; otherwise logs an error and deletes nothing)"
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs
  - Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Docker.json
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-identity.run.env
  - Viking-Net4.8:Clients/Common/IdentityEndpoints.cs
  - Viking-Net4.8:Clients/Viking/Viking/Properties/Settings.settings
  - "Duende IdentityServer 7.3.2 (package version in the Identity projects)"
---

# Moving the working Identity off the dev box

What moving the Identity that annotators sign in to, from the [dev box](../reference/host-layout.md#dev-box)'s legacy deploy to the `viking-identity`
stack on the web host, would do to its certificate-wrapped key ring and signing keys, and the ways it could be done.

```{important}
Under review with James (#174). No decision has been made and nothing has moved: the working Identity is still
the dev box's ([Update the Identity server safely](../how-to/update-the-identity-server-safely.md), "Which
Identity"). This page explains the consequences so the decision can be made; it is not a procedure. Statements
about what happens at start-up follow from the code in `sources:` and have not been tried live.
```

## What would change

The accounts, groups, volumes and grants do not move: both installations read the same kind of external SQL Server
databases (`SQL_SERVER_IDENTITY_DB` and `SQL_SERVER_GRANTS_DB`), and the stack would be pointed at the working ones.
What changes is everything around them:

| | Dev box (now) | `viking-identity` stack on the web host |
|---|---|---|
| Public address | `https://identity.codepharm.net:5001/` (sign-in), `:6001` (WebApi), `:4001` (management) | `https://<identity host>/`, `/webapi/` and `/manage/` on port 443, through `viking-proxy` |
| TLS certificate | Its own renewer and certificate volume | The shared `viking-certs` certificate ([Move a dev box service to viking-certs](../how-to/move-a-dev-box-service-to-viking-certs.md)) |
| Key ring folder | The checkout's `Servers/IdentityServer/DataProtectionKeys` | `Data/viking-identity/DataProtectionKeys` |
| Settings and secrets | Env files and `D:\Docker\mounted-configs\IdentityServer` | `Run/viking-identity/viking-identity.run.env`, the host `secrets.env`, `secrets.json` and `Duende_License.key` in the stack's secrets folder |
| How it is updated | Built from the dev box's live checkout | `stack.ps1 viking-identity rebuild`, built on the host from its checkout; the image is not published ([Deploy and update stacks](../how-to/deploy-and-update-stacks.md)) |

The settings and secrets are a copy; the address, the certificate and the key ring are what make the move more
than a redeploy.

## What the key ring protects, and what wraps it

- **The key ring** is a folder of ASP.NET Core data-protection keys, shared by the sign-in server and the
  management site so that a sign-in on one is accepted by the other. It protects the sign-in cookie and the
  one-time links in emails, and Duende IdentityServer uses it to protect what it stores in the grants database:
  its automatically created signing keys (published, but not used to sign while the certificate is loaded) and, by
  Duende's default, the stored grants (refresh tokens among them).
- **The certificate wraps the key ring.** In Docker, Identity encrypts each new key-ring file with the TLS
  certificate it loaded at start (`ProtectKeysWithCertificate`), and refuses to start without one. Only that
  certificate is offered for unwrapping. A key-ring file wrapped by another certificate cannot be read, even if the
  older certificate sits in an `archive` folder on disk.
- **The certificate also signs.** Identity registers the same certificate as its signing credential
  (`AddSigningCredential`), and Duende uses a configured credential before its automatic keys, so every token it
  issues is signed with the TLS key. Services check them against the keys Identity publishes, where the automatic
  keys appear too, unused ([Check Identity's token-signing keys](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md)).

So the key ring is useful only together with the certificate that wrapped it, and the grants database only
together with that key ring.

## What a new certificate does at start-up

When Identity starts with a key ring it cannot unwrap:

1. The sign-in cookie cannot be read: every browser session is signed out.
2. `SigningKeyRecovery` looks for stored signing keys it cannot unwrap. When none of them can be read, the usual case
   with a fresh key ring, it deletes nothing and logs an error starting
   `None of the <n> stored IdentityServer signing key(s) (<kids>) can be read with this data-protection key ring.`:
   another Identity server may still sign with them. The keys stay in the grants database until someone deletes them
   by hand. When only some cannot be read, it logs
   `Deleting IdentityServer signing key <kid> because its data-protection key is not in the key ring.` for each and
   deletes them. No token was signed with these automatic keys, so this alone breaks nothing.
3. Stored grants protected with the old ring, and emailed confirmation or password-reset links, no longer work.
4. With a new certificate, tokens are signed with the new key, and the old certificate's key is no longer
   published. Tokens signed before the restart are refused (`IDX10503`) until they expire, within an hour. The
   IIS annotation service may refuse the new tokens for up to 12 hours, because it re-reads the published keys
   only that often ([Check Identity's token-signing keys](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md),
   Troubleshooting).

Nobody's account, group or grant is lost; everyone signs in again, and links sent before the move must be sent
again. Items 1 to 3 happen on the dev box if its key ring folder is lost, and all four already happen at each
certificate renewal that makes a new private key: `viking-certs` (`renew-loop.sh`) does not pass `--reuse-key`, so
certbot makes a new private key at every renewal, about every 60 days.

## The address is a second, separate change

Tokens name their issuer, and every client checks it:

- Released Viking clients default to `https://identity.codepharm.net:5001/` (the client's `Settings.settings`). The
  client picks the old port-per-app layout for issuer ports 5001 and 5000 and the path layout (`/webapi/`) for any
  other port (`IdentityEndpoints.cs`).
- Each service and gallery on the stack hosts reads `VIKING_IDENTITY_URL` from `host.env`.
- A volume's VikingXML names Identity in `VolumeToEndpoint` (`Authentication` or `IdentityApi`;
  [Add a volume to the services, step 1](../how-to/add-a-volume-to-the-services.md)).

A move that keeps the address (the stack serving `identity.codepharm.net` on the same ports) changes none of
these. A move to `https://<identity host>/` needs a client setting change or release, a `host.env` change on every
host, and the VikingXML files updated, in addition to the key-ring effects above.

## Options

| Option | What it takes | Effect on users |
|---|---|---|
| 1. Stay on the dev box | Nothing. | None; Identity keeps depending on one desktop machine and its legacy deploy. |
| 2. Move and start a fresh key ring | Copy settings and secrets to the stack, point it at the same databases, start it at a quiet time. | Everyone signs in again once; emailed links from before the move stop working. Then again at each `viking-certs` renewal. |
| 3. Move and carry the key ring | Copy `DataProtectionKeys` and start the stack once with the dev box's current certificate and key, then switch to `viking-certs`. | Postpones the sign-out to the first certificate change; the switch to `viking-certs`, or its next renewal, signs everyone out anyway. More steps for little gain. |
| 4. Unwrap with a key that outlives the TLS certificate (code change) | A Viking change so the key ring is wrapped by a dedicated long-lived certificate kept as a stack secret (or so older certificates are accepted for unwrapping), then option 2 or 3. | One sign-out at the move, none at later renewals. Needs the Viking Server owner and James's decision. |

Whichever is chosen, the backups taken before an Identity update apply unchanged
([Update the Identity server safely, step 2](../how-to/update-the-identity-server-safely.md)), and the dev box's
deploy stays stopped, not removed, until the stack has run through a renewal
([Move a dev box service to its stack](../how-to/move-a-dev-box-service-to-its-stack.md)).
