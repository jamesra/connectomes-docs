---
page-kind: explanation
sources:
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerVikingClientStore.cs (AccessTokenType.Reference for api, correction, segmentation, sam2-gallery-tem, sam2-gallery-sem, review-kit and sbfsem-tools; Viking, mvc, ro.viking and the review-site agents keep the default JWT; correction and segmentation carry only the Viking.Annotation scope so the Permissions API can introspect their tokens)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/VikingUserTokenGrantValidator.cs (viking_user_token grant: the WebApi launch exchange gets an api token for a user)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerCustomResourceStore.cs (the Viking.Annotation API resource and every volume resource carry the api client's secret; review-kit-api has no ApiSecrets: its JWTs are checked against the issuer's keys)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/IdentityApiResources.cs (PermissionsApiResourceName = Viking.Annotation, the client_id at /connect/introspect; must not be the OAuth client id api)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/VikingIdentityServerOptions.cs (GetClientSecret: api is ApiSecret)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Docker.json (ApiSecret from IDENTITY_SERVER_API_SECRET)"
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (PolicySchemeSelector: a Bearer token with a dot goes to JwtBearer, one without to the Introspection scheme; JwtBearer validates issuer, audience Viking.Annotation or Viking.Annotation.API, lifetime, signing key, types at+jwt and JWT; AddOAuth2Introspection with Authority VIKING_IDENTITY_URL, ClientId IdentityServer__ClientId, secret VIKING_ANNOTATION_CLIENT_SECRET, caching on by default; policy: scope Viking.Annotation plus VolumeRightsRequirement)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs (Introspection scheme as Viking.Annotation with the api secret, CacheDuration 5 minutes; JwtBearer audiences Viking.Annotation and Viking.Annotation.API; same dot rule; fallback policy requires an authenticated user)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs and Config.cs (cookie, Bearer and Introspection schemes)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Identity/AuthenticationManager.cs (the WCF annotation service introspects every call's token at the discovery document's introspection endpoint; no cache in the code)"
  - "Viking:Servers/IdentityServer/DevTest/Config.cs (the test stack's grpc-annotation client: client credentials, scope Viking.Annotation, fixed test secret)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/identity_client.py and Viking:Servers/GrpcSectionCorrectionService/IdentityAssignmentClient.cs (the segmentation and correction services get their own token by client credentials and call the Permissions API with it)"
---

# How Viking's sign-in tokens are checked

Identity hands out two kinds of access token, and each service checks them in one of two ways: a signed JWT is
checked by the service itself, and a reference token is checked by asking Identity ({term}`introspection`).

This matters for tracing because every read and every edit of an annotation carries one of these tokens. When the
check fails, the request is refused before it reaches the annotation database: nothing is written wrongly, but
nothing is written at all. Knowing which kind of token a program holds tells you which setting or which Identity
outage can stop it.

## Two kinds of token

A **JWT** (JSON Web Token) is a signed document. It holds its own claims: who the user is, which scopes they were
granted, when it expires. Any service that has Identity's public signing keys can check the signature and read the
claims without asking Identity again.

A **reference token** is a short random string that carries no claims. Identity keeps what it stands for. A
service that receives one cannot read it; it has to send it back to Identity and ask what it means.

The two are told apart by shape. A JWT is three parts joined by dots; a reference token has no dot. Every service
below uses that rule to choose how to check a token.

Which kind a program gets depends on the Identity client it signs in with:

| Client | Used by | Token |
|---|---|---|
| `Viking` | Viking desktop's own sign-in | JWT |
| `mvc` | The Identity management site | JWT |
| `ro.viking` | Read-only tools | JWT |
| The review site's agents | Agents that call the review site's API (scope `review.api` only) | JWT |
| `api` | Programs that use the Identity API, including a Viking session opened from a link on a web page (the launch exchange gets an `api` token for that user) | Reference |
| `segmentation`, `correction` | The segmentation and section-correction service containers, signing in as themselves | Reference |
| `sam2-gallery-tem`, `sam2-gallery-sem` | The annotation galleries | Reference |
| `review-kit` | The review site's browser sign-in | Reference |
| `sbfsem-tools` | The third-party SBFSEM-tools web application | Reference |

## Checking a JWT

The service fetches Identity's discovery document and signing keys from the issuer named in its settings, keeps
them, and then checks each JWT on its own: the signature, the issuer, the audience (`Viking.Annotation` or
`Viking.Annotation.API`), the token type, and that it has not expired. No call goes to Identity per request.

Two failures follow from this. A JWT signed by another Identity, or with a key the service has not seen, is refused
with `IDX10503` ([Check Identity's token-signing keys and what IDX10503 means](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md)).
A clock that is wrong on either side makes a valid token look expired or not yet valid
([Clock sync on the hosts and what a skewed clock breaks](clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md)).
In the gRPC annotation service's log both appear as `JWT authentication failed for gRPC request`.

## Checking a reference token: introspection

The service sends the token to Identity's introspection endpoint, `/connect/introspect`, and signs that request
with an id and secret of its own. Identity answers whether the token is active and, if it is, with its claims (user,
scopes, roles). The service then applies its own rules to those claims exactly as it would to a JWT's.

Identity does not let just any caller introspect. In this code the caller authenticates as an **API resource**,
not as an ordinary client, and Identity answers `active: false` when the caller is not an API that owns the
token's scopes. The API resource for annotation is `Viking.Annotation`, the resource that owns the
`Viking.Annotation` scope. Its secret is Identity's own `api` client secret (Identity's `ApiSecret`, set from
`IDENTITY_SERVER_API_SECRET`); the per-volume resources carry the same secret. So the id and secret a service
introspects with are not a client someone creates on the management site: the id is built into Identity's code,
and the secret is a copy of Identity's API secret. Setting that pair up is
[Register or replace the gRPC annotation service's introspection client in Identity](../how-to/register-or-replace-the-grpc-annotation-introspection-client.md).

If the pair is wrong, Identity refuses the check, and the service refuses every call that carries a reference
token. JWTs are checked locally and do not need the pair, so Viking desktop keeps working while a tool that holds
a reference token (VikingAU, for example) stops before it reads an annotation. That split is the usual sign of a
wrong introspection pair.

## Which services check tokens

| Service | JWTs | Reference tokens |
|---|---|---|
| gRPC annotation service | Checked locally against the issuer in `VIKING_IDENTITY_URL` | Introspected as `IdentityServer__ClientId` (`Viking.Annotation`) with `VIKING_ANNOTATION_CLIENT_SECRET`; results are cached by the introspection library |
| Identity's Permissions API (WebApi) | Checked locally | Introspected as `Viking.Annotation` with Identity's own API secret, which it already holds; results cached for 5 minutes |
| Identity management site | Browser sign-in by cookie; also accepts a Bearer JWT | Accepts introspected reference tokens |
| WCF annotation service (production Viking) | Every call's token, of either kind, is sent to Identity's introspection endpoint; the code keeps no cache | Same |
| Review site's API | JWTs with audience `review-kit-api`, checked against the issuer's keys | Not used: the `review-kit-api` resource has no secret, so it cannot introspect |

On the WCF annotation service, a missing, expired or revoked token is treated like no token: the caller can read (anonymous Read role) but not write.

The segmentation and section-correction services appear in the client table, not here as checkers of these
tokens: they sign in as their own clients and call the Permissions API with the reference token they get, to learn
which annotation contexts they serve.

After the token is accepted, the gRPC annotation service still requires the `Viking.Annotation` scope and this
server's volume rights (`<volume>.Read` to read, `<volume>.Annotate` to write). A valid token without them gives
`PermissionDenied`, not `Unauthenticated`
([Read the gRPC annotation service's log for one user report](../how-to/read-the-grpc-annotation-services-log-for-one-user-report.md)).

```{mermaid}
flowchart TB
    accTitle: How the gRPC annotation service checks a token
    accDescr: A request arrives with a Bearer token. A token with dots is a JWT and is checked locally against Identity's signing keys. A token without dots is a reference token and is sent to Identity's introspection endpoint. Either way, the service then checks the Viking.Annotation scope and the volume rights before it runs the call.
    R["Request with<br/>Bearer token"] --> D{"Token has<br/>dots?"}
    D -->|"yes: JWT"| J["Check signature,<br/>issuer, audience,<br/>expiry locally"]
    D -->|"no: reference"| I["Ask Identity<br/>/connect/introspect"]
    J --> S["Check scope and<br/>volume rights"]
    I --> S
    S --> C["Run the call"]
```

## What an Identity outage does

Because the two kinds are checked differently, losing Identity for a while does not stop everyone at once:

- **JWT holders on the gRPC service** (Viking desktop) keep working while the service still has Identity's signing
  keys; they need Identity again to sign in or when their token expires.
- **Reference-token holders** (VikingAU through the `api` client, the galleries, the review site's browser sign-in,
  the service containers) fail as soon as the service has to introspect a token it has not cached.
- **Annotators on the WCF annotation service** stop at once: it asks Identity about every call's token. This is why
  recreating the dev box's Identity needs a window
  ([Plan a window for recreating the dev box's Identity](../how-to/plan-a-window-for-recreating-the-dev-boxs-identity.md)).

The same split applies when Identity's API secret changes: every service that introspects with a copy of it
refuses reference tokens until it holds the new value, while JWT checks carry on.

## The test stack

The {term}`test stack` runs its own throwaway Identity. Its gRPC annotation service introspects as a
`grpc-annotation` client that holds the `Viking.Annotation` scope and has a fixed test secret. The test Identity serves HTTPS with a self-signed certificate, which the test stack trusts; it does not fetch Identity's metadata over HTTP. Nothing above about
copying Identity's API secret applies to it ([Run the servers locally](../how-to/run-the-servers-locally.md)).
