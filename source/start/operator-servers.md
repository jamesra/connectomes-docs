---
page-kind: landing
---

# Start here: run the servers

For people who run the hosts and services that publish volumes to Viking. Building the volumes is on
[Build volumes with Nornir](operator-nornir.md).

## First steps

1. [Architecture: context and containers](../explanation/architecture/index.md): what runs where.
2. [Host layout](../reference/host-layout.md): the folders on a host.
3. [Set up a new operator machine](../how-to/set-up-a-new-operator-machine.md): the machine you deploy from, its
   {term}`targets file` and your SSH key.
4. [Check the services each day](../how-to/check-the-services-each-day.md): the daily health check.
5. [Deploy and update stacks](../how-to/deploy-and-update-stacks.md): roll out a change.
6. [Add a volume to the services](../how-to/add-a-volume-to-the-services.md): publish a volume. Its database comes
   first: [Create and register a volume database](../how-to/create-and-register-a-volume-database.md).

## A new installation

1. [Ports and remote access](../reference/ports-and-remote-access.md): the firewall request.
2. [Accounts and tokens](../how-to/accounts-and-tokens.md): the requests that take time, and the secrets.
3. [Set up the server hosts](../how-to/set-up-server-hosts.md): bare OS to running stacks.

## Update the services

- [Stack commands](../reference/stack-commands.md): every `stack.ps1` option.
- [Read stack.ps1 doctor output line by line](../how-to/read-stack-doctor-output-line-by-line.md): every
  [OK]/[WARN]/[FAIL] line in order, which warnings are normal, and the fix.
- [Read a stack's health line in stack.ps1 status and up](../how-to/read-a-stacks-health-line-in-stack-ps1-status.md):
  every `[OK  ]`, `[WARN]` and `[FAIL]` health line, its cause and fix; `status` exits 0 even on `[FAIL]`.
- [Undo a bad run-env or host.env change on one stack](../how-to/undo-a-bad-run-env-or-host-env-change-on-one-stack.md):
  find what changed with values hidden, rehearse with `config -Root`, put it back, `up`, check.
- [How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md):
  env file order, overlays, `compose.generated.yaml`, profiles and `STACK_PROFILES=none`.
- [How models.json becomes compose.generated.yaml and the segmentation servers](../explanation/how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md):
  the model script's files, what one row becomes, and how each row's network sets the proxy route.
- [Turn a compose profile on or off safely](../how-to/turn-a-compose-profile-on-or-off-safely.md): `STACK_PROFILES`
  or `-Profile`, and `down -Profile` to remove a profile's containers (for example `local-sql`).
- [Rehearse a stack change on a scratch layout](../how-to/rehearse-a-stack-change-on-a-scratch-layout.md): `config`
  and `doctor` with `-Root` on a copy, or up/down on a throwaway stack; on the host itself, never with `-Target`.
- [Check what stack.ps1 up would change on a host](../how-to/check-what-stack-ps1-up-would-change-on-a-host.md):
  the code -Sync brings, settings changed since the container started, moved tags, orphans; up, rebuild or nothing. Read-only.
- [Recreate one container after its bind-mounted script or setting changed](../how-to/recreate-one-container-after-its-bind-mounted-file-or-setting-changed.md):
  which service reads which mounted file only at start; `restart -Service` with `--no-deps`; check by hash.
- [Find and read a stack's saved before-action console logs](../how-to/find-and-read-a-stacks-saved-before-action-console-logs.md):
  when they are saved, how to read them, what to look for.
- [Read stack.ps1 config and up refusals](../how-to/read-stack-ps1-config-and-up-refusals.md):
  every "not configured" line, stop and warning (including the env-file `$` warning) with its cause and fix.
- [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md): record the
  exact image each host runs.
- [Roll back an image](../how-to/roll-back-an-image.md): when an update goes wrong.
- [Apply a security fix to a container image](../how-to/apply-a-security-fix-to-a-container-image.md): when an
  advisory names software in a server container.
- [Patch the OS, Docker or NVIDIA driver](../how-to/patch-a-host.md): update the host under the containers.
- [Move a dev box service to its stack](../how-to/move-a-dev-box-service-to-its-stack.md): replace a legacy
  deploy with its `stack.ps1` stack.
- [Plan a maintenance window](../how-to/plan-a-maintenance-window.md): what users lose, when to do it, stop and
  start order, what to tell people.
- [Tell users about a change](../how-to/tell-users-about-a-change.md): the channel and the notice for releases,
  sign-outs, outages and retired volumes.
- [Find which build each service container runs](../how-to/find-which-build-each-service-container-runs.md): tag
  compared with the running image, the registry and the pinned release, read-only.
- [Update a stack after a floating-tag pull](../how-to/update-a-stack-after-a-floating-tag-pull.md): pull, recreate,
  and prove by digest the container moved.
- [Check that the documentation site serves the latest build, and roll it back](../how-to/check-and-roll-back-the-documentation-site.md):
  a stale or bad build, the sync log, and putting an earlier build back.
- [Route a name through the web host's proxy](../how-to/route-a-name-through-the-web-hosts-proxy.md): VIKING_UPSTREAM_*
  keys, models.d files, the default upstream the load balancer's health checks reach; nginx -t and curl checks first;
  reload or restart: which change needs which.
- [Read the proxy's logs for one name](../how-to/read-the-proxys-logs-for-one-name.md): grep one name in the proxy's
  per-connection log, read its fields, and tell a refused, unresolved or misrouted upstream from a down service.
- [Run the web host's proxy behind a TLS-terminating load balancer](../how-to/run-the-web-hosts-proxy-behind-a-tls-terminating-load-balancer.md):
  PROXY_HTTP_REDIRECT=off, what port 80 answers, the balancer's health checks.

- [Give the proxy and Identity their own address on the public VLAN](../how-to/give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md):
  the {term}`macvlan` overlays, IT prerequisites, checks from outside the host, roll back.
- [Move a gRPC service stack to another host](../how-to/move-a-grpc-service-stack-to-another-host.md):
  viking-annotation or viking-corrections, keeping the public name; settings, secrets, maps, certificate, proxy switch, roll back.
- [Retire a stack from a host](../how-to/retire-a-stack-from-a-host.md):
  down, host lists, its name on the proxy and certificate, then images and Data/ after a 14-day keep period.
- [Add a new host to the deployment](../how-to/add-a-new-host-to-the-deployment.md):
  layout, host.env, host secrets, targets.psd1 entry, certificate push, first stack, checks.
- [Set up a new operator machine](../how-to/set-up-a-new-operator-machine.md): a Windows or Linux machine that
  deploys with `-Target` and runs no services; checkouts, targets file, your own key, and what it must not hold.
- [Set up the operator machine's targets file](../how-to/set-up-the-operator-machines-targets-file.md): one entry per
  host, each field read from the host (doctor, secrets list, host.env), then checked.
- [Check that every operator machine's targets file agrees with the hosts](../how-to/check-that-every-operator-machines-targets-file-agrees-with-the-hosts.md):
  Os, Root, Stacks and Repos compared with each host's own list and checkouts, read-only.
- [Rehearse an operator machine's first deploy against one host](../how-to/rehearse-an-operator-machines-first-deploy-against-one-host.md):
  doctor, secrets list, config, redacted config -Render and env against one host, all read-only.
- [Add or remove an operator's SSH key on every host](../how-to/add-or-remove-an-operators-ssh-key-on-every-host.md):
  list every host's keys from the targets file, add or remove one by its key, check.
- [Read stack.ps1 -Target SSH failures](../how-to/read-stack-ps1-target-ssh-failures.md): every message a forwarded
  command prints when SSH, the host's pwsh or launcher, or -Sync fails, with cause and fix.
- [Check and renew the hosts' registry tokens](../how-to/check-and-renew-the-hosts-registry-tokens.md): which GitHub
  token each host pulls with (name and expiry only), renew without downtime, delete the old one.
- [Find where a stack's setting or secret is set](../how-to/find-where-a-stacks-setting-or-secret-is-set.md):
  which env file wins, what stack.ps1 adds, what the compose file overrides, and the container compared with each file without printing values.

## IIS host

- [Build or rebuild the IIS host](../how-to/build-or-rebuild-the-iis-host.md): the order to bring up a new IIS host.
- [Deploy the IIS services and roll back](../how-to/deploy-the-iis-services-and-roll-back.md): new OData, Export or
  annotation binaries, and how to put the backup back.
- [Add or remove a volume's test IIS applications](../how-to/add-or-remove-a-volumes-test-iis-applications.md): run
  the Debug build against one volume.
- [Deploy and check the Export Portal](../how-to/deploy-and-check-the-export-portal.md): the static /Export page
  scientists build export URLs on.
- [Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md): put each renewed
  certificate on the IIS host.
- [Change an IIS pool account's password](../how-to/change-an-iis-pool-accounts-password.md): every pool, folder,
  service and task on that account in one window.
- [Check the IIS host's health](../how-to/check-the-iis-host.md): pools, 500s, event log and disk on the IIS host.
- [Diagnose and repair a volume's Export application](../how-to/diagnose-and-repair-a-volumes-export-application.md):
  exports fail or come from the wrong volume.
- [Back up and restore the IIS host's per-volume configuration](../how-to/back-up-and-restore-the-iis-volume-configuration.md):
  pools, applications, connection strings and scales.
- [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md): find the scripts and services behind OData
  load or 500s.
- [Read the Export service's log for one failed export](../how-to/read-the-export-services-log-for-one-failed-export.md):
  the stdout file for the time, what each line means, OData causes and refused requests; read-only.
- [Find why one Viking save failed on the WCF annotation server](../how-to/find-why-one-viking-save-failed-on-the-wcf-annotation-server.md):
  the Details text, the IIS line, then event 1309 and the other Application log sources; read-only.

## Volume lifecycle

- [Create and register a volume database](../how-to/create-and-register-a-volume-database.md): the database a volume
  needs before it is published.
- [Add a volume to the services](../how-to/add-a-volume-to-the-services.md): publish a volume.
- [Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md): VikingXML,
  Identity Registration, correction set, volume positions and export, in order.
- [Retire a volume](../how-to/retire-a-volume.md): take a volume out of service and archive its database.
- [Retire a volume's IIS applications and pools](../how-to/retire-a-volumes-iis-applications-and-pools.md): remove its
  applications and the pools only it used.
- [Bring a retired volume back read-only](../how-to/bring-a-retired-volume-back-read-only.md): a public, view-only
  volume.
- [How a volume's UserSettings.xml is served and updated](../explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md):
  where annotators' hotkeys come from and when clients refresh.
- [Check a volume's annotation schema version before publishing it](../how-to/check-a-volumes-annotation-schema-version-before-publishing-it.md):
  the read-only DBVersion comparison; James deploys missing steps.
- [How one schema step travels from a commit to each volume](../explanation/how-one-schema-step-travels-from-a-commit-to-each-volume.md):
  who applies it, which servers must be rebuilt, in what order.

## Identity, users and certificates

- [Manage users and permissions](../how-to/manage-users-and-permissions.md): who may open and edit each volume.
- [Update the Identity server safely](../how-to/update-the-identity-server-safely.md): deploy a new Identity build.
- [Renew the Identity certificate](../how-to/renew-the-identity-certificate.md): keep sign-in working.
- [Reissue the shared certificate after a key leak](../how-to/reissue-the-shared-certificate-after-a-key-leak.md):
  a new key now and the old certificate revoked, with `stack.ps1 certs reissue`; signs everyone out.
- [Rotate the Cloudflare token and the Let's Encrypt account](../how-to/rotate-the-cloudflare-token-and-lets-encrypt-account.md):
  replace the credentials certificate renewal uses.
- [Set up and check the Duende licence key](../how-to/set-up-and-check-the-duende-licence-key.md): license sign-in
  and confirm it loaded.
- [Move a dev box service to viking-certs](../how-to/move-a-dev-box-service-to-viking-certs.md): retire the
  per-service certificate renewers.
- [Rotate a secret](../how-to/rotate-a-secret.md): replace any other secret or token.
- [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md): what
  the move does to the key ring (under review).
- [Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md):
  the proxy, and each name's container, deploy and certificate.
- [Plan a window for recreating the dev box's Identity](../how-to/plan-a-window-for-recreating-the-dev-boxs-identity.md):
  who loses what, and the order to check the services that depend on it.
- [Get and renew a certificate for an nginx volume server](../how-to/get-and-renew-a-certificate-for-an-nginx-volume-server.md):
  viking-certs on a proxy host or on its own.
- [Troubleshoot Identity sign-in failures by log line](../how-to/troubleshoot-identity-sign-in-failures-by-log-line.md):
  from a login message or a refused token to the log line and the fix.
- [Find and read Identity's log files](../how-to/find-and-read-identitys-log-files.md): where the issuer, WebApi and
  management site log, how long the logs are kept, read-only.
- [Add or change a web application's redirect URIs in Identity](../how-to/add-or-change-a-web-applications-redirect-uris-in-identity.md):
  let a gallery, the review site or SBFSEM-tools send people back to a new address.
- [Rotate Identity's data-protection keys](../how-to/rotate-identitys-data-protection-keys.md): check the key ring,
  what rotates by itself, replace it after a leak, and what people see.
- [Check Identity's token-signing keys and what IDX10503 means](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md):
  which key signs tokens, when it changes, and fixing a service that refuses tokens; read-only.
- [Tell users before an Identity certificate renewal](../how-to/tell-users-before-an-identity-certificate-renewal.md):
  find the renewal date and hour, and the sign-out notice.
- [Add a name to the shared certificate](../how-to/add-a-name-to-the-shared-certificate.md): names.d, wildcard
  limits, the restart that signs everyone out, and certs push to the other hosts.
- [What the services see as the client address](../explanation/what-the-services-see-as-the-client-address.md):
  behind the balancer and proxy; what that means for logs, rate limits and Identity's records.

- [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md): viking-certs,
  names.d, certs push to the compute and IIS hosts, and when each service reloads.
- [Switch the web host between Let's Encrypt and ACME-EAB](../how-to/switch-the-web-host-between-lets-encrypt-and-acme-eab.md):
  one sign-out at a time you choose; rehearse with Pebble first.
- [Check and push the shared certificate after each renewal](../how-to/check-and-push-the-shared-certificate-after-each-renewal.md):
  the fingerprint each host sends, read from outside, then certs push to the hosts that differ.
- [Recover from an expired certificate on one host](../how-to/recover-from-an-expired-certificate-on-one-host.md):
  what users see, the order, when the fix signs everyone out; with a Pebble practice run.
- [Install the shared certificate by hand when renewal fails](../how-to/install-the-shared-certificate-by-hand-when-renewal-fails.md):
  switch viking-certs to manual first, certs manual, push, and go back to automatic renewal.
- [Move Identity to another host](../how-to/move-identity-to-another-host.md):
  the viking-identity stack with the same certificate, key ring, databases and client secrets; proxy switch, sign-in checks, consumer restart order, roll back.
- [Read viking-certs' renew log](../how-to/read-viking-certs-renew-log.md): what each 12-hour check prints when it
  renews, finds nothing due or fails, the restart lines, and the cause of a failure.
- [Keep one calendar of every expiring token, licence and certificate](../how-to/keep-one-calendar-of-every-expiring-token-licence-and-certificate.md):
  every end date, the read-only command for it, who renews it, and the page.

## Segmentation and section correction

- [Operate the segmentation server](../how-to/operate-the-segmentation-server.md): run the models Viking calls.
- [Operate the section-correction service](../how-to/operate-the-section-correction-service.md): see when each
  volume's correction maps were built, and rebuild them.
- [Export a training set](../how-to/export-a-training-set.md): image crops and masks from traced
  outlines.
- [Export a training set from another lab's volume](../how-to/export-a-training-set-from-another-labs-volume.md):
  tiles through its VikingXML and outlines through its OData, without a copy of the volume.
- [Train a segmentation model](../how-to/train-a-segmentation-model.md): fine-tune on a training set.
- [Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md): check a model's
  output.
- [Segmentation server error messages](../reference/segmentation-server-error-messages.md): what Viking shows when
  a segment request fails, and the fix.
- [Section-correction service messages](../reference/section-correction-service-messages.md): every log line and
  error of the correction service, what Viking and exports show, and the fix.
- [Run training and serving on one GPU safely](../how-to/run-training-and-serving-on-one-gpu.md): pause and resume a
  training run around segmentation, Nornir registration and evaluation.
- [Operate the training container and the galleries](../how-to/operate-the-training-container-and-the-galleries.md):
  start, stop and check the trainer and the TEM and SEM galleries, and what each outage stops.
- [Read the gallery-router's and the galleries' logs](../how-to/read-the-gallery-routers-and-the-galleries-logs.md):
  follow a reviewer's sign-in through the router, gallery and Identity; not found, review required, missing grants.
- [Watch a training run's health](../how-to/watch-a-training-runs-health.md): log markers, dashboard and TensorBoard,
  and when to tell the run's owner.
- [Evaluate a model and decide whether to serve it](../how-to/evaluate-a-model-and-decide-whether-to-serve-it.md):
  which numbers decide, and the hand-off to the segmentation server.
- [Mirror and select a training set on the WSL disk](../how-to/mirror-and-select-a-training-set-on-the-wsl-disk.md):
  check space, copy a set, move `current` safely.
- [Mount the NAS in WSL for the training mirror](../how-to/mount-the-nas-in-wsl-for-the-training-mirror.md): the
  read-only `/mnt/y` share the mirror copies from.
- [Restore the gallery review lists from a backup](../how-to/restore-the-gallery-review-lists-from-a-backup.md): put
  a volume's approve and reject lists back.
- [Fix a broken /storage4 mount in the training container](../how-to/fix-a-broken-storage4-mount-in-the-training-container.md):
  before a run's save fails.
- [How the segmentation model containers share one image tag but run different builds](../explanation/how-the-segmentation-model-containers-share-one-image-tag-but-run-different-builds.md):
  why models on one host run different server code, and when that matters.
- [Route a segmentation model from a compute host to the web host's proxy](../how-to/route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md):
  the map line, copying it to the proxy, and checking it read-only.

- [Run the proxy and segmentation on one host over the backend network](../how-to/run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md):
  `VIKING_BACKEND_NETWORK`, `compose.backend.yaml`, model rows by container name, roll back.
- [Before creating a Docker network on a shared host](../how-to/before-creating-a-docker-network-on-a-shared-host.md):
  an explicit 10.x /24 for every new network, so Docker never numbers one into a LAN range.
- [Retire or rename a segmentation model row safely](../how-to/retire-or-rename-a-segmentation-model-row-safely.md):
  what `model -Remove` leaves behind and the order to clean it up.
- [Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md): Viking, Identity, DNS,
  the proxy's name map and the model container, and what fails at each hop.
- [Check which model answered an outline](../how-to/check-which-model-answered-an-outline.md): GetServerStatus
  through the proxy, the Serving line, Viking's diagnostic log, the result store, and what the model_id check covers.
- [Move a segmentation model between networks without a gap](../how-to/move-a-segmentation-model-between-networks-without-a-gap.md):
  a second row on the new network, swap host names, nginx reload, retire the old row.
- [Compare two segmentation models on the same cells](../how-to/compare-two-segmentation-models-on-the-same-cells.md):
  card scores of both models in the gallery, both proposals in Viking, and which model the result store holds for each cell.
- [Run and check the gallery's card scorer](../how-to/run-and-check-the-gallerys-card-scorer.md): start, check and stop
  the scorer (`--serve`), its heartbeat, and "no card scorer is running for this volume".
- [Read the segmentation server's request log for one user report](../how-to/read-the-segmentation-servers-request-log-for-one-user-report.md):
  find one annotator's request by time, location or click, read each line, and tell a timeout from a model that found
  nothing and a server fault.

## Back up and restore data

- [Back up the server data](../how-to/back-up-the-server-data.md): what to back up and how.
- [Test a restore](../how-to/test-a-restore.md): prove the backups work.
- [Restore one volume's annotation database](../how-to/restore-a-volume-annotation-database.md): after a bad edit.
- [Recover annotation history from change data capture](../how-to/recover-annotation-history-from-change-data-capture.md):
  read an edit's history; the database owner runs it.
- [Watch the change-data-capture job and transaction log](../how-to/watch-the-change-data-capture-job-and-transaction-log.md):
  keep the edit history from filling the log.
- [Back up the annotation transaction log](../how-to/back-up-the-annotation-transaction-log.md): scheduled full and
  log backups, restore to a point in time.

## When a host fails

- [Troubleshoot the server hosts](../how-to/troubleshoot-server-hosts.md): symptoms, causes and fixes.
- [Run an incident from first report to all-clear](../how-to/run-an-incident-from-first-report-to-all-clear.md): the
  order from the first report to the all-clear and the notes, linking each step's page.
- [Write a post-incident review](../how-to/write-a-post-incident-review.md): the template, and where to keep it
  after the incident folder is deleted.
- [Free disk space on a host](../how-to/free-disk-space-on-a-host.md): when a disk fills.
- [Recover a host after a reboot or power cut](../how-to/recover-a-host-after-a-reboot.md): bring the services back.
- [Find containers a host runs outside its stacks](../how-to/find-containers-a-host-runs-outside-its-stacks.md):
  compare NORNIR_DOCKER_HOST_STACKS with what Docker runs, find each owner, stop what nobody needs.
- [Migrate from the old Docker layout](../how-to/migrate-from-the-old-docker-layout.md): only for a host that
  predates `stack.ps1`.
- [Recover the whole site after losing several hosts](../how-to/recover-the-whole-site.md): the order to bring
  everything back.
- [A service account is locked or expired](../how-to/recover-a-locked-or-expired-service-account.md): find the cause,
  unlock in the right order, bring the pools back.
- [Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md): from a user's
  error to the server log line.
- [Save every host's logs before a restart, for an incident](../how-to/save-every-hosts-logs-before-a-restart-for-an-incident.md):
  container state, console and kernel logs, IIS and event-log copies in one folder, then a stripped copy to share.
- [Tell a slow OData query from a slow script](../how-to/tell-a-slow-odata-query-from-a-slow-script.md): curl timings,
  counting a script's requests, `$select`, `$filter`, `$expand` and paging, and what Query Store shows.
- [Read the gRPC annotation service's log for one user report](../how-to/read-the-grpc-annotation-services-log-for-one-user-report.md):
  match a VikingAU or gRPC client failure to its status line; refused edit, rejected token or server fault.
- [Read the IIS W3C log for one OData or Export request](../how-to/read-the-iis-w3c-log-for-one-odata-or-export-request.md):
  find one request by UTC time and path, read status.substatus, win32 status and time-taken.
- [Correlate one slow export across Export, OData and the database by time](../how-to/correlate-one-slow-export-across-export-odata-and-the-database.md):
  the Export line's window, the OData calls inside it, retries, request size, and Query Store for the same minutes.
- [What each server log records, and what it never records](../explanation/what-each-server-log-records-and-what-it-never-records.md):
  per-request lines, time zone, retention and blind spots of every server log in one table.
- [Capacity of the services](../reference/capacity-of-the-services.md): GPU memory per model, database growth, log
  growth.
- [Size a new compute host](../how-to/size-a-new-compute-host.md): GPU, memory and disk for models, Nornir and
  training together.
- [Check and compact the WSL virtual disk](../how-to/check-and-compact-the-wsl-virtual-disk.md): when the drive under
  WSL or Docker Desktop fills; compaction needs a window.
- [Recover the dev box after a Docker Desktop or WSL restart](../how-to/recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md):
  what comes back by itself, what doesn't, and the order to check.
- [Free disk space on the dev box](../how-to/free-disk-space-on-the-dev-box.md): Docker
  Desktop images and build cache, and why pruning doesn't shrink the disk.
- [Keep a Windows dev box's C: drive from filling](../how-to/keep-a-windows-dev-boxs-c-drive-from-filling.md): what
  grows on C:, read-only checks, and what each cleanup costs.
- [Update Docker Desktop on the dev box safely](../how-to/update-docker-desktop-on-the-dev-box-safely.md):
  what stops, the window, and the checks afterwards.
- [Operate the dev box's gRPC annotation services for RC1 and RC2](../how-to/operate-the-dev-boxs-grpc-annotation-services.md):
  check, restart and redeploy the containers VikingAU uses.
- [Point VikingAU at a dev box gRPC annotation service safely](../how-to/point-vikingau-at-a-dev-box-grpc-annotation-service.md):
  a local VikingXML with the endpoint swapped, read-only first; the database owner approves writes.
- [Register or replace the gRPC annotation introspection client](../how-to/register-or-replace-the-grpc-annotation-introspection-client.md):
  check the pair without printing it, copy it from Identity, replace it.
- [Set up a gRPC annotation service for a new or WCF-only volume](../how-to/set-up-a-grpc-annotation-service-for-a-new-volume.md):
  env file, port, Identity pair, VikingXML copy, `-WhatIf` first.
- [Add, change or remove a name on the dev box's reverse proxy safely](../how-to/add-change-or-remove-a-name-on-the-dev-boxs-reverse-proxy.md):
  `stream.conf` edits, `nginx -t`, roll back.
- [How the dev box's gRPC annotation projects differ from the web host's stack](../explanation/how-the-dev-boxs-grpc-annotation-projects-differ-from-the-web-hosts-stack.md):
  ports, images, env files, who uses each.
- [What pruning removes from the dev box's image store](../explanation/what-pruning-removes-from-the-dev-boxs-image-store.md):
  why "No such image" ends a rollback.
- [Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md):
  restart count, exit code, out-of-memory, the log before each restart; read-only.
- [Read health-check output and fix an unhealthy container](../how-to/read-health-check-output-and-fix-an-unhealthy-container.md):
  why a container shows (unhealthy), read-only.
- [Memory on the GPU host](../explanation/memory-on-the-gpu-host.md): no container limits, what the kernel kills first,
  training next to serving.
- [Size the dev box's WSL VM memory and swap](../how-to/size-the-dev-boxs-wsl-vm-memory-and-swap.md): read-only checks;
  a change needs a window.
- [Swap and memory headroom on a Linux compute host](../explanation/swap-and-memory-headroom-on-a-linux-compute-host.md):
  what bootstrap sets today, and a proposal.
- [Find and read out-of-memory kills after an incident](../how-to/find-and-read-out-of-memory-kills-after-an-incident.md):
  the kernel log, each container's oom_kill counter and OOMKilled; read them before anything restarts.
- [Find why the GPU reset and a segmentation server lost its CUDA context](../how-to/find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md):
  repeated CUDA context lost, the driver's reset events, sleep, Xid; read-only.
- [Check or change the test SQL Server's memory cap](../how-to/check-or-change-the-test-sql-servers-memory-cap.md):
  confirm the 4 GB cap is applied, recreate to apply it, raise it when tests run short of memory.
- [Clock sync on the hosts and what a skewed clock breaks](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md):
  token lifetimes, certificates, log order; read-only checks.
- [Rotate Docker console logs on the dev box](../how-to/rotate-docker-console-logs-on-the-dev-box.md): which containers
  rotate, the compose change, who makes it.
- [Check, restart and restore the review site](../how-to/check-restart-and-restore-the-review-site.md): restart
  without losing an answer, and restore from the hourly snapshot.
- [Restore the documentation site on a new web host](../how-to/restore-the-documentation-site-on-a-new-web-host.md):
  viking-docs after the proxy, DOCS_SYNC_UID ownership, then point the bare domain at it.
- [Replace a failed compute host](../how-to/replace-a-failed-compute-host.md): restore Run/ and the models from the
  archive, push the certificate, start the stacks and model rows, point the proxy at the new machine, check.
- [Rebuild the web host on new hardware](../how-to/rebuild-the-web-host-on-new-hardware.md): restore Run/, the proxy on
  its landing page, the certificate, the placeholder Identity, then the documentation site; checks.
- [Take over a host from another operator](../how-to/take-over-a-host-from-another-operator.md): read-only audit of
  stacks against the host list, settings and secrets by name, certificates, backups, open ports and logins; what to fix first.
- [Hand a host over to another operator](../how-to/hand-a-host-over-to-another-operator.md): the handover note, moving
  tokens off your accounts, removing your keys and local copies.
- [Recover from a lost or stolen operator machine](../how-to/recover-from-a-lost-or-stolen-operator-machine.md): remove its
  SSH key from every host first, revoke its GitHub sign-ins, rotate what was on it, check the hosts.

