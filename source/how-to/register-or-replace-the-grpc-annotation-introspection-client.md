---
page-kind: how-to
sources:
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (PolicySchemeSelector: reference tokens go to introspection; ClientId from IdentityServer__ClientId, secret from VIKING_ANNOTATION_CLIENT_SECRET, issuer from VIKING_IDENTITY_URL)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml"
  - "Viking:Servers/GrpcAnnotationService/scripts/Deploy-AnnotationGrpc.ps1 (where the secret is read from; Compose is missing message)"
  - "Viking:Servers/GrpcAnnotationService/config-template/build/docker-env-template.txt"
  - "Viking:Servers/IdentityServer/Identity.Configuration/IdentityApiResources.cs (PermissionsApiResourceName = Viking.Annotation)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerCustomResourceStore.cs (API resources take the api client's secret)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/VikingIdentityServerOptions.cs (GetClientSecret: api is ApiSecret)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Docker.json (ApiSecret from IDENTITY_SERVER_API_SECRET)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerVikingClientStore.cs (Viking sign-in clients issue reference tokens)"
  - "Viking:Servers/IdentityServer/DevTest/Config.cs (the test stack's grpc-annotation client)"
  - "Viking:deploy/stacks.psd1 and deploy/examples/example.viking-annotation.run.env"
  - "Read-only checks on the dev box, 2026-12-06: key names of RC1.env, RC2.env and .env.All.Docker; IdentityServer__ClientId in RC1.env and RC2.env; the RC1 and RC2 secrets compared, without printing, with IDENTITY_SERVER_API_SECRET in the running Identity container"
---

# Register or replace the gRPC annotation service's introspection client in Identity

Give a gRPC annotation service the client id and secret it uses to ask Identity whether a token is valid, check that
the pair works without printing it, and replace it after the Identity secret changes.

```{note}
This page follows the code and the dev box's working setup as read on 2026-12-06. None of the writing steps
(editing an env file, recreating Identity, redeploying a service) was run while it was written.
```

## What the pair is, and why it matters

Viking itself signs in with the `Viking` client and gets a signed JWT, which the service checks against Identity's
keys. The `api` client and the service and web clients (segmentation, correction, galleries, review site) get
**reference tokens**: short random strings that carry no claims. The gRPC annotation service cannot read those
itself, so for each such call it sends the token to Identity's introspection endpoint
(`/connect/introspect`) and signs that request with its own id and secret. If the pair is wrong, Identity refuses
the check, and every call with a reference token is refused: VikingAU stops before it reads an annotation. Tokens
that are JWTs are checked locally and do not need the pair.

The pair is not a client you create. In the code, Identity lets an **API resource** introspect, and authenticates it
with the secret of Identity's own `api` client:

| Setting in the annotation service | Must hold | Where Identity keeps it |
|---|---|---|
| `IdentityServer__ClientId` | `Viking.Annotation`, the API resource that owns the `Viking.Annotation` scope | Built into Identity's code; nothing to add on the management site |
| `VIKING_ANNOTATION_CLIENT_SECRET` | The same value as Identity's `IDENTITY_SERVER_API_SECRET` | Identity's env file (dev box) or the `viking-identity` run env |
| `VIKING_IDENTITY_URL` | The issuer that signs Viking's tokens | The address of that Identity |

So "registering" means copying one value; "replacing" means changing Identity's API secret and copying it again.
The management site has no page for this pair. Viking examples before `dev` 40f6e6bb said to register the pair there
and to generate the secret with `stack secrets new viking-annotation`; `stack.ps1` still offers that command, but the
value it makes is random and Identity does not know it, so introspection fails.

The {term}`test stack` is different: its own throwaway Identity has a `grpc-annotation` client with a fixed test
secret ([Run the servers locally](run-the-servers-locally.md)). Nothing on this page applies to it.

## Never show the value

The commands below move the value from file to file without printing it. Don't `cat` or `Get-Content` an env file,
don't run `docker inspect` on Identity without a filter, and don't paste a value anywhere. A value that was shown has
leaked: replace it (below). The general rules: [Rotate a secret](rotate-a-secret.md), "Never show the value".

## 1. Check the pair (reads only)

On the [dev box](../reference/host-layout.md#dev-box), in PowerShell 7. This compares the two RC services' secrets
with the one the running Identity holds, and prints only `same` or `DIFFERENT`:

% check: skip reads secrets on the dev box
```powershell
$c = 'identityserver-identity-all-services-1'
$api = ((docker inspect $c | ConvertFrom-Json)[0].Config.Env | Where-Object { $_ -like 'IDENTITY_SERVER_API_SECRET=*' }) -replace '^[^=]*=', ''
foreach ($v in 'RC1', 'RC2') {
    $f = "D:\Docker\Builds\GrpcAnnotationService\$v.env"
    $id = (Select-String -Path $f -Pattern '^IdentityServer__ClientId=(.*)$').Matches.Groups[1].Value
    $s = (Select-String -Path $f -Pattern '^VIKING_ANNOTATION_CLIENT_SECRET=(.*)$').Matches.Groups[1].Value.Trim().Trim('"')
    '{0}: ClientId {1}; secret {2}' -f $v, $id, $(if ($s -and $s -ceq $api) { 'same' } else { 'DIFFERENT' })
}
Remove-Variable api, s
```

Expected:

```text
RC1: ClientId Viking.Annotation; secret same
RC2: ClientId Viking.Annotation; secret same
```

The check compares with the **running** Identity, not its env file. If the env file was changed and Identity not yet
recreated, the two differ until it is.

The end-to-end check is a read-only VikingAU run against the service:
[Point VikingAU at a dev box gRPC annotation service](point-vikingau-at-a-dev-box-grpc-annotation-service.md),
step 5.

## 2. Register: copy the pair into a dev box service

For a new volume's env file, or when step 1 says `DIFFERENT` and Identity's secret is the right one.

The RC1 and RC2 services write to production databases. A redeploy needs the database owner's go-ahead
([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md), "Redeploy with a new build or changed settings").

1. Back up the env file and write the pair into it. Set `$v` to the volume. The value goes from Identity's env file
   to the annotation env file without being shown:

   % check: skip writes an env file on the dev box
   ```powershell
   $v = 'RC2'
   $f = "D:\Docker\Builds\GrpcAnnotationService\$v.env"
   Copy-Item $f "$f.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
   $src = 'D:\Docker\Builds\IdentityServer\.env.All.Docker'
   $api = ((Select-String -Path $src -Pattern '^IDENTITY_SERVER_API_SECRET=(.*)$').Matches | Select-Object -Last 1).Groups[1].Value.Trim().Trim('"')
   if (-not $api) { throw "No IDENTITY_SERVER_API_SECRET in $src" }
   $lines = Get-Content $f | Where-Object { $_ -notmatch '^(IdentityServer__ClientId|VIKING_ANNOTATION_CLIENT_SECRET)=' }
   $lines + 'IdentityServer__ClientId=Viking.Annotation' + "VIKING_ANNOTATION_CLIENT_SECRET=$api" | Set-Content -Encoding utf8 $f
   Remove-Variable api, lines
   ```

2. Check that `VIKING_IDENTITY_URL` in the env file is the Identity whose secret you copied (print only that key:
   `Select-String -Path $f -Pattern '^VIKING_IDENTITY_URL='`).
3. Redeploy the service with `-WhatIf` first, then for real, as in
   [Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md), "Redeploy with a new build or changed settings".
   A `docker restart` is not enough: it does not read a changed env file.
4. Run step 1 again, then the read-only VikingAU run.

## 3. Register on a host that runs the stacks

On a host with `viking-identity` and `viking-annotation` stacks ([Accounts and tokens](accounts-and-tokens.md)):

1. In `Run/viking-annotation/viking-annotation.run.env`, set `IdentityServer__ClientId=Viking.Annotation`.
2. Open `Run/viking-identity/viking-identity.run.env` and `Run/_host/secrets/secrets.env` in an editor. Copy the
   value of `IDENTITY_SERVER_API_SECRET` into `VIKING_ANNOTATION_CLIENT_SECRET` in the host secrets file. Don't run
   `stack secrets new viking-annotation` for this key: it makes a new random value that Identity does not know.
3. `stack viking-annotation restart`, then `stack doctor`.

If the annotation stack runs on another host than Identity, do item 2 on Identity's host, then copy the key to the
other host and restart the stack there:
`stack secrets copy VIKING_ANNOTATION_CLIENT_SECRET -From local -To <target>`.

(replace-the-introspection-secret)=

## 4. Replace the secret

Replace it when it leaked or on schedule. The value is Identity's API secret, so replacing it also changes what
Identity's own Permissions API uses; both are in the Identity container and change together.

Plan a short window. From the moment Identity is recreated until both annotation services are redeployed, they refuse
every call with a reference token. Recreating Identity also stops annotators: the WCF annotation service checks every
call's token with Identity, so plan it as in [Plan a window for recreating the dev box's
Identity](plan-a-window-for-recreating-the-dev-boxs-identity.md). No VikingAU run may be in progress: ask whoever runs one.

1. Get the database owner's go-ahead for redeploying RC1 and RC2.
2. Rotate the value in the dev box's Identity: [Rotate a secret](rotate-a-secret.md), step 2a, with
   `$k = 'IDENTITY_SERVER_API_SECRET'`. Its last command recreates Identity with the new value.
3. Copy the new value into both annotation env files: step 2 above, once with `$v = 'RC1'` and once with
   `$v = 'RC2'`, each followed by its redeploy.
4. Run step 1: both lines must say `same`. Then one read-only VikingAU run per volume.

Give the API secret a value of its own. It must not equal any other client's secret, such as the one built into
Viking desktop (`IDENTITY_SERVER_SECRET`, [Rotate a secret](rotate-a-secret.md), "Less common").

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| Step 1 says `DIFFERENT` | The env file holds another value, or Identity was recreated with a new API secret. | Step 2 for that volume. |
| Step 1 shows a ClientId other than `Viking.Annotation` (for example `REPLACE_WITH_INTROSPECTION_CLIENT_ID` or `grpc-annotation`) | The env file came from a template. | Step 2 writes the right id. |
| `Compose is missing:` ... `Introspection client secret: set VIKING_ANNOTATION_CLIENT_SECRET (the env file or the environment)` | The env file has no secret line. | Step 2. |
| `The env file still has placeholders for:` followed by `VIKING_ANNOTATION_CLIENT_SECRET` | The template's `REPLACE_WITH_...` value is still there. | Step 2. |
| VikingAU fails with status `Unauthenticated`; Viking desktop works | Introspection is refused: wrong id or secret, or `VIKING_IDENTITY_URL` names another Identity. | Step 1, then step 2. |
| `JWT authentication failed for gRPC request` in the service log | The token is a JWT from another issuer, or expired. Not an introspection fault. | Sign in again against the issuer in `VIKING_IDENTITY_URL`. |
