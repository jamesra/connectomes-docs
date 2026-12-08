---
page-kind: landing
---

# Start here: run the servers

Set up, deploy, check, fix and move the hosts and services that publish volumes to Viking.

Building the volumes themselves is on [Start here: build volumes with Nornir](operator-nornir.md).

## Read these first

1. [Architecture](../explanation/architecture/index.md): what runs where.
2. [Host layout](../reference/host-layout.md): the folders on a host.
3. [Set up a new operator machine](../how-to/set-up-a-new-operator-machine.md): the machine you deploy from.
4. [Set up the server hosts](../how-to/set-up-server-hosts.md): bare OS to running stacks.
5. [Deploy and update stacks](../how-to/deploy-and-update-stacks.md): roll out a change; a {term}`stack` is one group of containers started together.

## Then, day to day

1. [Check the services each day](../how-to/check-the-services-each-day.md): the daily health check.
2. [Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md): when a check fails.
3. [Back up the server data](../how-to/back-up-the-server-data.md): what to back up and how.
4. [Update a stack after a floating-tag pull and confirm the container moved](../how-to/update-a-stack-after-a-floating-tag-pull.md): pull, recreate, prove by {term}`digest`.

## Set up hosts

- [Architecture](../explanation/architecture/index.md): what runs where.
- [Host layout](../reference/host-layout.md): the folders on a host.
- [Ports and remote access](../reference/ports-and-remote-access.md): the ports each service uses, and where to ask for the firewall request.
- [Set up accounts and tokens](../how-to/accounts-and-tokens.md): the requests that take time, and the secrets.
- [Set up the server hosts](../how-to/set-up-server-hosts.md): bare OS to running stacks.
- [Set up a new operator machine](../how-to/set-up-a-new-operator-machine.md): the machine you deploy from with `-Target`; checkouts, {term}`targets file`, your own SSH key.
- [Set up the operator machine's targets file](../how-to/set-up-the-operator-machines-targets-file.md): one entry per host, each field read from the host.
- [Rehearse an operator machine's first deploy against one host](../how-to/rehearse-an-operator-machines-first-deploy-against-one-host.md): every read-only check before the first `up`.
- [Add a new host to the deployment](../how-to/add-a-new-host-to-the-deployment.md): layout, {term}`host.env`, secrets, targets entry, certificate push, first stack.
- [Size a new compute host](../how-to/size-a-new-compute-host.md): GPU, memory and disk for models, Nornir and training together.
- [Before creating a Docker network on a shared host](../how-to/before-creating-a-docker-network-on-a-shared-host.md): an explicit private subnet for every new network.
- [Give the proxy and Identity their own address on the public VLAN](../how-to/give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md): the {term}`macvlan` overlays and IT prerequisites.
- [Run the web host's proxy behind a TLS-terminating load balancer](../how-to/run-the-web-hosts-proxy-behind-a-tls-terminating-load-balancer.md): PROXY_HTTP_REDIRECT=off and the balancer's health checks.
- [Run the proxy and segmentation on one host over the backend network](../how-to/run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md): `VIKING_BACKEND_NETWORK` and `compose.backend.yaml`.
- [Build or rebuild the IIS host](../how-to/build-or-rebuild-the-iis-host.md): the order to bring up a new {term}`IIS host`.
- [Back up the server data](../how-to/back-up-the-server-data.md): what to back up and how.
- [Back up the annotation transaction log and set a schedule](../how-to/back-up-the-annotation-transaction-log.md): full and log backups, restore to a point in time.

## Deploy and update

### Stacks

- [Deploy and update stacks](../how-to/deploy-and-update-stacks.md): roll out a change.
- [Rehearse a stack change on a scratch layout](../how-to/rehearse-a-stack-change-on-a-scratch-layout.md): `config` and `doctor` with `-Root` on a copy, never with `-Target`.
- [Check what `stack.ps1 <stack> up` would change on a host](../how-to/check-what-stack-ps1-up-would-change-on-a-host.md): code, settings, moved tags and orphans; read-only.
- [Turn a compose profile on or off safely](../how-to/turn-a-compose-profile-on-or-off-safely.md): `STACK_PROFILES`, `-Profile` and `down -Profile`.
- [Recreate one container after its bind-mounted script or setting changed](../how-to/recreate-one-container-after-its-bind-mounted-file-or-setting-changed.md): `restart -Service` with `--no-deps`; check by hash.
- [Find where a stack's setting or secret is set](../how-to/find-where-a-stacks-setting-or-secret-is-set.md): which env file wins, without printing values.
- [Undo a bad run-env or host.env change on one stack](../how-to/undo-a-bad-run-env-or-host-env-change-on-one-stack.md): find the change, rehearse, put it back, `up`, check.
- [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md): record the exact image each host runs.
- [Update a stack after a floating-tag pull and confirm the container moved](../how-to/update-a-stack-after-a-floating-tag-pull.md): pull, recreate, prove by digest.
- [Roll back an image](../how-to/roll-back-an-image.md): when an update goes wrong.
- [Patch the OS, Docker or the NVIDIA driver on a host](../how-to/patch-a-host.md): update the host under the containers.
- [Route a name through the web host's proxy](../how-to/route-a-name-through-the-web-hosts-proxy.md): VIKING_UPSTREAM_* keys, models.d files, checks, reload or restart.
- [Check that the documentation site serves the latest build, and roll it back](../how-to/check-and-roll-back-the-documentation-site.md): a stale or bad build and the sync log.
- [Plan a maintenance window](../how-to/plan-a-maintenance-window.md): what users lose, when, stop and start order.
- [Tell users about a change](../how-to/tell-users-about-a-change.md): the channel and the notice for releases, sign-outs, outages and retired volumes.

### IIS host

- [Deploy the IIS services and roll back](../how-to/deploy-the-iis-services-and-roll-back.md): new {term}`OData`, Export or annotation binaries, and the backup.
- [Add or remove a volume's test (Debug) IIS applications](../how-to/add-or-remove-a-volumes-test-iis-applications.md): run the Debug build against one volume.
- [Deploy and check the Export Portal](../how-to/deploy-and-check-the-export-portal.md): the static /Export page ({term}`Export Portal`) scientists build export URLs on.

### Segmentation, section correction and training

- [Operate the segmentation server](../how-to/operate-the-segmentation-server.md): run the models Viking calls.
- [Route a segmentation model from a compute host to the web host's proxy](../how-to/route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md): the map line, copied and checked.
- [Move a segmentation model between networks without a gap](../how-to/move-a-segmentation-model-between-networks-without-a-gap.md): a second row, swap names, reload, retire the old row.
- [Retire or rename a segmentation model row safely](../how-to/retire-or-rename-a-segmentation-model-row-safely.md): what `model -Remove` leaves behind.
- [Operate the section-correction service](../how-to/operate-the-section-correction-service.md): when each volume's correction maps were built, and rebuild them.
- [Empty the section-correction service's transform cache and force a rebuild](../how-to/empty-the-section-correction-services-transform-cache.md): when the server's `.stos` files were replaced by older ones.
- [Operate the training container and the galleries](../how-to/operate-the-training-container-and-the-galleries.md): start, stop and check the trainer and the galleries.
- [Run training and serving on one GPU safely](../how-to/run-training-and-serving-on-one-gpu.md): pause and resume a run around segmentation and Nornir.
- [Export a training set for segmentation](../how-to/export-a-training-set.md): a {term}`training set` of image crops and masks from traced outlines.
- [Export a training set from another lab's volume](../how-to/export-a-training-set-from-another-labs-volume.md): through its {term}`VikingXML` and OData, without a copy.
- [Mount the NAS in WSL for the training mirror](../how-to/mount-the-nas-in-wsl-for-the-training-mirror.md): the read-only {term}`NAS` share, mounted in {term}`WSL`, that the mirror copies from.
- [Mirror and select a training set on the WSL disk](../how-to/mirror-and-select-a-training-set-on-the-wsl-disk.md): check space, copy a set, move `current`.
- [Train a segmentation model](../how-to/train-a-segmentation-model.md): fine-tune on a training set.
- [Evaluate a model and decide whether to serve it](../how-to/evaluate-a-model-and-decide-whether-to-serve-it.md): which numbers decide, and the hand-off.
- [Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md): check a model's output.
- [Compare two segmentation models on the same cells](../how-to/compare-two-segmentation-models-on-the-same-cells.md): card scores, both proposals, the result store.
- [Run and check the gallery's card scorer](../how-to/run-and-check-the-gallerys-card-scorer.md): `--serve`, its heartbeat, and "no card scorer is running".

### Dev box

- [Operate the dev box's gRPC annotation services for RC1 and RC2](../how-to/operate-the-dev-boxs-grpc-annotation-services.md): check, restart and redeploy the containers {term}`VikingAU` uses over {term}`gRPC`.
- [Point VikingAU at a dev box gRPC annotation service safely](../how-to/point-vikingau-at-a-dev-box-grpc-annotation-service.md): a local VikingXML, read-only first.
- [Add, change or remove a name on the dev box's reverse proxy safely](../how-to/add-change-or-remove-a-name-on-the-dev-boxs-reverse-proxy.md): the {term}`reverse proxy`'s `stream.conf`, `nginx -t`, roll back.
- [Update Docker Desktop on the dev box safely](../how-to/update-docker-desktop-on-the-dev-box-safely.md): what stops, the window, the checks.
- [Size the dev box's WSL VM memory and swap (.wslconfig)](../how-to/size-the-dev-boxs-wsl-vm-memory-and-swap.md): read-only checks; a change needs a window.
- [Rotate Docker console logs on the dev box](../how-to/rotate-docker-console-logs-on-the-dev-box.md): which containers rotate, and the compose change.
- [Check or change the test SQL Server's memory cap](../how-to/check-or-change-the-test-sql-servers-memory-cap.md): confirm the cap, recreate to apply it.
- [Check, restart and restore the review site](../how-to/check-restart-and-restore-the-review-site.md): restart without losing an answer; restore from the snapshot.

## Publish and retire volumes

- [Create and register a new volume database](../how-to/create-and-register-a-volume-database.md): the database a volume needs before it is published.
- [Check a volume's annotation schema version before publishing it](../how-to/check-a-volumes-annotation-schema-version-before-publishing-it.md): the read-only {term}`DBVersion step` comparison.
- [Add a volume to the services](../how-to/add-a-volume-to-the-services.md): publish a volume.
- [Serve a volume over HTTPS with the headers Viking and the segmentation server need](../how-to/serve-a-volume-over-https-for-viking-and-the-segmentation-server.md): a static web server Viking and the segmentation server can read.
- [Set up a gRPC annotation service for a new or WCF-only volume](../how-to/set-up-a-grpc-annotation-service-for-a-new-volume.md): env file, port, Identity pair, `-WhatIf` first.
- [Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md): VikingXML, Registration, correction set, positions and export, in order.
- [Remove a correction set no context uses](../how-to/remove-a-correction-set-no-context-uses.md): clean up after a transform switch.
- [Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md): change where a volume's images are served from.
- [Retire a volume](../how-to/retire-a-volume.md): take a volume out of service and archive its database.
- [Retire a volume's IIS applications and pools](../how-to/retire-a-volumes-iis-applications-and-pools.md): remove its applications and the pools only it used.
- [Bring a retired volume back as a read-only public volume](../how-to/bring-a-retired-volume-back-read-only.md): a view-only volume.

## Check daily

- [Check the services each day](../how-to/check-the-services-each-day.md): the daily health check.
- [Read `stack.ps1 doctor` output line by line](../how-to/read-stack-doctor-output-line-by-line.md): every [OK]/[WARN]/[FAIL] line, which warnings are normal, the fix.
- [Read a stack's health line in `stack.ps1` status and up](../how-to/read-a-stacks-health-line-in-stack-ps1-status.md): each health line's cause and fix; `status` exits 0 even on `[FAIL]`.
- [Check the IIS host's health](../how-to/check-the-iis-host.md): pools, 500s, event log and disk.
- [Find which build each service container runs](../how-to/find-which-build-each-service-container-runs.md): running image against tag, registry and pinned release.
- [Find containers a host runs outside its stacks](../how-to/find-containers-a-host-runs-outside-its-stacks.md): compare with NORNIR_DOCKER_HOST_STACKS and find each owner.
- [Check that every operator machine's targets file agrees with the hosts](../how-to/check-that-every-operator-machines-targets-file-agrees-with-the-hosts.md): Os, Root, Stacks and Repos, read-only.
- [Watch the change-data-capture job and transaction log](../how-to/watch-the-change-data-capture-job-and-transaction-log.md): keep the edit history ({term}`change data capture`) from filling the log.
- [Watch a training run's health](../how-to/watch-a-training-runs-health.md): log markers, dashboard and TensorBoard; when to tell the owner.
- [Test a restore](../how-to/test-a-restore.md): prove the backups work.
- [Keep one calendar of every expiring token, licence and certificate](../how-to/keep-one-calendar-of-every-expiring-token-licence-and-certificate.md): every end date and who renews it.

## Fix problems

### Find the cause

- [Troubleshoot the server hosts](../how-to/troubleshoot-server-hosts.md): symptoms, causes and fixes.
- [Run an incident from first report to all-clear](../how-to/run-an-incident-from-first-report-to-all-clear.md): the order of steps and the notes.
- [Save every host's logs before a restart, for an incident](../how-to/save-every-hosts-logs-before-a-restart-for-an-incident.md): one folder, then a stripped copy to share.
- [Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md): from a user's error to the server log line.
- [What each server log records, and what it never records](../explanation/what-each-server-log-records-and-what-it-never-records.md): lines, time zone, retention and blind spots.
- [Write a post-incident review](../how-to/write-a-post-incident-review.md): the template, and where to keep it.
- [Read `stack.ps1` config and up refusals](../how-to/read-stack-ps1-config-and-up-refusals.md): every "not configured" line, stop and warning, with the fix.
- [Read `stack.ps1 -Target` SSH failures](../how-to/read-stack-ps1-target-ssh-failures.md): SSH, the host's pwsh or launcher, or -Sync.
- [Find and read a stack's saved before-action console logs](../how-to/find-and-read-a-stacks-saved-before-action-console-logs.md): when they are saved and what to look for.
- [Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md): restart count, exit code, out-of-memory; read-only.
- [Read health-check output and fix an unhealthy container](../how-to/read-health-check-output-and-fix-an-unhealthy-container.md): why a container shows (unhealthy).
- [What a Docker health check tells you](../explanation/what-a-docker-health-check-tells-you.md): the states, the timers, what each of our checks tests, and how it differs from `stack.ps1`'s health line.
- [Read the proxy's logs for one name](../how-to/read-the-proxys-logs-for-one-name.md): a refused, unresolved or misrouted upstream, or a down service.
- [Read the gRPC annotation service's log for one user report](../how-to/read-the-grpc-annotation-services-log-for-one-user-report.md): refused edit, rejected token or server fault.
- [Find why one Viking save failed on the WCF annotation server](../how-to/find-why-one-viking-save-failed-on-the-wcf-annotation-server.md): the Details text, the IIS line, the event log.
- [Read the IIS W3C log for one OData or Export request](../how-to/read-the-iis-w3c-log-for-one-odata-or-export-request.md): status.substatus, win32 status and time-taken.
- [Read the Export service's log for one failed export](../how-to/read-the-export-services-log-for-one-failed-export.md): each line, OData causes, refused requests.
- [Diagnose and repair a volume's Export application](../how-to/diagnose-and-repair-a-volumes-export-application.md): exports fail or come from the wrong volume.
- [Correlate one slow export across Export, OData and the database by time](../how-to/correlate-one-slow-export-across-export-odata-and-the-database.md): the window, retries and Query Store.
- [Tell a slow OData query from a slow script](../how-to/tell-a-slow-odata-query-from-a-slow-script.md): curl timings, request counts, paging, Query Store.
- [Read the segmentation server's request log for one user report](../how-to/read-the-segmentation-servers-request-log-for-one-user-report.md): a timeout, an empty result or a fault.
- [Check which model answered an outline](../how-to/check-which-model-answered-an-outline.md): GetServerStatus, Viking's log and the result store.
- [Read the gallery-router's and the galleries' logs](../how-to/read-the-gallery-routers-and-the-galleries-logs.md): a reviewer's sign-in through router, gallery and Identity.
- [Find why the GPU reset and a segmentation server lost its CUDA context](../how-to/find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md): driver resets, sleep, Xid.
- [Fix a broken /storage4 mount in the training container](../how-to/fix-a-broken-storage4-mount-in-the-training-container.md): before a run's save fails.

### Disk, memory and restarts

- [Free disk space on a host](../how-to/free-disk-space-on-a-host.md): when a disk fills.
- [Free disk space on the dev box](../how-to/free-disk-space-on-the-dev-box.md): Docker Desktop images and build cache.
- [Keep a Windows dev box's C: drive from filling](../how-to/keep-a-windows-dev-boxs-c-drive-from-filling.md): what grows on C: and what each cleanup costs.
- [Check and compact the WSL virtual disk when the drive under it fills](../how-to/check-and-compact-the-wsl-virtual-disk.md): compaction needs a window.
- [What pruning removes from the dev box's image store, and what "No such image" means for rollback](../explanation/what-pruning-removes-from-the-dev-boxs-image-store.md): before you prune.
- [Find and read out-of-memory kills after an incident](../how-to/find-and-read-out-of-memory-kills-after-an-incident.md): read them before anything restarts.
- [Memory on the GPU host: no container limits, what the kernel kills first, training next to serving](../explanation/memory-on-the-gpu-host.md): why a container was killed.
- [Swap and memory on a Linux compute host](../explanation/swap-and-memory-headroom-on-a-linux-compute-host.md): what bootstrap sets today.
- [Recover a host after a reboot or power cut](../how-to/recover-a-host-after-a-reboot.md): bring the services back.
- [Recover the dev box after a Docker Desktop or WSL restart](../how-to/recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md): what comes back by itself and what doesn't.
- [A service account is locked or expired](../how-to/recover-a-locked-or-expired-service-account.md): unlock in the right order, bring the pools back.
- [Clock sync on the hosts and what a skewed clock breaks](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md): tokens, certificates, log order.

### Restore data

- [Restore one volume's annotation database after a bad edit](../how-to/restore-a-volume-annotation-database.md): put one volume back.
- [Recover annotation history from change data capture](../how-to/recover-annotation-history-from-change-data-capture.md): read an edit's history; the database owner runs it.
- [Back up and restore the IIS host's per-volume configuration](../how-to/back-up-and-restore-the-iis-volume-configuration.md): pools, applications, connection strings and scales.
- [Restore the gallery review lists from a backup](../how-to/restore-the-gallery-review-lists-from-a-backup.md): a volume's approve and reject lists.

## Move or replace hosts

- [Move a dev box service from its legacy deploy to its stack](../how-to/move-a-dev-box-service-to-its-stack.md): replace a hand-kept deploy with its `stack.ps1` stack.
- [Move a dev box service from its own certificate renewer to viking-certs](../how-to/move-a-dev-box-service-to-viking-certs.md): one service at a time, without an HTTPS gap.
- [Move a gRPC service stack to another host](../how-to/move-a-grpc-service-stack-to-another-host.md): keep the public name; settings, secrets, certificate, proxy switch.
- [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md): what the move does to the {term}`key ring` (under review).
- [Plan a window for recreating the dev box's Identity](../how-to/plan-a-window-for-recreating-the-dev-boxs-identity.md): who loses what, and the order to check.
- [Move Identity to another host](../how-to/move-identity-to-another-host.md): same certificate, key ring, databases and client secrets; roll back.
- [Retire a stack from a host](../how-to/retire-a-stack-from-a-host.md): down, host lists, proxy and certificate names, then images and Data/.
- [Migrate from the old Docker layout](../how-to/migrate-from-the-old-docker-layout.md): only for a host that predates `stack.ps1`.
- [Replace a failed compute host](../how-to/replace-a-failed-compute-host.md): restore Run/ and the models, push the certificate, point the proxy.
- [Rebuild the web host on new hardware](../how-to/rebuild-the-web-host-on-new-hardware.md): Run/, the proxy, the certificate, Identity, the documentation site.
- [Restore the documentation site on a new web host](../how-to/restore-the-documentation-site-on-a-new-web-host.md): viking-docs after the proxy, DOCS_SYNC_UID ownership.
- [Recover the whole site after losing several hosts](../how-to/recover-the-whole-site.md): the order to bring everything back.
- [Take over a host from another operator](../how-to/take-over-a-host-from-another-operator.md): a read-only audit, and what to fix first.
- [Hand a host over to another operator](../how-to/hand-a-host-over-to-another-operator.md): the handover note, tokens, your keys and local copies.

## Security and accounts

### Users and Identity

- [Manage users and permissions](../how-to/manage-users-and-permissions.md): who may open and edit each volume.
- [Update the Identity server safely](../how-to/update-the-identity-server-safely.md): deploy a new Identity build.
- [Set up and check the Duende licence key](../how-to/set-up-and-check-the-duende-licence-key.md): license sign-in and confirm it loaded.
- [Add or change a web application's redirect URIs in Identity](../how-to/add-or-change-a-web-applications-redirect-uris-in-identity.md): a gallery, the review site or SBFSEM-tools at a new address.
- [Register or replace the gRPC annotation service's introspection client in Identity](../how-to/register-or-replace-the-grpc-annotation-introspection-client.md): check the pair without printing it.
- [How Viking's sign-in tokens are checked](../explanation/how-viking-sign-in-tokens-are-checked.md): JWTs and reference tokens, introspection, and which services ask Identity.
- [Rotate Identity's data-protection keys](../how-to/rotate-identitys-data-protection-keys.md): what rotates by itself, and replacing it after a leak.
- [Check Identity's token-signing keys and what IDX10503 means](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md): a service that refuses tokens.
- [Troubleshoot Identity sign-in failures by log line](../how-to/troubleshoot-identity-sign-in-failures-by-log-line.md): from a login message to the log line and the fix.
- [Find and read Identity's log files](../how-to/find-and-read-identitys-log-files.md): issuer, WebApi and management site logs, read-only.

### Certificates

- [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md): viking-certs, names.d, certs push, and each reload.
- [Check and push the shared certificate after each renewal](../how-to/check-and-push-the-shared-certificate-after-each-renewal.md): the fingerprint each host sends, then certs push.
- [Read viking-certs' renew log](../how-to/read-viking-certs-renew-log.md): renewed, nothing due or failed, and the cause.
- [Add a name to the shared certificate](../how-to/add-a-name-to-the-shared-certificate.md): names.d, wildcard limits, the sign-out restart.
- [Renew the Identity certificate, and fix a failed renewal](../how-to/renew-the-identity-certificate.md): keep sign-in working.
- [Tell users before an Identity certificate renewal](../how-to/tell-users-before-an-identity-certificate-renewal.md): the renewal date and hour, and the notice.
- [Recover from an expired certificate on one host](../how-to/recover-from-an-expired-certificate-on-one-host.md): what users see and the order.
- [Practise recovering from an expired certificate in throwaway containers](../how-to/practise-recovering-from-an-expired-certificate.md): Pebble and two nginx stand-ins.
- [Install the shared certificate by hand when renewal fails](../how-to/install-the-shared-certificate-by-hand-when-renewal-fails.md): certs manual, push, back to automatic.
- [Switch the web host between Let's Encrypt and ACME-EAB without a sign-out gap](../how-to/switch-the-web-host-between-lets-encrypt-and-acme-eab.md): rehearse with Pebble (a test certificate authority) first.
- [Reissue the shared certificate after a key leak](../how-to/reissue-the-shared-certificate-after-a-key-leak.md): `stack.ps1 certs reissue`; signs everyone out.
- [Rotate the Cloudflare token and the Let's Encrypt account](../how-to/rotate-the-cloudflare-token-and-lets-encrypt-account.md): the credentials renewal uses.
- [Get and renew a certificate for an nginx volume server](../how-to/get-and-renew-a-certificate-for-an-nginx-volume-server.md): viking-certs on a proxy host or on its own.
- [Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md): put each renewed certificate on the IIS host.

### Secrets, tokens and keys

- [Rotate a secret or client secret](../how-to/rotate-a-secret.md): replace any other secret or token.
- [Check and renew the hosts' registry tokens](../how-to/check-and-renew-the-hosts-registry-tokens.md): name and expiry only; renew without downtime.
- [Add or remove an operator's SSH key on every host](../how-to/add-or-remove-an-operators-ssh-key-on-every-host.md): list, add or remove one key, check.
- [Recover from a lost or stolen operator machine](../how-to/recover-from-a-lost-or-stolen-operator-machine.md): remove its key first, revoke, rotate, check.
- [Change an IIS pool account's password](../how-to/change-an-iis-pool-accounts-password.md): every pool, folder, service and task in one window.
- [Apply a security fix to a container image](../how-to/apply-a-security-fix-to-a-container-image.md): when an advisory names software in a container.

## Reference and background

- [stack.ps1 commands](../reference/stack-commands.md): every `stack.ps1` option.
- [How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md): env file order, overlays, profiles.
- [How models.json becomes compose.generated.yaml and the segmentation servers](../explanation/how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md): what one row becomes.
- [How the segmentation model containers share one image tag but run different builds](../explanation/how-the-segmentation-model-containers-share-one-image-tag-but-run-different-builds.md): when that matters.
- [Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md): each hop, and what fails there.
- [Segmentation server error messages](../reference/segmentation-server-error-messages.md): what Viking shows when a request fails, and the fix.
- [Section-correction service messages](../reference/section-correction-service-messages.md): every log line and error, and the fix.
- [How a volume's UserSettings.xml is served and updated](../explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md): where hotkeys come from and when clients refresh.
- [How one schema step travels from a commit to each volume](../explanation/how-one-schema-step-travels-from-a-commit-to-each-volume.md): who applies it and the rebuild order.
- [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md): the scripts and services behind OData load or 500s.
- [What the services see as the client address](../explanation/what-the-services-see-as-the-client-address.md): behind the balancer and proxy.
- [Which public names the dev box serves, and through which deploy](../explanation/which-public-names-the-dev-box-serves.md): each name's container and certificate.
- [How the dev box's gRPC annotation projects differ from the web host's `viking-annotation` stack](../explanation/how-the-dev-boxs-grpc-annotation-projects-differ-from-the-web-hosts-stack.md): ports, images, env files.
- [Capacity of the services](../reference/capacity-of-the-services.md): GPU memory per model, database and log growth.
