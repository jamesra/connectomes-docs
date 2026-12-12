---
page-kind: explanation
sources:
  - "Viking:Servers/certbot/renew-loop.sh (one lineage TLS_CERT_NAME; names = TLS_HOSTNAMES or every VIKING_HOSTNAME_*, plus names.d/*.names on every cycle, a name under a listed wildcard dropped; certonly --keep-until-expiring --expand, no --reuse-key; publish_lineage writes fullchain/privkey/cert/chain/cert.pfx/.renewed-at; restart_labelled restarts every running container labelled viking.tls-reload=true; manual mode polls TLS_MANUAL_POLL_SECONDS and restarts the labelled containers when fullchain.pem or privkey.pem change; append_cross_certs)"
  - "Viking:Servers/certbot/docker-compose.yml (VIKING_HOSTNAME_* defaults, names.d mount, TLS_RENEW_INTERVAL_HOURS 12, TLS_MANUAL_POLL_SECONDS 300)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml, Servers/GrpcAnnotationService/docker-compose.yml, Servers/GrpcSectionCorrectionService/docker-compose.yml, Servers/docs/docker-compose.yml (label viking.tls-reload)"
  - "Viking:Servers/proxy/docker-compose.yml (bdb2cdb09: no viking.tls-reload label), Servers/proxy/templates/identity.conf.template and landing.conf.template (ssl_certificate $viking_identity_cert, a map defaulting to /certs/${TLS_CERT_NAME}/fullchain.pem, read per handshake)"
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (label viking.tls-reload); SegmentationServer/rebuild-and-start.ps1 (writes names.d/segmentation.names when SEGMENTATION_CERT_NAMES_DIR is set, then restarts viking-certs unless TLS_MODE is manual)"
  - "Viking:deploy/Install-IisCertificate.ps1 (imports cert.pfx into LocalMachine\\My, rebinds the https binding for the websvc host name, prints the serial)"
  - "connectomes-deploy:stack.ps1 (Invoke-CertsTool: status, push, push -From, reload, install-iis)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Receive-DockerHostCertificate copies the six files to the local Certs folder; Send-DockerHostCertificate: scp, optional CertKeyGid chown, then certs install-iis on Windows; on Linux certs reload only when no viking-certs container runs there (2024de6: \"viking-certs runs there: it restarts the TLS containers itself within its cycle (about 5 min).\"); Restart-TlsReloadContainers)"
  - "connectomes-deploy:host/example.targets.psd1 (CertPush on the compute and IIS targets, not on web); docs/segmentation-host.md 5d"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only: viking-certs built from Viking Servers/certbot at 44da99fa1 against Pebble; a second copy in manual mode on a copied Certs folder, restarting only a container with a rehearsal-only label. Copying newer files in (as certs push does) made the manual-mode renewer restart that container at its next poll."
---

(how-one-certificate-reaches-every-host)=

# How one certificate reaches every host

Where the shared TLS certificate is made, how it gets to the compute host and the IIS host, and when each service
starts using a new one.

Every `stack.ps1` service on the Pitt hosts sends the same certificate, for every public name
([TLS](../reference/viking/server/deployment/tls.rst)). Viking, the segmentation clients and browsers check it on
every connection, so a host that still sends an expired or wrong certificate stops annotation, segmentation or
sign-in for everyone who reaches it. Below, `<root>` is a host's `NORNIR_DOCKER_USER_ROOT`
([Host layout](../reference/host-layout.md)) and `<name>` is `TLS_CERT_NAME`.

On the web host, the certificate is made and used at once:

```{mermaid}
flowchart TB
    accTitle: Where the shared certificate is made
    accDescr: viking-certs on the web host reads the list of names and asks the certificate authority every 12 hours. It publishes the files to the web host's Certs folder and restarts the web host's labelled services.
    names["Names"] --> vc["viking-certs"]
    ca["Authority"] <-->|"12 h"| vc
    vc --> pub["Certs folder"]
    pub --> web["Web host<br/>services restart"]
```

The other hosts get it only when someone pushes it:

```{mermaid}
flowchart TB
    accTitle: How the certificate reaches the other hosts
    accDescr: Someone runs stack.ps1 certs push, on the web host or from the dev box. It copies the files to the compute host, whose own viking-certs restarts the segmentation servers within about 5 minutes (the push restarts them itself only when no viking-certs runs there), and to the IIS host, where the certificate is imported and websvc is rebound.
    pub["Web host<br/>Certs folder"] --> push["certs push<br/>(by hand)"]
    push --> comp["Compute host"]
    push --> iis["IIS host"]
```

The sections below say what each step does, and the table under "When each service starts using it" says which
services restart.

## Where it is made

Only the web host asks a certificate authority. Its `viking-certs` container keeps one certbot lineage, named
`TLS_CERT_NAME`, and checks it at start and every `TLS_RENEW_INTERVAL_HOURS` (12). Certbot asks for a new
certificate only when fewer than 30 days are left, or when the list of names changed. Which authority it asks
depends on `TLS_MODE` (`letsencrypt` or `acme-eab`):
[Switch the web host between Let's Encrypt and ACME-EAB](../how-to/switch-the-web-host-between-lets-encrypt-and-acme-eab.md).

The list of names is built on every check from three places:

1. `TLS_HOSTNAMES` in `host.env`, when set. It replaces the default list.
2. Otherwise every `VIKING_HOSTNAME_*` the stack knows (identity, websvc, annotation, corrections, segmentation,
   the galleries), each `<label>.<domain>` by default.
3. Every `*.names` file in `<root>/Data/viking-certs/names.d/`, added to either list. The segmentation stack writes
   `segmentation.names` there for its model names; operators add their own files
   ([Add a name to the shared certificate](../how-to/add-a-name-to-the-shared-certificate.md)).

A name one label under a wildcard in the list is left out, because the wildcard covers it.

Each new certificate comes with a new private key: the renewer never reuses one.

## Where it is published

After each check the renewer copies the lineage to `<root>/Certs/<name>/` on the web host: `fullchain.pem`,
`privkey.pem`, `cert.pem`, `chain.pem`, `cert.pfx` (for IIS) and `.renewed-at`. When the chain ends at a root that
older gRPC clients lack, it appends a pinned cross-certificate first ([TLS](../reference/viking/server/deployment/tls.rst),
Cross-certificates). If the files changed, it restarts every running container on that host labelled
`viking.tls-reload=true`. `viking-proxy` does not carry the label (below).

## When each service starts using it

Most services read the certificate files only at start, and pick up a new certificate when they restart. `viking-proxy`
is the exception: both of its TLS listeners (the Identity name and its landing page) read
`/certs/<name>/fullchain.pem` again at each new connection, so it serves a new certificate at once, with no restart
that would cut every name it routes.

| Host | Services | What restarts them | When |
|---|---|---|---|
| Web host | `viking-proxy` | Nothing: it reads the files at each new connection | At once, from the next connection |
| Web host | Identity, the gRPC annotation and correction services, the documentation site | The web host's `viking-certs` | At once, in the same check that got the certificate |
| Compute host | The segmentation model servers | The compute host's own `viking-certs` (`TLS_MODE=manual`): it sees the files `stack.ps1 certs push` copied at its next poll (every 5 minutes) and restarts them. When no `viking-certs` runs there, the push runs `certs reload` itself. | Within 5 minutes after someone runs the push |
| IIS host | `websvc`: WCF annotation, OData, export, tiles | `certs push` runs `certs install-iis` there: it imports `cert.pfx` and points the `websvc` https binding at it | Only after someone runs the push; the WCF annotation server may also need its serial number changed ([Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md)) |

If `docker inspect viking-proxy` shows the label on the running proxy, `viking-certs` restarts it at each renewal,
cutting every name for a few seconds; `stack.ps1 viking-proxy up` from a current Viking checkout recreates it without
the label.

The proxy decrypts only the Identity name and its own landing page. Every other name passes through it encrypted,
so each service sends its own copy of the certificate: that is why each copy must be renewed.

Nothing pushes by itself. Between a renewal on the web host and the next push, the compute host and the IIS host
send the previous certificate. That is harmless while it is still valid, but the push must happen before it expires.
`stack.ps1 certs status` on each host shows the expiry of the copy that host has.

## A certificate installed by hand, and manual mode

`viking-certs` never replaces a published certificate with an older one of its own, so a certificate installed by
hand stays even while renewals fail. The web host's renewer is still switched to `TLS_MODE=manual` while it is in
use ([Install the shared certificate by hand when renewal fails](../how-to/install-the-shared-certificate-by-hand-when-renewal-fails.md)),
for two reasons:

- In `manual` mode the renewer finishes the installed files within 5 minutes: it adds the cross-certificates that old
  gRPC clients, among them the released Viking client, need ([TLS](../reference/viking/server/deployment/tls.rst),
  Cross-certificates), rebuilds `cert.pfx`, and restarts the TLS services so they load the result.
- In `letsencrypt` or `acme-eab` mode, the first renewal that works replaces the installed certificate at once, at
  whatever hour that happens, and signs out the web host's Identity users. In `manual` mode the operator chooses
  that moment by switching back.

## Where the push runs from

`certs push` runs on a machine that has `targets.psd1` with an SSH login to each host:

- **On the web host**, it copies `<root>/Certs/<name>/` to every target with `CertPush = $true` (the compute host and
  the IIS host in `host/example.targets.psd1`).
- **On the dev box**, `stack.ps1 certs push -From web` first fetches the six files from the web host into the dev
  box's own `<root>/Certs/<name>/`, then pushes them. A copy of the private key then stays on the dev box. When
  `TLS_KEY_GID` is set on the web host, the account that fetches must be in that group to read `privkey.pem`.

The dev box's own public names (`identity.codepharm.net` and the others) use other certificates with their own
renewers; this certificate does not reach them
([Which public names the dev box serves](which-public-names-the-dev-box-serves.md)).

## What a new certificate does to people

A new certificate means a new key, and Identity uses that key to sign tokens and to unwrap its key ring. When
`viking-certs` restarts Identity, everyone is signed out, and services may refuse tokens signed with the old key for
up to an hour (`IDX10503`). The IIS annotation service reads Identity's key list at most every 12 hours, so recycle
its pool after a renewal. Details and the notice to send:
[Tell users before an Identity certificate renewal](../how-to/tell-users-before-an-identity-certificate-renewal.md)
and [Check Identity's token-signing keys](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md).

## Related pages

- [Add a name to the shared certificate](../how-to/add-a-name-to-the-shared-certificate.md)
- [Switch the web host between Let's Encrypt and ACME-EAB](../how-to/switch-the-web-host-between-lets-encrypt-and-acme-eab.md)
- [Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md)
- [Get and renew a certificate for an nginx volume server](../how-to/get-and-renew-a-certificate-for-an-nginx-volume-server.md)
