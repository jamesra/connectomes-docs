---
page-kind: how-to
sources:
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (AddSigningCredential(sslCert): the TLS certificate is the signing credential; options.KeyManagement left at Duende's default, so automatic key management is on; AddOperationalStore, so automatic keys are stored in the grants database)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs ('Deleting IdentityServer signing key {Kid} because its data-protection key is not in the key ring.', 'Removed {Count} unreadable IdentityServer signing key(s) ...')"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Data/Migrations/IdentityServer/PersistedGrantDb/PersistedGrantDbContextModelSnapshot.cs (table Keys: Id, Version, Created, Use, Algorithm, IsX509Certificate, DataProtected, Data)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerVikingClientStore.cs (which clients get JWTs and which get reference tokens)"
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (AddJwtBearer with Authority = VIKING_IDENTITY_URL, ValidateIssuerSigningKey; 'JWT authentication failed for gRPC request')"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs (AddJwtBearer with the issuer as Authority)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Identity/JwtMessageInspector.cs (ConfigurationManager<OpenIdConnectConfiguration> on the discovery document, never RequestRefresh; failures written only with Debug.WriteLine)"
  - "Duende IdentityServer 7.3.2, Services/Default/DefaultKeyMaterialService.cs (static signing credentials are tried before automatic keys; validation keys = automatic keys plus static ones); Duende key-management docs (rotation 90 days, propagation 14 days, retention 14 days, retired keys deleted)"
  - "Microsoft.IdentityModel 8.19.2 message strings: IDX10500, IDX10503, IDX20803; ConfigurationManager defaults (automatic refresh 12 hours, refresh on request at most every 5 minutes); JwtBearerOptions.RefreshOnIssuerKeyNotFound defaults to true"
  - "Read-only checks, 2026-12-07: the working Identity's public JWKS (one automatic key, one certificate key whose kid is the certificate's SHA-1 thumbprint followed by RS256); the certificate it serves (notBefore 2026-11-22 08:57 UTC); the issuer log of 2026-11-22 09:56 UTC (key-ring errors and 'Creating key', no 'Deleting IdentityServer signing key'). The SQL query in step 3 was not run by the writer."
---

# Check Identity's token-signing keys and what IDX10503 means

List the keys Identity signs and publishes tokens with, know when each one changes, and fix a service that refuses
tokens with `IDX10503` or `IDX10500`.

A service checks a JWT (a long token with dots, the kind Viking desktop gets) by its signature: the token names the
key that signed it (its `kid`), and the service looks that key up in the list Identity publishes
(`/.well-known/openid-configuration/jwks`). When the key is not in the list, the service refuses the token with
`IDX10503`. Reference tokens (the galleries, the review site, the section-correction and segmentation services) are
checked by asking Identity instead and never give `IDX10503`
([Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md),
"Tokens refused by a service").

Every step on this page only reads. It never prints key material: the public key list holds only public keys, and the
database query leaves out the `Data` column.

## Which keys Identity has

| Key | `kid` looks like | Signs tokens? | Stored | Changes when |
|---|---|---|---|---|
| Certificate key | The TLS certificate's SHA-1 thumbprint followed by `RS256` (40 hex digits + `RS256`) | Yes. Duende uses a configured certificate before its automatic keys. | Nowhere in Identity: it is the private key of the TLS certificate Identity loads at start | Every certificate renewal: certbot makes a new private key each time ([Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md)). |
| Automatic key (Duende key management) | 32 hex digits | No, while a certificate key is loaded. It is published, so tokens signed with it would validate. | Table `Keys` in the grants database (`SQL_SERVER_GRANTS_DB`), encrypted with the [key ring](rotate-identitys-data-protection-keys.md) | Every 90 days (announced 14 days before use, kept 14 days after, then deleted), and when Identity can't decrypt it after a key-ring change (`Deleting IdentityServer signing key ...`). |

So the event that breaks tokens is a certificate change. Automatic key rotation, and the deletion of an unreadable
automatic key, change the published list but no token's signature.

```{note}
`Program.cs` has the comment "KeyManagement is disabled", but the line that would disable it is commented out:
automatic key management is on, with Duende's defaults.
```

## 1. List the published keys

Anywhere with internet access, in PowerShell 7:

```powershell
(Invoke-RestMethod https://identity.codepharm.net:5001/.well-known/openid-configuration/jwks).keys |
    Select-Object kid, alg, @{ n = 'Kind'; e = { if ($_.x5t) { 'certificate' } else { 'automatic' } } }
```

Expect one `certificate` row and one or two `automatic` rows (two for about 14 days around each 90-day rotation).

## 2. Match the certificate key to the certificate Identity serves

% check: skip opens a TLS connection to the working Identity
```powershell
$tcp = [Net.Sockets.TcpClient]::new('identity.codepharm.net', 5001)
$ssl = [Net.Security.SslStream]::new($tcp.GetStream(), $false, { $true })
$ssl.AuthenticateAsClient('identity.codepharm.net')
$c = [Security.Cryptography.X509Certificates.X509Certificate2]::new($ssl.RemoteCertificate)
[pscustomobject]@{
    Kid        = $c.Thumbprint + 'RS256'
    NotBefore  = $c.NotBefore.ToUniversalTime().ToString('u')
    NotAfter   = $c.NotAfter.ToUniversalTime().ToString('u')
    RenewsFrom = $c.NotAfter.ToUniversalTime().AddDays(-30).ToString('u')
}
$tcp.Close()
```

`Kid` must equal the `certificate` row of step 1. `NotBefore` is about an hour before the certificate was issued
(Let's Encrypt back-dates it); Identity has signed with this key since its first restart after that. `RenewsFrom` is
the earliest time the next renewal, and so the next key change, can happen.

## 3. Read the automatic keys' dates

Optional; only the dates of the automatic keys, which do not sign. On the SQL Server Identity uses
(`SQL_SERVER_HOST` in `D:\Docker\Builds\IdentityServer\.env.All` on the [dev box](../reference/host-layout.md#dev-box)), in the grants
database, signed in the way you normally reach it:

% check: skip runs on the Identity SQL Server
```sql
SELECT Id, Version, Created, [Use], Algorithm, IsX509Certificate, DataProtected
FROM dbo.Keys
ORDER BY Created;
```

Never select `Data`: it is the private key. `Id` matches an `automatic` `kid` of step 1. `Created` older than about
90 days, with a second, newer key beside it, is a rotation in progress. `DataProtected` is `1` for every row.

## 4. Read a refused token's line

In the service's log ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md)), the
`IDX10503` line names the token's key and the keys the service tried:

```text
IDX10503: Signature validation failed. The token's kid is: '<kid>', but did not match any keys in TokenValidationParameters or Configuration. Keys tried: '<key list>'.
Number of keys in TokenValidationParameters: '0'.
Number of keys in Configuration: '<n>'.
```

Compare the token's `kid` with steps 1 and 2:

| Token's `kid` | Cause | Fix |
|---|---|---|
| 40 hex digits + `RS256`, not in step 1 | Signed with the certificate key from before the last renewal. Expected for up to an hour (the token's lifetime) after a renewal. | The person signs in again (close and reopen Viking). |
| In step 1, but not in `Keys tried` | The service still holds Identity's old key list. The gRPC annotation service and Identity's WebApi refresh their list when a token names an unknown key (at most every 5 minutes), so the next request works. | Nothing for those two; if it repeats for more than 5 minutes, restart that service's container. The IIS annotation service: see Troubleshooting. |
| Not in step 1 and not shaped like either kind, or `Keys tried` lists keys you don't see in step 1 | The token comes from another Identity, or the service trusts another Identity (its `VIKING_IDENTITY_URL`). Often seen with `IDX10205` too. | Sign in against the Identity the service names; see `IDX10205` on [Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md). |

## Troubleshooting

| Message | Where | Cause | Fix |
|---|---|---|---|
| `IDX10503: Signature validation failed. The token's kid is: '<kid>', but did not match any keys ...` | gRPC annotation service console (`JWT authentication failed for gRPC request`), Identity WebApi console (`[API]`) | Step 4. | Step 4. |
| `IDX10500: Signature validation failed. No security keys were provided to validate the signature.` | The same | The service got Identity's key list with no keys in it. | Run step 1. If it lists keys, restart the service so it reads them again. If not, Identity started without its signing certificate: read its start-up ([Update the Identity server safely](update-the-identity-server-safely.md), Troubleshooting). |
| `IDX20803: Unable to obtain configuration from: '<issuer>/.well-known/openid-configuration'` | The same | The service could not reach Identity, or does not trust its certificate. | Run step 1 from the service's host. A certificate error: [Renew the Identity certificate](renew-the-identity-certificate.md). |
| `Deleting IdentityServer signing key <kid> because its data-protection key is not in the key ring.` | Identity's issuer log at start | Identity could not decrypt an automatic key (the key ring or grants database changed) and deleted it. It does not sign tokens, so tokens keep working; the sign-outs of that event come from the key ring ([Rotate Identity's data-protection keys](rotate-identitys-data-protection-keys.md)). | Nothing for the keys. |
| Viking desktop signs in after a renewal, but a volume served by the IIS annotation service refuses its calls (from the code; not yet seen) | IIS; the service writes these failures to no log | That service reads Identity's key list at most every 12 hours and does not re-read it when a token names an unknown key, so it rejects tokens signed with the new certificate key until then. | Recycle the pool of `/<volume>/Annotation` in a quiet moment (IIS Manager, **Application Pools**, **Recycle**; as at the end of [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), step 4), or wait up to 12 hours. |
