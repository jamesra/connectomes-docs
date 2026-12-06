---
page-kind: landing
---

# Start here: operator

For people who build volumes with Nornir and run the servers.

1. [Nornir](../explanation/nornir.md) and [how Nornir builds a volume](../explanation/nornir-tem-pipeline.md): what
   it is, and the pipeline from tiles to volume.
2. [How a volume folder is organised](../explanation/nornir-volume-structure.md): where each build output lands.
3. [Architecture: context and containers](../explanation/architecture/index.md): what runs where.
4. [Get started with Nornir](../how-to/get-started-with-nornir.md) and [build a volume](../how-to/build-a-volume.md):
   install Nornir and run a build. Plan with [disk space and run time for a
   volume](../reference/volume-disk-space-and-run-time.md).
5. [Run the TEM scripts](../how-to/run-the-tem-scripts.md): `TEMImport`, `TEMBuild` and `TEMAlign`, and what to do
   when one stops.
6. [Alignment theory](../explanation/alignment-theory.md) and
   [correct a registration in Pyre](../how-to/correct-a-registration-in-pyre.md): why the order matters, and how to fix
   a pair of sections that registered wrongly.
   [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md) and
   [replace a section's mosaic](../how-to/replace-a-section-mosaic.md): keep bad sections out of the chain, and move
   annotations with a new mosaic. Before rebuilding an annotated volume, read
   [keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md);
   [re-run a build after a change](../how-to/re-run-a-build-after-a-change.md) and
   [lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md). Log messages: [Nornir build messages](../reference/nornir-build-messages.md).
   [Change the contrast or prune cutoff](../how-to/change-contrast-or-prune-cutoff.md) of a few sections;
   [back up and restore one section](../how-to/back-up-and-restore-a-section.md) before a risky change, or
   [back up and roll back a whole volume](../how-to/back-up-and-roll-back-a-volume.md) before a big rebuild.
   [Read the mosaic report](../how-to/read-the-mosaic-report.md) to decide what to fix;
   [compute code histograms for older crushed volumes](../how-to/compute-code-histograms-for-older-crushed-volumes.md). After
   registration work, [update volume positions](../how-to/update-volume-positions.md).
7. [Run the build appliance](../how-to/run-the-build-appliance.md) and
   [watch builds on the dashboard](../how-to/watch-builds-on-the-dashboard.md): build in the container and follow
   progress.
8. [Set up the server hosts](../how-to/set-up-server-hosts.md) and
   [deploy and update stacks](../how-to/deploy-and-update-stacks.md): run the servers.
   [Check the services each day](../how-to/check-the-services-each-day.md) and
   [operate the segmentation server](../how-to/operate-the-segmentation-server.md).
   [Roll back an image](../how-to/roll-back-an-image.md) when an update goes wrong;
   [operate the section-correction service](../how-to/operate-the-section-correction-service.md).
   [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md) and
   [update the Identity server safely](../how-to/update-the-identity-server-safely.md) and
   [renew its certificate](../how-to/renew-the-identity-certificate.md);
   [patch the OS, Docker or NVIDIA driver](../how-to/patch-a-host.md);
   [apply a security fix to a container image](../how-to/apply-a-security-fix-to-a-container-image.md);
   [change a NAS address or SMB encryption](../how-to/change-a-nas-address-or-smb-encryption.md) on a build host.
9. [Add a volume to the services](../how-to/add-a-volume-to-the-services.md),
   [manage users and permissions](../how-to/manage-users-and-permissions.md) and
   [back up the server data](../how-to/back-up-the-server-data.md), then [test a restore](../how-to/test-a-restore.md).
   After a bad edit, [restore one volume's annotation database](../how-to/restore-a-volume-annotation-database.md).
10. [Export a training set](../how-to/export-a-training-set.md),
    [train a segmentation model](../how-to/train-a-segmentation-model.md) and
    [review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md).
11. [Host layout](../reference/host-layout.md) and [stack commands](../reference/stack-commands.md): the folders on a
    host and every `stack.ps1` option.
12. [Ports and remote access](../reference/ports-and-remote-access.md): open the right ports.
13. [Accounts and tokens](../how-to/accounts-and-tokens.md): set up the service accounts, secrets and tokens;
    [rotate a secret](../how-to/rotate-a-secret.md).
14. [Troubleshoot the server hosts](../how-to/troubleshoot-server-hosts.md) and
    [free disk space on a host](../how-to/free-disk-space-on-a-host.md);
    [recover a host after a reboot or power cut](../how-to/recover-a-host-after-a-reboot.md).
15. [Migrate from the old Docker layout](../how-to/migrate-from-the-old-docker-layout.md): only for a host that
    predates `stack.ps1`. [Adopt an old Viking-layout volume](../how-to/adopt-an-old-viking-volume.md): bring a
    volume made before Nornir's VolumeData.xml under Nornir.
16. [What lives where](../reference/what-lives-where.md): find a topic's page.
17. [Glossary](../reference/glossary.md).
18. [Nornir reference](https://nornir.github.io/): pipelines, packages and settings.
