---
page-kind: reference
---

# What lives where

The source of truth for where each documentation topic lives. One row per topic; a topic lives in one place.

Rules (James Anderson, 2026-12-05):

- New pages from any agent go on this site (**umbrella**).
- When a topic moves here, the same change removes it from the old site and leaves a link to the new page.
- Reference pages that document one repo's code (API, settings, CLI options) stay in that repo, next to the code, and
  are updated in the same commit as the code.
- Decision records stay in each repo: Viking and Viking-Net4.8 `Documentation/source/decisions/`, Nornir and
  Sam2Trainer `docs/decisions/`. Component-level architecture pages stay in each repo; context and container pages
  are on this site.

Sites: **umbrella** = this site; **Nornir** = [the Nornir site](https://nornir.github.io/) (source `nornir/docs`, branch `dev`);
**Viking** = `Viking/Documentation/source` on branch `dev` (its published copy, the `gh-pages` branch, dates from 2016).
**umbrella (pulled from ...)** = written in the Viking repo on that branch, next to the code, and copied into
[Viking reference](viking/index.md) when this site is built (`scripts/pull_reference.py`); edit it in the Viking repo.

## Overview and concepts

| Topic | Site | Path |
|---|---|---|
| Viking overview | Viking | `index.rst` (its install section is superseded by [Install Viking](../how-to/install-viking.md)) |
| Viking server architecture | umbrella (pulled from Viking dev) | `Documentation/source/server/architecture.rst`, [Architecture](viking/server/server/architecture.rst) |
| Viking client architecture | umbrella | [Viking: how annotators trace circuits](../explanation/viking.md) (Viking-Net4.8 has no client architecture page) |

## Tutorials and how-to

| Topic | Site | Path |
|---|---|---|
| Viking usage | umbrella (pulled from Viking-Net4.8) | `Documentation/source/Client/useage.rst`, [Usage](viking/client/useage.rst) |
| Viking installation errors | umbrella (pulled from Viking-Net4.8) | `Documentation/source/Client/installationerror.rst`, [Known Installation Issues](viking/client/installationerror.rst) |
| Viking movies | umbrella | Scripted clips on the pages they explain; the overview movie is on the [home page](../index.md) |

## Export

| Topic | Site | Path |
|---|---|---|
| Export through OData | umbrella (pulled from Viking dev) | `Documentation/source/export/odata.rst`, [OData Web Service](viking/server/export/odata.rst) |
| Export files | umbrella (pulled from Viking dev) | `Documentation/source/export/files.rst`, [Network Visualization](viking/server/export/files.rst) |
| VikingView | umbrella (pulled from Viking dev) | `Documentation/source/export/vikingview.rst`, [Viking View](viking/server/export/vikingview.rst) |

## Deployment and operations

| Topic | Site | Path |
|---|---|---|
| Nornir host requirements | Nornir | `host_requirements.rst` |
| Nornir deployment settings and debugging | Nornir | `deployment/configuration_reference.rst`, `deployment/debugging.rst` |
| Nornir performance | Nornir | `performance/` |
| Viking server deployment (proxy, TLS, Identity, SQL, segmentation, IIS) | umbrella (pulled from Viking dev) | `Documentation/source/deployment/`, [Deployment Documentation](viking/server/deployment/toctree.rst) |
| Viking server operation | umbrella (pulled from Viking dev) | `Documentation/source/server/`, [Developer Documentation](viking/server/server/toctree.rst) |
| connectomes-deploy guides (proxy on the public VLAN, segmentation host) | connectomes-deploy | `docs/` |

## Reference (stays in the repo with the code)

| Topic | Site | Path |
|---|---|---|
| Nornir packages and API | Nornir | `packages/`, `api/` |
| Nornir pipelines | Nornir | `pipelines.rst` |
| TEM script stages and flags, import crush format | Nornir | `guides/tem_scripts.rst` |
| Pyre in-app controls help | Nornir | `nornir-pyre/pyre/README.txt` (Help → Mouse and Keyboard Controls) |
| Nornir Docker images | Nornir | `docker/` |
| Nornir development and release reference (Pyre development, release checklist, publishing) | Nornir | `development/`; the step-by-step how-tos (ship a change, bump a version, release images) are on this site |
| Nornir package dependencies (component architecture) | Nornir | `architecture.rst` |
| Nornir agents, contributors and checkout layout | Nornir | `agents.rst` |
| Nornir developer notes | Nornir | `developer_notes.rst` |
| Nornir publication notes (citations, formulas, method decisions) | Nornir | `publication_notes.md` |
| Viking credits (programmers and contributors) | Viking | `about.rst` (dev and Net4.8) |
| Viking methods (paper drafts, factsheets) | Viking | `methods/` (dev only) |
| Viking developer docs (gRPC, mesh) | umbrella (pulled from Viking dev) | `Documentation/source/developerdocs/`, [Developer Documentation](viking/server/developerdocs/toctree.rst) |
| Viking client version history (1.1.x) | umbrella (pulled from Viking-Net4.8) | `Documentation/source/Client/versionhistory.rst`, [Version Information](viking/client/versionhistory.rst) |
| Viking client change log | umbrella (pulled from Viking-Net4.8) | `VikingChangelog.md`, [Viking changelog](viking/client/changelog.md) |
| Viking keyboard shortcuts | umbrella (generated from Viking-Net4.8 code) | `Clients/**` `KeyBinding` tables and `Clients/Viking/WebAnnotation/UserSettings.xml`, [Keyboard shortcuts](viking/client/shortcuts.md) |
| VikingVolume XML | umbrella (pulled from Viking dev) | `Documentation/source/server/viking_volume_xml.rst`, [The VikingXML format](viking/server/server/viking_volume_xml.rst) |
| Viking decision records (dev) | umbrella (pulled from Viking dev) | `Documentation/source/decisions/`, [Decision records](viking/server/decisions/index.md) |
| Decision records | each repo | `decisions/` (see rules above) |

## Moved to this site

| Topic | Page | Moved from |
|---|---|---|
| Volumes allowed in examples | [Example volumes](example-volumes.md) | new |
| From tissue to circuit (end-to-end overview) | [From tissue to circuit](../explanation/tissue-to-circuit.md) | new |
| Accounts and tokens | [Accounts and tokens](../how-to/accounts-and-tokens.md) | Nornir and Viking `deployment/accounts_and_tokens.rst` |
| Ports and remote access | [Ports and remote access](ports-and-remote-access.md) | Nornir and Viking `deployment/ports_and_remote_access.rst` |
| Glossary | [Glossary](glossary.md) | new |
| What the Nornir TEM pipeline does to the images | [Nornir TEM pipeline](../explanation/nornir-tem-pipeline.md) | new |
| C4 context and containers | [Architecture](../explanation/architecture/index.md) | new |
| C4 system context (who and what the system talks to) | [System context](../explanation/architecture/context.md) | new |
| C4 containers (the stacks and the services in them) | [Containers](../explanation/architecture/containers.md) | new |
| Connect to a volume | [Connect to a volume](../how-to/connect-to-a-volume.md) | new |
| Find a cell by its number | [Find a cell](../how-to/find-a-cell.md) | new |
| First Viking session (tutorial: RC1, cell 180) | [First Viking session](../tutorials/first-viking-session.md) | new |
| Install Viking | [Install Viking](../how-to/install-viking.md) | Viking `index.rst` ("Viking Client Installation") |
| Share a location (positions, location numbers, bookmarks, `viking://` links) | [Share a location](../how-to/share-a-location.md) | new |
| Annotation data model (structures, locations, links) | [Annotation data model](../explanation/annotation-data-model.md) | new |
| Annotation record fields (structures, locations, links, types, sizes) | [Annotation records](annotation-records.md) | new (split from the annotation data model) |
| View the CMP molecular channels | [View molecular channels](../how-to/view-molecular-channels.md) | new |
| Build light-microscopy (CMP) channels and register them into a TEM volume | [Build light-microscopy (CMP) channels and register them into a TEM volume](../how-to/build-cmp-channels-and-register-them-into-a-tem-volume.md) | new |
| Re-register a CMP section after a TEM re-registration | [Re-register a CMP section after a TEM re-registration](../how-to/re-register-a-cmp-section-after-a-tem-re-registration.md) | new |
| Make figures from a volume (Capture Screen, Export Frames, Export Tiles, scale, citing) | [Make figures from a volume](../how-to/capture-images-and-frames.md) | new |
| Analyse a cell's network (tutorial) | [Analyse a cell's network](../tutorials/analyze-a-cell-network.md) | new |
| Draw and correct outlines with Pen Mode | [Draw and correct cell outlines with Pen Mode](../how-to/draw-outlines-pen-and-segmentation.md) | new |
| Segmentation proposals in Viking (AutoPoly, paintbrush, Resegment) | [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md) | new (split from Draw outlines) |
| Redraw a circle-traced cell with outlines | [Redraw a circle-traced cell with outlines: cell 173511 in RC1](../tutorials/redraw-a-circle-traced-cell-with-outlines.md) | new |
| Edit an outline's points, holes and position with the mouse | [Reshape an outline with the mouse](../how-to/reshape-an-outline-with-the-mouse-points-holes-and-moving-it.md) | new |
| Convert a location's shape (circle, outline, line) | [Convert a location's shape](../how-to/convert-a-locations-shape-circle-outline-line-and-what-it-keeps.md) | new |
| Edit a line's points, width and position (synapse halves, gap junctions) | [Reshape a synapse line](../how-to/reshape-a-synapse-line-points-and-width.md) | new |
| Links to a location far away (long-distance mislinks) | [Find and fix a link to a location far away](../how-to/find-and-fix-a-link-to-a-location-far-away.md) | new |
| Unlinked synapse and gap junction halves of your cells | [Find your cells' unlinked synapse halves across the volume](../how-to/find-your-cells-unlinked-synapse-halves-across-the-volume.md) | new |
| Trace a cell, link synapses and gap junctions, fix mistakes | [Trace a cell and its connections](../how-to/trace-a-cell-and-its-connections.md) | new |
| Build and test from source | [Build and test the tools from source](../how-to/build-and-test-from-source.md) | new |
| Cross-repository changes | [Make a change that spans repositories](../how-to/make-a-cross-repo-change.md) | new |
| Contributing to this site | [Add or change a page on this site](../how-to/contribute-to-this-site.md) | new (connectomes-docs README keeps the build summary) |
| Mark the ends of a cell (Terminal, Off Edge, Untraceable) | [Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md) | new |
| Settle one cell's unmarked ends | [Settle one cell's unmarked ends: cell 260 in RC1](../tutorials/settle-one-cells-unmarked-ends.md) | new |
| Labels, tags and notes on structures | [Label, tag and add notes](../how-to/label-tag-and-note-a-structure.md) | new |
| List structures by type (Structure Types panel) | [List the structures of a type](../how-to/list-structures-by-type.md) | new |
| How automatic segmentation works | [How automatic segmentation works](../explanation/automatic-segmentation.md) | new |
| Segmentation gallery review | [Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md) | new |
| Train a segmentation model | [Train a segmentation model](../how-to/train-a-segmentation-model.md) | new |
| Add a volume to the services | [Add a volume to the services](../how-to/add-a-volume-to-the-services.md) | new |
| Identity users and permissions | [Manage users and permissions](../how-to/manage-users-and-permissions.md) | new |
| Backups and restore | [Back up the server data](../how-to/back-up-the-server-data.md) | new |
| Query annotations with OData (cookbook, Python/R/MATLAB) | [Query annotations with OData](../how-to/query-annotations-with-odata.md) | new |
| Cite the data and tools | [Cite the data and tools](../reference/cite-the-data-and-tools.md) | new |
| Damaged and missing sections | [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md) | new |
| Replace a section's mosaic and move its annotations | [Replace a section's mosaic](../how-to/replace-a-section-mosaic.md) | new |
| Check a cell's links after its section's mosaic was replaced | [Check a cell's links after its section's mosaic was replaced](../how-to/check-a-cells-links-after-its-sections-mosaic-was-replaced.md) | new |
| Check your cells after a section was rebuilt or remapped | [Check your cells after a section was rebuilt or remapped](../how-to/check-your-cells-after-a-section-was-rebuilt-or-remapped.md) | new |
| Recover edits made while a section's mosaic was being replaced | [Recover edits made while a section's mosaic was being replaced](../how-to/recover-edits-made-while-a-sections-mosaic-was-being-replaced.md) | new |
| Nornir build log messages | [Nornir build messages](../reference/nornir-build-messages.md) | new |
| Daily service checks, log locations | [Check the services each day](../how-to/check-the-services-each-day.md) | new |
| Segmentation models: add, swap, caches, GPU | [Operate the segmentation server](../how-to/operate-the-segmentation-server.md) | new; reference stays in the Viking deployment pages |
| Working alongside other annotators: status tags, Last Editor, Review-only actions | [Work alongside other annotators](../how-to/work-alongside-other-annotators.md) | new |
| Choosing a segmentation service and model | [Choose a segmentation service](../how-to/choose-a-segmentation-service.md) | new |
| How models.json becomes compose.generated.yaml and the segmentation servers | [How models.json becomes compose.generated.yaml and the segmentation servers](../explanation/how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md) | new |
| Where a segmentation request goes | [Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md) | new |
| Check which model answered an outline | [Check which model answered an outline](../how-to/check-which-model-answered-an-outline.md) | new |
| Compare two segmentation models on the same cells | [Compare two segmentation models on the same cells](../how-to/compare-two-segmentation-models-on-the-same-cells.md) | new |
| Retire or rename a segmentation model row safely | [Retire or rename a segmentation model row safely](../how-to/retire-or-rename-a-segmentation-model-row-safely.md) | new |
| Run and check the gallery's card scorer | [Run and check the gallery's card scorer](../how-to/run-and-check-the-gallerys-card-scorer.md) | new |
| Annotation conventions (placement, linking) | [Annotation conventions](../explanation/annotation-conventions.md) | new; general concepts, with a 2014 Viking usage guide and RC1 as examples, plus code defaults |
| Writing a Nornir pipeline stage | [Write a Nornir pipeline stage](../how-to/write-a-nornir-pipeline-stage.md) | new; the nornir skill `nornir-pipelines-xml` stays for agents |
| Adding a structure type or annotation field | [Add a structure type or an annotation field](../how-to/add-a-structure-type-or-annotation-field.md) | new |
| Running the servers locally for development | [Run the servers locally](../how-to/run-the-servers-locally.md) | new; detail stays in Viking `deployment/annotation_grpc.rst` |
| Disk space and run time for a volume | [Disk space and run time](volume-disk-space-and-run-time.md) | new |
| Keeping annotations safe while rebuilding (locks, no-delete) | [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) | new |
| Exporting a segmentation training set | [Export a training set](../how-to/export-a-training-set.md) | moved here; the nornir skill `segmentation-training-export` stays for agents |
| Image rollback | [Roll back an image](../how-to/roll-back-an-image.md) | new |
| Section-correction service operation | [Operate the section-correction service](../how-to/operate-the-section-correction-service.md) | new |
| Restore test | [Test a restore](../how-to/test-a-restore.md) | new; steps not yet run end to end |
| Cell skeleton (SWC) export | [Get a cell's skeleton](../how-to/get-a-cell-skeleton.md) | new; replaces py-connectome-analysis `CreateSWC.py` |
| Comparing the cells of one class | [Compare cells of one class](../tutorials/compare-cells-of-one-class.md) | new |
| Release image pins | [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md) | new |
| Identity updates and migrations | [Update the Identity server safely](../how-to/update-the-identity-server-safely.md) | new |
| How sign-in tokens are checked (JWT, reference tokens, introspection) | [How Viking's sign-in tokens are checked](../explanation/how-viking-sign-in-tokens-are-checked.md) | new |
| Add or change a web application's redirect URIs in Identity | [Add or change a web application's redirect URIs in Identity](../how-to/add-or-change-a-web-applications-redirect-uris-in-identity.md) | new |
| Check Identity's token-signing keys and what IDX10503 means | [Check Identity's token-signing keys and what IDX10503 means](../how-to/check-identitys-token-signing-keys-and-what-idx10503-means.md) | new |
| Find and read Identity's log files | [Find and read Identity's log files](../how-to/find-and-read-identitys-log-files.md) | new |
| Move Identity to another host | [Move Identity to another host](../how-to/move-identity-to-another-host.md) | new |
| Plan a window for recreating the dev box's Identity | [Plan a window for recreating the dev box's Identity](../how-to/plan-a-window-for-recreating-the-dev-boxs-identity.md) | new |
| Rotate Identity's data-protection keys | [Rotate Identity's data-protection keys](../how-to/rotate-identitys-data-protection-keys.md) | new |
| Troubleshoot Identity sign-in failures by log line | [Troubleshoot Identity sign-in failures by log line](../how-to/troubleshoot-identity-sign-in-failures-by-log-line.md) | new |
| Disk space on a host | [Free disk space on a host](../how-to/free-disk-space-on-a-host.md) | new |
| Re-running a build after a change | [Re-run a build after a change](../how-to/re-run-a-build-after-a-change.md) | new |
| Re-run one stage for one section | [Re-run one stage for one section](../how-to/re-run-one-stage-for-one-section.md) | new |
| Read the errors file | [Read the errors file: which ERROR lines are expected](../how-to/read-the-errors-file-which-error-lines-are-expected.md) | new |
| Resume a build that was killed | [Resume a build that was killed](../how-to/resume-a-build-that-was-killed.md) | new |
| Nornir locks and `-no-delete` | [Locks and no-delete](nornir-locks-and-no-delete.md) | new |
| Training set from another lab's volume (remote VikingXML) | [Export from another lab's volume](../how-to/export-a-training-set-from-another-labs-volume.md) | new |
| Client code against the local test stack | [Run client code against the local test stack](../how-to/run-client-code-against-the-local-test-stack.md) | new |
| Adding a gRPC call end to end | [Add a gRPC call](../how-to/add-a-grpc-call.md) | new; Viking `developerdocs/grpc` stays the reference |
| Debugging the IIS services (OData, Export, WCF) | [Debug the IIS services](../how-to/debug-the-iis-services.md) | new |
| Cell depth in the retina (IPL stratification) | [Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md) | new |
| Partner classes of a cell class | [Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md) | new |
| How far to trust labels | [Which labels to trust](../explanation/which-labels-to-trust.md) | new |
| Reviewing a finished cell | [Review a finished cell](../how-to/review-a-finished-cell.md) | new |
| Check a cell after someone else merged or split it | [Check a cell after someone else merged or split it](../how-to/check-a-cell-after-someone-else-merged-or-split-it.md) | new |
| Link the pieces a merge left apart | [Link the pieces a merge left apart](../how-to/link-the-pieces-a-merge-left-apart.md) | new |
| Merge a fragment into its cell | [Merge a fragment into its cell](../how-to/merge-a-fragment-into-its-cell.md) | new |
| Read a cell's history | [Read a cell's history: who changed what and when](../how-to/read-a-cells-history-who-changed-what-and-when.md) | new |
| Review the cells you traced this week | [Review the cells you traced this week](../how-to/review-the-cells-you-traced-this-week.md) | new |
| Review the links you made to other annotators' cells this week | [Review the links you made to other annotators' cells this week](../how-to/review-the-links-you-made-to-other-annotators-cells-this-week.md) | new |
| Bookmarks, Set Scale, Measure Line | [Bookmarks and measuring](../how-to/bookmarks-and-measuring.md) | new |
| Updating volume positions after registration work | [Update volume positions](../how-to/update-volume-positions.md) | new |
| Host recovery after a reboot or power cut | [Recover a host after a reboot](../how-to/recover-a-host-after-a-reboot.md) | new |
| Rotating a secret or client secret | [Rotate a secret](../how-to/rotate-a-secret.md) | new |
| Patching the OS, Docker or NVIDIA driver | [Patch a host](../how-to/patch-a-host.md) | new |
| Per-section contrast and prune cutoff | [Change contrast or prune cutoff](../how-to/change-contrast-or-prune-cutoff.md) | new |
| Backing up and restoring one section | [Back up and restore a section](../how-to/back-up-and-restore-a-section.md) | new |
| Adopting an old Viking-layout volume | [Adopt an old Viking volume](../how-to/adopt-an-old-viking-volume.md) | new |
| Debugging the Identity server and management site locally | [Debug the Identity server locally](../how-to/debug-the-identity-server-locally.md) | new |
| How the IIS services are deployed (Debug/Release, test apps, redirects, rollback) | [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md) | new |
| NAS address or SMB encryption on a build host | [Change a NAS address or SMB encryption](../how-to/change-a-nas-address-or-smb-encryption.md) | new |
| Security fix to a container image | [Apply a security fix to a container image](../how-to/apply-a-security-fix-to-a-container-image.md) | new |
| Locations and Child Structures tab columns | [Tab columns](locations-and-child-structures-columns.md) | new |
| Damaged and missing sections, annotator's view | [Recognise damaged and missing sections while tracing](../how-to/recognise-damaged-and-missing-sections-while-tracing.md) | new |
| Find open ends next to a missing or damaged section | [Find open ends next to a missing or damaged section](../how-to/find-open-ends-next-to-a-missing-or-damaged-section.md) | new |
| Pen tablet set-up | [Set up a pen tablet](../how-to/set-up-a-pen-tablet.md) | new |
| EF Core migrations for Identity | [Add an Identity migration](../how-to/add-an-identity-migration.md) | new; supersedes the migration sections of Viking `Servers/Identity.DataContext/README.md` |
| Running the WCF annotation server locally | [Run the WCF annotation server locally](../how-to/run-the-wcf-annotation-server-locally.md) | new |
| Identity certificate renewal | [Renew the Identity certificate](../how-to/renew-the-identity-certificate.md) | new |
| How one certificate reaches every host | [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md) | new |
| Add a name to the shared certificate | [Add a name to the shared certificate](../how-to/add-a-name-to-the-shared-certificate.md) | new |
| Check and push the shared certificate after each renewal | [Check and push the shared certificate after each renewal](../how-to/check-and-push-the-shared-certificate-after-each-renewal.md) | new |
| Install the shared certificate by hand when renewal fails | [Install the shared certificate by hand when renewal fails](../how-to/install-the-shared-certificate-by-hand-when-renewal-fails.md) | new |
| Read viking-certs' renew log | [Read viking-certs' renew log](../how-to/read-viking-certs-renew-log.md) | new |
| Recover from an expired certificate on one host | [Recover from an expired certificate on one host](../how-to/recover-from-an-expired-certificate-on-one-host.md) | new |
| Practise recovering from an expired certificate (Pebble, throwaway containers) | [Practise recovering from an expired certificate in throwaway containers](../how-to/practise-recovering-from-an-expired-certificate.md) | new (split from Recover from an expired certificate) |
| Reissue the shared certificate after a key leak | [Reissue the shared certificate after a key leak](../how-to/reissue-the-shared-certificate-after-a-key-leak.md) | new |
| Switching the web host between Let's Encrypt and ACME-EAB | [Switch the web host between Let's Encrypt and ACME-EAB without a sign-out gap](../how-to/switch-the-web-host-between-lets-encrypt-and-acme-eab.md) | new |
| Tell users before an Identity certificate renewal | [Tell users before an Identity certificate renewal](../how-to/tell-users-before-an-identity-certificate-renewal.md) | new |
| Restoring one volume's annotation database | [Restore a volume's annotation database](../how-to/restore-a-volume-annotation-database.md) | new; untested on a real backup |
| Whole-volume metadata backup and rollback | [Back up and roll back a volume](../how-to/back-up-and-roll-back-a-volume.md) | new |
| Reading the mosaic report | [Read the mosaic report](../how-to/read-the-mosaic-report.md) | new |
| Code histograms for older crushed volumes | [Compute code histograms](../how-to/compute-code-histograms-for-older-crushed-volumes.md) | new |
| Synapse size and position across a class | [Measure synapse size and position](../how-to/measure-synapse-size-and-position.md) | new |
| Compare presynaptic and postsynaptic line lengths on the same synapse | [Compare presynaptic and postsynaptic line lengths on the same synapse](../how-to/compare-presynaptic-and-postsynaptic-line-lengths-on-the-same-synapse.md) | new |
| Compute a synapse density per µm of cable, matched on tracing extent | [Compute a synapse density per µm of cable, matched on tracing extent](../how-to/compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md) | new |
| Measure how consistently annotators size synapses | [Measure how consistently annotators size synapses](../how-to/measure-how-consistently-annotators-size-synapses.md) | new |
| Class-by-class connectivity matrix | [Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md) | new |
| Viewer and Annotation Preferences | [Preferences reference](viewer-and-annotation-preferences.md) | new; settings of the Viking-Net4.8 client, which has no reference site of its own |
| Reporting a bad section or registration | [Report a bad section](../how-to/report-a-bad-section.md) | new |
| Channels and contrast while tracing | [Change channels and contrast while tracing](../how-to/change-channels-and-contrast-while-tracing.md) | new |
| Viking mesh views (Section menu) | [Check a registration with the mesh views](../how-to/check-a-registration-with-the-mesh-views.md) | new |
| Review Changes feed | [Watch others' edits with the review feed](../how-to/watch-others-edits-with-the-review-feed.md) | new |
| Annotation history from change data capture | [Recover annotation history](../how-to/recover-annotation-history-from-change-data-capture.md) | new; untested on live data |
| Duende IdentityServer upgrades | [Upgrade Duende IdentityServer](../how-to/upgrade-duende-identityserver.md) | new |
| Cloudflare token and Let's Encrypt account | [Rotate the Cloudflare token and Let's Encrypt account](../how-to/rotate-the-cloudflare-token-and-lets-encrypt-account.md) | new |
| Check and renew the hosts' registry tokens | [Check and renew the hosts' registry tokens](../how-to/check-and-renew-the-hosts-registry-tokens.md) | new |
| Keep one calendar of every expiring token, licence and certificate | [Keep one calendar of every expiring token, licence and certificate](../how-to/keep-one-calendar-of-every-expiring-token-licence-and-certificate.md) | new |
| Translate report and manual offsets | [Fix tile placement with manual offsets](../how-to/fix-tile-placement-with-manual-offsets.md) | Nornir `guides/tem_scripts.rst` (link left) |
| Copy or move a volume | [Copy or move a volume](../how-to/copy-or-move-a-volume.md) | new |
| Find bad section pairs | [Find bad section pairs](../how-to/find-bad-section-pairs.md) | new |
| SliceToVolume1 compared with SliceToVolumeLinear1 | [SliceToVolume1 and SliceToVolumeLinear1](../explanation/slicetovolume1-and-slicetovolumelinear1.md) | new |
| Check a finished volume before publishing it | [Check a finished volume before publishing it](../how-to/check-a-finished-volume-before-publishing-it.md) | new |
| Check a published volume before telling annotators it changed | [Check a published volume before telling annotators it changed](../how-to/check-a-published-volume-before-telling-annotators-it-changed.md) | new |
| Check a volume's registration chain for skipped sections | [Check a volume's registration chain for skipped sections](../how-to/check-a-volumes-registration-chain-for-skipped-sections.md) | new |
| Check that a published StosGroup zip matches the group's .stos files | [Check that a published StosGroup zip matches the group's .stos files](../how-to/check-that-a-published-stosgroup-zip-matches-the-groups-stos-files.md) | new |
| Choose a registration layout for a series with many damaged sections | [Choose a registration layout for a series with many damaged sections](../how-to/choose-a-registration-layout-for-a-series-with-many-damaged-sections.md) | new |
| Choose or change the center section | [Choose or change the center section](../how-to/choose-or-change-the-center-section.md) | new |
| Clean up stale SliceToVolume files after a center change | [Clean up stale SliceToVolume files after a center change](../how-to/clean-up-stale-slicetovolume-files-after-a-center-change.md) | new |
| Compare two builds of a whole volume | [Compare two builds of a whole volume](../how-to/compare-two-builds-of-a-whole-volume.md) | new |
| Compare two builds of one section side by side | [Compare two builds of one section side by side](../how-to/compare-two-builds-of-one-section-side-by-side.md) | new |
| Export the registered sections as an image stack | [Export the registered sections as an image stack](../how-to/export-the-registered-sections-as-an-image-stack.md) | new |
| Find damaged sections from the difference-image means | [Find damaged sections from the difference-image means](../how-to/find-damaged-sections-from-the-difference-image-means.md) | new |
| Find which StosMap and StosGroup a published VikingXML was made from | [Find which StosMap and StosGroup a published VikingXML was made from](../how-to/find-which-stosmap-and-stosgroup-a-published-vikingxml-was-made-from.md) | new |
| List a volume's untraced sections | [List a volume's untraced sections](../how-to/list-a-volumes-untraced-sections.md) | new |
| Move the center section back | [Move the center section back](../how-to/move-the-center-section-back.md) | new |
| Read and tune Grid refine results | [Read and tune Grid refine results](../how-to/read-and-tune-grid-refine-results.md) | new |
| Read the Translate report's needs-review split and act on it | [Read the Translate report's needs-review split and act on it](../how-to/read-the-translate-reports-needs-review-split-and-act-on-it.md) | new |
| Read the volume report for registration faults | [Read the volume report for registration faults](../how-to/read-the-volume-report-for-registration-faults.md) | new |
| Register across a damaged section with -NumAdjacentSections 2 | [Register across a damaged section with -NumAdjacentSections 2](../how-to/register-across-a-damaged-section-with-numadjacentsections-2.md) | new |
| Repair a missing or damaged pyramid tile | [Repair a missing or damaged pyramid tile](../how-to/repair-a-missing-or-damaged-pyramid-tile.md) | new |
| Score every pair with ScoreStosGroupQuality | [Score every pair with ScoreStosGroupQuality](../how-to/score-every-pair-with-scorestosgroupquality.md) | new |
| Section corrections (annotator view) | [Section corrections for annotators](../explanation/section-corrections-for-annotators.md) | new |
| Volume → Transform choices | [Choose the volume transform](../how-to/choose-the-volume-transform.md) | new |
| Duende licence key | [Set up and check the Duende licence key](../how-to/set-up-and-check-the-duende-licence-key.md) | new |
| Change-data-capture job and transaction log | [Watch the CDC job and transaction log](../how-to/watch-the-change-data-capture-job-and-transaction-log.md) | new; untested |
| Dev box certificates to viking-certs | [Move a dev box service to viking-certs](../how-to/move-a-dev-box-service-to-viking-certs.md) | new; untested |
| Registered vs corrected positions in exports | [Corrected positions in exports](../explanation/corrected-positions-in-exports.md) | new |
| Set up the correction service for the measurement scripts | [Set up the correction service for the measurement scripts](../how-to/set-up-the-correction-service-for-the-measurement-scripts.md) | new |
| Viking image cache | [Clear Viking's image cache](../how-to/clear-vikings-image-cache.md) | new |
| Per-section mosaic, channels, references and contrast | [Make one section look different](../how-to/make-one-section-look-different.md) | new |
| Synapse density along a cell | [Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md) | new; script `media/scripts/synapse_density.py` |
| Reciprocal and serial motifs | [Find reciprocal and serial motifs](../how-to/find-reciprocal-and-serial-motifs.md) | new; script `media/scripts/motifs.py` |
| Compare ON and OFF bipolar classes on the reciprocal share | [Compare ON and OFF bipolar classes on the reciprocal share](../how-to/compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md) | new |
| Compare ribbon counts per terminal between two classes | [Compare ribbon counts per terminal between two classes](../how-to/compare-ribbon-counts-per-terminal-between-two-classes.md) | new |
| Find reciprocal synapses at a ribbon | [Find reciprocal synapses at a ribbon](../how-to/find-reciprocal-synapses-at-a-ribbon.md) | new |
| Plot reciprocal share against linking for every bipolar cell | [Plot reciprocal share against linking for every bipolar cell](../how-to/plot-reciprocal-share-against-linking-for-every-bipolar-cell.md) | new |
| Which partner classes share a ribbon (dyad composition) per bipolar class | [Which partner classes share a ribbon (dyad composition) per bipolar class](../how-to/which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md) | new |
| Count ribbon synapse partners (dyads and triads) per class | [Count ribbon synapse partners (dyads and triads) per class](../how-to/count-ribbon-synapse-partners-dyads-and-triads-per-class.md) | new |
| Reproducible analyses, OData snapshots | [Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md) | new; script `media/scripts/odata_snapshot.py` |
| Lock and unlock a mosaic or section | [Lock and unlock a mosaic or section by hand](../how-to/lock-and-unlock-a-mosaic-or-section.md) | new |
| Score a hand registration fix | [Score a hand fix against the automatic pair](../how-to/score-a-hand-fix-against-the-automatic-pair.md) | new |
| Move a volume's image hosting, mirrors, About.xml | [Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md) | new |
| Legacy dev box deploys to stack.ps1 stacks | [Move a dev box service to its stack](../how-to/move-a-dev-box-service-to-its-stack.md) | new; untested |
| Annotation SQL log backups, point-in-time restore | [Back up the annotation transaction log](../how-to/back-up-the-annotation-transaction-log.md) | new; untested |
| Create a volume annotation database (scales, logins, registration) | [Create and register a volume database](../how-to/create-and-register-a-volume-database.md) | new; production steps untested |
| Path distance and branch order | [Measure distance along the cable](../how-to/measure-distance-along-the-cable.md) | new; script `media/scripts/cable_distance.py` |
| Statistics across cells, tracing bias | [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md) | new; script `media/scripts/tracing_bias.py` |
| Gap-junction coupling networks | [Map a gap-junction coupling network](../how-to/map-a-gap-junction-coupling-network.md) | new; script `media/scripts/gap_junction_network.py` |
| Check generic labels in a connectivity matrix | [Check generic labels in a connectivity matrix](../how-to/check-generic-labels-in-a-connectivity-matrix.md) | new |
| Check the gap-junction coupling matrix with doubtful cells counted | [Check the gap-junction coupling matrix with doubtful cells counted](../how-to/check-the-gap-junction-coupling-matrix-with-doubtful-cells-counted.md) | new |
| Compute gap-junction coupling density per µm of cable, matched on extent | [Compute gap-junction coupling density per µm of cable, matched on extent](../how-to/compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md) | new |
| Put a confidence interval on one connectivity-matrix square | [Put a confidence interval on one connectivity-matrix square](../how-to/put-a-confidence-interval-on-one-connectivity-matrix-square.md) | new |
| Test the gap-junction coupling matrix | [Test the gap-junction coupling matrix](../how-to/test-the-gap-junction-coupling-matrix.md) | new |
| Protect a slice-to-slice pair (Manual folder) | [Protect a slice-to-slice pair](../how-to/protect-a-slice-to-slice-pair.md) | new |
| Section and volume names in the VikingXML | [Rename sections and volumes in the VikingXML](../how-to/rename-sections-and-volumes-in-the-vikingxml.md) | new |
| RemoveTransform, RemoveStosGroup, ForceUpdateInputTransform | [Remove or re-run a transform or StosGroup](../how-to/remove-or-re-run-a-transform-or-stosgroup.md) | new |
| Morphology export fields (TLP/JSON) | [Morphology export fields](morphology-export-fields.md) | new |
| Viking's local files (cache, settings, logs) | [Viking's local files](vikings-local-files.md) | new |
| Whole-site disaster recovery order | [Recover the whole site](../how-to/recover-the-whole-site.md) | new; untested |
| Retire a volume | [Retire a volume](../how-to/retire-a-volume.md) | new; changing steps untested |
| IIS per-volume configuration backup and restore | [Back up and restore the IIS host's per-volume configuration](../how-to/back-up-and-restore-the-iis-volume-configuration.md) | new; restore untested |
| Moving Identity off the dev box (key ring) | [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md) | new; under review |
| Bring a retired volume back read-only | [Bring a retired volume back read-only](../how-to/bring-a-retired-volume-back-read-only.md) | new |
| Edit a StosMap (AddToStosMap, RemoveFromStosMap, SelectBestRegistrationChain) | [Edit a StosMap](../how-to/edit-a-stosmap.md) | new |
| Trial StosGroups, AddStos, CopyStosGroup | [Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md) | new |
| RepairXML, RecoverLinks, Cleanup, RenameFilter, SetFilterMaskName | [Repair a volume's VolumeData.xml](../how-to/repair-a-volumes-volumedata-xml.md) | new |
| Morphometrics per class (cable, branch points, Sholl, field size) | [Measure morphometrics across a class](../how-to/measure-morphometrics-across-a-class.md) | new; script `media/scripts/morphometrics.py` |
| Process calibre (diameter) by IPL depth per class | [Measure process calibre by IPL depth across a class](../how-to/measure-process-calibre-by-ipl-depth-across-a-class.md) | new; inline code over cell_skeleton.py, ipl_depth.py, compare_cell_class.py |
| Synapse placement on thick or thin stretches of a process | [Find where synapses sit along a process: thick or thin stretches](../how-to/find-where-synapses-sit-along-a-process-thick-or-thin-stretches.md) | new; inline code over synapse_density.py, cell_skeleton.py, ipl_depth.py, compare_cell_class.py |
| Branch angles and calibre taper at forks per class (Rall's 3/2 rule) | [Measure branch angles and taper across a class](../how-to/measure-branch-angles-and-taper-across-a-class.md) | new; inline code over synapse_density.py, cable_distance.py, z_truncation.py, edge_effects.py, ipl_depth.py, compare_cell_class.py |
| SWC in a simulator (NeuroM checks, passive NEURON run) | [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md) | new; inline code over cell_skeleton.py; NEURON block run on Linux only |
| Synapses as inputs in a NEURON model (section and x per contact, ExpSyn, gap junction stubs) | [Place a cell's annotated synapses as inputs in a NEURON model](../how-to/place-a-cells-synapses-as-inputs-in-a-neuron-model.md) | new; inline code over cell_skeleton.py and partner_classes.py; NEURON block run on Linux only |
| Two cells coupled through their annotated gap junctions in NEURON (both halves placed via the link, LinearMechanism, coupling coefficient) | [Couple two AII cells through their annotated gap junctions in NEURON](../how-to/couple-two-aii-cells-through-their-annotated-gap-junctions-in-neuron.md) | new; inline code over cell_skeleton.py and partner_classes.py; NEURON block run on Linux only |
| Comparing two classes statistically | [Compare two cell classes statistically](../how-to/compare-two-cell-classes-statistically.md) | new; script `media/scripts/class_stats.py` |
| Test many class pairs at once | [Test many class pairs at once](../how-to/test-many-class-pairs-at-once.md) | new |
| Bring the evidence for a class split together | [Bring the evidence for a class split together](../how-to/bring-the-evidence-for-a-class-split-together.md) | new |
| Check how a result moves when doubtful cells are counted | [Check how a result moves when doubtful cells are counted](../how-to/check-how-a-result-moves-when-doubtful-cells-are-counted.md) | new |
| Check how a rod pathway result moves with the fragment cut | [Check how a rod pathway result moves with the fragment cut](../how-to/check-how-a-rod-pathway-result-moves-with-the-fragment-cut.md) | new |
| Check how generic labels (AC, GAC, BC) move a pathway share | [Check how generic labels (AC, GAC, BC) move a pathway share](../how-to/check-how-generic-labels-move-a-pathway-share.md) | new |
| Check whether splitting a cell class is supported | [Check whether splitting a cell class is supported](../how-to/check-whether-splitting-a-cell-class-is-supported.md) | new |
| Report a pooled share or a median of cells | [Report a pooled share or a median of cells](../how-to/choose-a-pooled-share-or-a-median-of-cells.md) | new |
| Compare a case series with published values cell by cell | [Compare a case series with published values cell by cell](../how-to/compare-a-case-series-with-published-values-cell-by-cell.md) | new |
| Median count compared between classes, tracing extent as covariate | [Compare a median count between two classes with tracing extent as a covariate](../how-to/compare-a-median-count-between-two-classes-with-tracing-extent-as-a-covariate.md) | new |
| Compare a share between two classes when most cells have none | [Compare a share between two classes when most cells have none](../how-to/compare-a-share-between-two-classes-when-most-cells-have-none.md) | new |
| Compare two cell classes' partner distributions | [Compare two cell classes' partner distributions](../how-to/compare-two-cell-classes-partner-distributions.md) | new |
| Compare two classes' band medians with a permutation test within extent bands | [Compare two classes' band medians with a permutation test within extent bands](../how-to/compare-two-classes-band-medians-with-a-permutation-test-within-extent-bands.md) | new |
| Deposit a snapshot with the methods table for a fully offline rebuild | [Deposit a snapshot with the methods table for a fully offline rebuild](../how-to/deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md) | new |
| Estimate how many cells you need to compare two classes | [Estimate how many cells you need to compare two classes](../how-to/estimate-how-many-cells-you-need-to-compare-two-classes.md) | new |
| Estimate how many cells you need to detect a correlation | [Estimate how many cells you need to detect a correlation](../how-to/estimate-how-many-cells-you-need-to-detect-a-correlation.md) | new |
| Estimating how much of a cell lies outside the volume | [Estimate how much of a cell lies outside the volume before measuring it](../how-to/estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md) | new |
| Match cells on tracing extent before comparing rates between classes | [Match cells on tracing extent before comparing rates between classes](../how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md) | new |
| Measure linking completeness per class before a partner analysis | [Measure linking completeness per class before a partner analysis](../how-to/measure-linking-completeness-per-class-before-a-partner-analysis.md) | new |
| Put a confidence interval on a per-band median | [Put a confidence interval on a per-band median](../how-to/put-a-confidence-interval-on-a-per-band-median.md) | new |
| Put annotator variance into class comparisons | [Put annotator variance into class comparisons](../how-to/put-annotator-variance-into-class-comparisons.md) | new |
| Report a case series of a few well-linked cells | [Report a case series of a few well-linked cells](../how-to/report-a-case-series-of-a-few-well-linked-cells.md) | new |
| Report a result under every combination of inclusion rules | [Report a result under every combination of inclusion rules](../how-to/report-a-result-under-every-combination-of-inclusion-rules.md) | new |
| Summarise a share when most cells have none | [Summarise a share when most cells have none](../how-to/summarise-a-share-when-most-cells-have-none.md) | new |
| Write the methods paragraph and supplementary table for a Viking-derived count | [Write the methods paragraph and supplementary table for a Viking-derived count](../how-to/write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md) | new |
| Dendritic field coverage and tiling | [Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md) | new; script `media/scripts/field_coverage.py` |
| Test whether a class tiles the retina | [Test whether a class tiles the retina](../how-to/test-whether-a-class-tiles-the-retina.md) | new |
| Test whether two cell classes are placed independently | [Test whether two cell classes are placed independently](../how-to/test-whether-two-cell-classes-are-placed-independently.md) | new |
| Test whether two classes' dendritic fields overlap more than chance | [Test whether two classes' dendritic fields overlap more than chance](../how-to/test-whether-two-classes-dendritic-fields-overlap-more-than-chance.md) | new |
| Network export fields (JSON, GraphML, TLP, DOT) | [Network export fields](network-export-fields.md) | new |
| Move Viking to a new computer | [Move Viking to a new computer](../how-to/move-viking-to-a-new-computer.md) | new |
| Render a cell in 3D | [Render a cell in 3D](../how-to/render-a-cell-in-3d.md) | new; script `media/scripts/render_cell_3d.py` |
| IIS certificate install and renewal | [Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md) | new; changing steps untested |
| Deploy the IIS services, roll back, what -Action Export deletes | [Deploy the IIS services and roll back](../how-to/deploy-the-iis-services-and-roll-back.md) | new; share-writing steps untested |
| Common tracing mistakes, link-direction check | [Find and fix common tracing mistakes](../how-to/find-and-fix-common-tracing-mistakes.md) | new |
| Audit a cell's self gap junctions | [Audit a cell's self gap junctions: keyhole or annotation error](../how-to/audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md) | new |
| Audit same-cell chemical synapses | [Audit same-cell chemical synapses: autapse or merged cells](../how-to/audit-same-cell-chemical-synapses-autapse-or-merged-cells.md) | new |
| Synapses and gap junctions off a cell's traced cable | [Check that a cell's synapses and gap junctions lie on its traced cable](../how-to/check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md) | new |
| Check that both halves of a gap junction agree | [Check that both halves of a gap junction agree](../how-to/check-that-both-halves-of-a-gap-junction-agree.md) | new |
| Check that linked halves sit on sections near each other | [Check that linked halves sit on sections near each other](../how-to/check-that-linked-halves-sit-on-sections-near-each-other.md) | new |
| Check whether unlabelled partners are fragments | [Check whether unlabelled partners are fragments](../how-to/check-whether-unlabelled-partners-are-fragments.md) | new |
| Find cells merged from two cells | [Find cells merged from two cells](../how-to/find-cells-merged-from-two-cells.md) | new |
| Find cells whose end marks contradict children beyond them | [Find cells whose end marks contradict children beyond them](../how-to/find-cells-whose-end-marks-contradict-children-beyond-them.md) | new |
| Find cells whose partners differ from their class | [Find cells whose partners differ from their class](../how-to/find-cells-whose-partners-differ-from-their-class.md) | new |
| Find cells whose tracing stops at a hole of missing tiles | [Find cells whose tracing stops at a hole of missing tiles](../how-to/find-cells-whose-tracing-stops-at-a-hole-of-missing-tiles.md) | new |
| Find child structures on the wrong cell | [Find child structures on the wrong cell](../how-to/find-child-structures-on-the-wrong-cell.md) | new |
| Find child structures whose type doesn't fit their parent | [Find child structures whose type doesn't fit their parent](../how-to/find-child-structures-whose-type-doesnt-fit-their-parent.md) | new |
| Find circles larger than their membrane | [Find circles larger than their membrane](../how-to/find-circles-larger-than-their-membrane.md) | new |
| Find fragments that carry both halves of one synapse | [Find fragments that carry both halves of one synapse](../how-to/find-fragments-that-carry-both-halves-of-one-synapse.md) | new |
| Find fragments to merge across a volume | [Find fragments to merge across a volume](../how-to/find-fragments-to-merge-across-a-volume.md) | new |
| Find gaps inside a structure's run of sections | [Find gaps inside a structure's run of sections](../how-to/find-gaps-inside-a-structures-run-of-sections.md) | new |
| Find Off Edge marks placed away from the volume's edge | [Find Off Edge marks placed away from the volume's edge](../how-to/find-off-edge-marks-placed-away-from-the-volumes-edge.md) | new |
| Find structures with no locations or with locations on a missing section | [Find structures with no locations or with locations on a missing section](../how-to/find-structures-with-no-locations-or-with-locations-on-a-missing-section.md) | new |
| Find synapse halves linked to their own cell | [Find synapse halves linked to their own cell](../how-to/find-synapse-halves-linked-to-their-own-cell.md) | new |
| Find synapse halves that sit outside their cell's sections | [Find synapse halves that sit outside their cell's sections](../how-to/find-synapse-halves-that-sit-outside-their-cells-sections.md) | new |
| Find synapse halves whose link points the wrong way | [Find synapse halves whose link points the wrong way](../how-to/find-synapse-halves-whose-link-points-the-wrong-way.md) | new |
| Find synapses that sit over a hole of missing tiles | [Find synapses that sit over a hole of missing tiles](../how-to/find-synapses-that-sit-over-a-hole-of-missing-tiles.md) | new |
| Find the sections where a cell is still drawn with circles | [Find the sections where a cell is still drawn with circles](../how-to/find-the-sections-where-a-cell-is-still-drawn-with-circles.md) | new |
| Find two cells traced through one profile | [Find two cells traced through one profile](../how-to/find-two-cells-traced-through-one-profile.md) | new |
| Find unlinked location islands inside a cell | [Find unlinked location islands inside a cell](../how-to/find-unlinked-location-islands-inside-a-cell.md) | new |
| Find where a trace left its cell | [Find where a trace left its cell](../how-to/find-where-a-trace-left-its-cell.md) | new |
| Link a gap junction between sister branches of one cell | [Link a gap junction between sister branches of one cell](../how-to/link-a-gap-junction-between-sister-branches-of-one-cell.md) | new |
| Generic-labelled partners to check for cells near a cut | [List the generic-labelled partners to check in Viking for cells near a cut](../how-to/list-the-generic-labelled-partners-to-check-in-viking-for-cells-near-a-cut.md) | new |
| Rank cells whose tracing stops short of their synapses | [Rank cells whose tracing stops short of their synapses](../how-to/rank-cells-whose-tracing-stops-short-of-their-synapses.md) | new |
| Screen a class for same-cell chemical synapses | [Screen a class for same-cell chemical synapses](../how-to/screen-a-class-for-same-cell-chemical-synapses.md) | new |
| Settle Off Edge marks on locations linked above and below | [Settle Off Edge marks on locations linked above and below](../how-to/settle-off-edge-marks-on-locations-linked-above-and-below.md) | new |
| Settle one-way links between same-type halves | [Settle one-way links between same-type halves](../how-to/settle-one-way-links-between-same-type-halves.md) | new |
| Use self gap junctions per class as a tracing-quality check | [Use self gap junctions per class as a tracing-quality check](../how-to/use-self-gap-junctions-per-class-as-a-tracing-quality-check.md) | new |
| Split or merge a cell | [Split or merge a cell](../how-to/split-or-merge-a-cell.md) | new |
| Trial slice-to-volume compared in Viking | [Build a trial slice-to-volume and compare it in Viking](../how-to/build-a-trial-slice-to-volume-and-compare-it-in-viking.md) | new |
| nornir-build utility commands (list, report, repair) | [nornir-build utility commands](nornir-build-utility-commands.md) | new |
| IIS host health and cleanup | [Check the IIS host's health](../how-to/check-the-iis-host.md) | new; cleanup step untested |
| A volume's test (Debug) IIS applications | [Add or remove a volume's test IIS applications](../how-to/add-or-remove-a-volumes-test-iis-applications.md) | new; IIS-changing steps untested |
| Retire a volume's IIS applications and pools | [Retire a volume's IIS applications and pools](../how-to/retire-a-volumes-iis-applications-and-pools.md) | new; IIS-changing steps untested |
| Claim a cell, hand it on, take one over | [Pick a cell to trace and hand it on](../how-to/pick-a-cell-and-hand-it-on.md) | new |
| Answer a link check on a cell you no longer trace | [Answer a link check on a cell you no longer trace](../how-to/answer-a-link-check-on-a-cell-you-no-longer-trace.md) | new |
| Answer a reviewer's notes after Needs Work | [Answer a reviewer's notes after Needs Work](../how-to/answer-a-reviewers-notes-after-needs-work.md) | new |
| Ask another annotator to check a link on their cell | [Ask another annotator to check a link on their cell](../how-to/ask-another-annotator-to-check-a-link-on-their-cell.md) | new |
| Hand a half-traced cell to another annotator | [Hand a half-traced cell to another annotator](../how-to/hand-a-half-traced-cell-to-another-annotator.md) | new |
| List the cells you have claimed or left open | [List the cells you have claimed or left open](../how-to/list-the-cells-you-have-claimed-or-left-open.md) | new |
| Reply to a link check another annotator sent you | [Reply to a link check another annotator sent you](../how-to/reply-to-a-link-check-another-annotator-sent-you.md) | new |
| Resume your own cell after weeks away | [Resume your own cell after weeks away](../how-to/resume-your-own-cell-after-weeks-away.md) | new |
| Split one cell's tracing between two annotators by branch | [Split one cell's tracing between two annotators by branch](../how-to/split-one-cells-tracing-between-two-annotators-by-branch.md) | new |
| Branch points and tangential processes | [Trace across a branch point and a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md) | new; two clips |
| TEM script step names (-start-at, -stop-after) | [TEMImport, TEMBuild and TEMAlign step names](tem-script-step-names.md) | new |
| Check tile brightness gains after import | [Check tile brightness gains after import](../how-to/check-tile-brightness-gains-after-import.md) | new |
| Choose -CrushK and -CropTo for a new microscope | [Choose -CrushK and -CropTo for a new microscope](../how-to/choose-crushk-and-cropto-for-a-new-microscope.md) | new |
| Choose -DefaultThreshold from the prune scores of crushed tiles | [Choose -DefaultThreshold from the prune scores of crushed tiles](../how-to/choose-defaultthreshold-from-the-prune-scores-of-crushed-tiles.md) | new |
| How annotations relate to a volume's files, and what a change does to them | [Annotated volumes](annotated-volumes.md) | new |
| Quantized tile model, gain and shading correction, how Viking decodes | [Quantized tiles](quantized-tiles.md) | new |
| Import from DM4, MRC or a plain image folder | [Import from DM4, MRC or a plain image folder](../how-to/import-from-dm4-mrc-or-a-plain-image-folder.md) | new |
| Verify an MRC capture against its imported tiles before archiving it | [Verify an MRC capture against its imported tiles before archiving it](../how-to/verify-an-mrc-capture-against-its-imported-tiles-before-archiving-it.md) | new |
| Verify the raw capture against the imported tiles before archiving it | [Verify the raw capture against the imported tiles before archiving it](../how-to/verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md) | new |
| Warp-metric heat maps | [Read the stos warp-metric heat maps](../how-to/read-the-stos-warp-metric-heat-maps.md) | new; media 07k |
| Stratification profile of a cell or class | [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md) | new; media 07j |
| Compare two labels' stratification profiles | [Compare two labels' stratification profiles](../how-to/compare-two-labels-stratification-profiles.md) | new |
| Match an unlabelled cell to a class | [Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md) | new |
| Bulk SWC export to navis or NEURON | [Export a class's skeletons to navis or NEURON](../how-to/export-a-class-of-skeletons-to-navis-or-neuron.md) | new; NEURON step untested on Windows |
| Change an IIS pool account's password | [Change an IIS pool account's password](../how-to/change-an-iis-pool-accounts-password.md) | new; changing steps untested |
| Who calls a volume's OData (IIS logs) | [Who calls a volume's OData](who-calls-a-volumes-odata.md) | new |
| Export Portal (static /Export page) | [Deploy and check the Export Portal](../how-to/deploy-and-check-the-export-portal.md) | new; deploy steps untested |
| Locked or expired service account | [A service account is locked or expired](../how-to/recover-a-locked-or-expired-service-account.md) | new; AD steps untested |
| Varicosities and rapidly narrowing processes | [Trace a varicosity and a rapidly narrowing process](../how-to/trace-a-varicosity-and-a-rapidly-narrowing-process.md) | new; two clips (07n) |
| Recognise a ganglion cell dendrite among amacrine processes | [Recognise a ganglion cell dendrite among amacrine processes](../how-to/recognise-a-ganglion-cell-dendrite-among-amacrine-processes.md) | new |
| Recognise a keyhole and trace the process through it | [Recognise a keyhole and trace the process through it](../how-to/recognise-a-keyhole-and-trace-the-process-through-it.md) | new |
| Recognise and trace a bipolar cell to its axon terminal | [Recognise and trace a bipolar cell to its axon terminal](../how-to/recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md) | new |
| Recognise and trace a horizontal cell | [Recognise and trace a horizontal cell](../how-to/recognise-and-trace-a-horizontal-cell.md) | new |
| Recognise and trace a Müller cell through the layers | [Recognise and trace a Müller cell through the layers](../how-to/recognise-and-trace-a-muller-cell-through-the-layers.md) | new |
| Recognise and trace an amacrine cell | [Recognise and trace an amacrine cell](../how-to/recognise-and-trace-an-amacrine-cell.md) | new |
| Recognise microglia and trace their processes | [Recognise microglia and trace their processes](../how-to/recognise-microglia-and-trace-their-processes.md) | new |
| Tell a crossing or touching process from a branch | [Tell a crossing or touching process from a branch](../how-to/tell-a-crossing-or-touching-process-from-a-branch.md) | new |
| Tell a displaced amacrine cell from a ganglion cell in the GCL | [Tell a displaced amacrine cell from a ganglion cell in the GCL](../how-to/tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md) | new |
| Tell an amacrine varicosity from a bipolar cell terminal in the IPL | [Tell an amacrine varicosity from a bipolar cell terminal in the IPL](../how-to/tell-an-amacrine-varicosity-from-a-bipolar-cell-terminal-in-the-ipl.md) | new |
| Tell an axon from a dendrite on a section | [Tell an axon from a dendrite on a section](../how-to/tell-an-axon-from-a-dendrite-on-a-section.md) | new |
| Tell glial from neuronal profiles by their contents | [Tell glial from neuronal profiles by their contents](../how-to/tell-glial-from-neuronal-profiles-by-their-contents.md) | new |
| Trace a cell across a fold | [Trace a cell across a fold](../how-to/trace-a-cell-across-a-fold.md) | new |
| Trace a cell across a tile seam | [Trace a cell across a tile seam](../how-to/trace-a-cell-across-a-tile-seam.md) | new |
| Trace a cell across a torn section | [Trace a cell across a torn section](../how-to/trace-a-cell-across-a-torn-section.md) | new |
| Trace a cell wrapped by glia | [Trace a cell wrapped by glia](../how-to/trace-a-cell-wrapped-by-glia.md) | new |
| Trace a ganglion cell axon to the edge of the volume | [Trace a ganglion cell axon to the edge of the volume](../how-to/trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md) | new |
| Trace a myelinated axon and its nodes | [Trace a myelinated axon and its nodes](../how-to/trace-a-myelinated-axon-and-its-nodes.md) | new |
| Trace a photoreceptor terminal | [Trace a photoreceptor terminal](../how-to/trace-a-photoreceptor-terminal.md) | new |
| Trace a process through a bundle of same-size neighbours | [Trace a process through a bundle of same-size neighbours](../how-to/trace-a-process-through-a-bundle-of-same-size-neighbours.md) | new |
| Trace a wide-field process across many sections efficiently | [Trace a wide-field process across many sections efficiently](../how-to/trace-a-wide-field-process-across-many-sections-efficiently.md) | new |
| Trace blood vessels and the cells beside them | [Trace blood vessels and the cells beside them](../how-to/trace-blood-vessels-and-the-cells-beside-them.md) | new |
| What to do when many traces jump between two sections | [What to do when many traces jump between two sections](../how-to/what-to-do-when-many-traces-jump-between-two-sections.md) | new |
| Start a partner cell from an unlinked half | [Start a partner cell from an unlinked synapse half](../how-to/start-a-partner-cell-from-an-unlinked-synapse-half.md) | new |
| First-time IIS host build | [Build or rebuild the IIS host](../how-to/build-or-rebuild-the-iis-host.md) | new; replaces ConfigureIIS; changing steps untested |
| Diagnose and repair a volume's Export application | [Diagnose and repair a volume's Export application](../how-to/diagnose-and-repair-a-volumes-export-application.md) | new; repairs untested |
| Which transform each consumer uses | [Which transform each consumer uses](which-transform-each-consumer-uses.md) | new |
| LinearizeVolume settings, measured | [What LinearizeVolume's settings do](../explanation/linearizevolume-settings.md) | new; drift benefit untested (2-section volume) |
| How a commit reaches a running service | [From a commit to a running service](../explanation/from-a-commit-to-a-running-service.md) | new |
| Transform file contract (Nornir, Viking, Sam2Trainer) | [Transform files across the repositories](../explanation/transform-files-across-the-repositories.md) | new; format detail stays in nornir-imageregistration and Viking docs |
| Synapse depths beside the arbor | [Compare a class's synapse depths with its arbor](../how-to/compare-synapse-depths-with-the-arbor.md) | new; media 07m |
| Axon and dendrite labels in SWC | [Label axon and dendrite in an exported skeleton](../how-to/label-axon-and-dendrite-in-a-skeleton.md) | new |
| Clustering cells into types | [Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md) | new |
| Synapse half across sections | [Trace a synapse that spans several sections](../how-to/trace-a-synapse-that-spans-several-sections.md) | new |
| Gap-junction partner, adherens beside it | [Trace a gap-junction partner from start to finish](../how-to/trace-a-gap-junction-partner-from-start-to-finish.md) | new |
| Off Edge or Untraceable | [Choose Off Edge or Untraceable](../how-to/choose-off-edge-or-untraceable.md) | new |
| Settle a doubtful cell and relabel it | [Settle a doubtful cell and relabel it](../how-to/settle-a-doubtful-cell-and-relabel-it.md) | new |
| Settle a volume's Questionable locations | [Settle a volume's Questionable locations](../how-to/settle-a-volumes-questionable-locations.md) | new |
| Settle a volume's Unknown structures | [Settle a volume's Unknown structures](../how-to/settle-a-volumes-unknown-structures.md) | new |
| Unknown Structure, Questionable tag or note: which to use | [When to use Unknown Structure, the Questionable tag or a note, and how reviewers find them](../how-to/use-unknown-structure-the-questionable-tag-or-a-note.md) | new |
| Check your own cell before Done | [Check your own cell before you tag it Done](../how-to/check-your-own-cell-before-you-tag-it-done.md) | new |
| Annotations slow or missing in Viking | [Find why annotations load slowly or are missing](../how-to/find-why-annotations-load-slowly-or-are-missing-in-viking.md) | new |
| Find which of your edits did not save | [Find which of your edits did not save](../how-to/find-which-of-your-edits-did-not-save.md) | new |
| Find why one Viking save failed on the WCF annotation server | [Find why one Viking save failed on the WCF annotation server](../how-to/find-why-one-viking-save-failed-on-the-wcf-annotation-server.md) | new |
| Fix or delete another annotator's annotation | [Move or delete an annotation another annotator made](../how-to/move-or-delete-an-annotation-another-annotator-made.md) | new |
| Undo an edit, recover a deleted annotation | [Undo an edit or get back a deleted annotation](../how-to/undo-an-edit-or-get-back-a-deleted-annotation.md) | new |
| GPU resets and lost CUDA contexts | [Find why the GPU reset and a segmentation server lost its CUDA context](../how-to/find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md) | new |
| Find lost work across Nornir submodules | [Find lost work across Nornir's submodules](../how-to/find-lost-work-across-nornir-submodules.md) | new; from nornir-commit-push Audit mode |
| Add or replace a scripted figure | [Add or replace a scripted figure on this site](../how-to/add-or-replace-a-scripted-figure-on-this-site.md) | new |
| Add captions and a still image to a movie on this site | [Add captions and a still image to a movie on this site](../how-to/add-captions-and-a-still-image-to-a-movie-on-this-site.md) | new |
| Add or change a diagram and check it at every width | [Add or change a diagram and check it at every width](../how-to/add-or-change-a-diagram-and-check-it-at-every-width.md) | new |
| Documentation site build check and rollback | [Check that the documentation site serves the latest build, and roll it back](../how-to/check-and-roll-back-the-documentation-site.md) | new |
| Find the pages a code change affects | [Find the pages a code change affects](../how-to/find-the-pages-a-code-change-affects.md) | new |
| Fix a linkcheck failure | [Fix a linkcheck failure](../how-to/fix-a-linkcheck-failure.md) | new |
| Fix a page pulled from the Viking repository that breaks the build | [Fix a page pulled from the Viking repository that breaks the build](../how-to/fix-a-page-pulled-from-the-viking-repository-that-breaks-the-build.md) | new |
| Preview the site locally while you edit | [Preview the site locally while you edit](../how-to/preview-the-site-locally-while-you-edit.md) | new |
| Read a failed site CI run | [Read a failed site CI run](../how-to/read-a-failed-site-ci-run.md) | new |
| Read and fix a check_examples.py failure | [Read and fix a check_examples.py failure](../how-to/read-and-fix-a-check-examples-failure.md) | new |
| Restore the documentation site on a new web host | [Restore the documentation site on a new web host](../how-to/restore-the-documentation-site-on-a-new-web-host.md) | new |
| Write a Viking reference page that builds in both places | [Write a Viking reference page that builds in both places](../how-to/write-a-viking-reference-page-that-builds-in-both-places.md) | new |
| Narrow the brute-force search | [Narrow the brute-force search with -AngleRange and -NoFlipCheck](../how-to/narrow-the-brute-force-search-with-anglerange-and-noflipcheck.md) | new |
| Add newly captured sections to a volume | [Add newly captured sections to a volume](../how-to/add-newly-captured-sections-to-a-volume.md) | new |
| Rebuild one section after replacing its tiles | [Rebuild one section after replacing its tiles](../how-to/rebuild-one-section-after-replacing-its-tiles.md) | new |
| Clock sync and skew | [Clock sync on the hosts and what a skewed clock breaks](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md) | new |
| Dev box console log rotation | [Rotate Docker console logs on the dev box](../how-to/rotate-docker-console-logs-on-the-dev-box.md) | new |
| Get commits out of a Nornir dev container | [Get commits out of a Nornir dev container](../how-to/get-commits-out-of-a-nornir-dev-container.md) | new |
| Colour-blind check for figures | [Check a figure for colour-blind readers](../how-to/check-a-figure-for-colour-blind-readers.md) | new |
| Check a page at phone and iPad width | [Check a page at phone and iPad width](../how-to/check-a-page-at-phone-and-ipad-width.md) | new |
| Check a page with the keyboard and a screen reader | [Check a page with the keyboard and a screen reader](../how-to/check-a-page-with-the-keyboard-and-a-screen-reader.md) | new |
| Check a Viking or Pyre screenshot for colour-blind readers | [Check a Viking or Pyre screenshot for colour-blind readers](../how-to/check-a-viking-or-pyre-screenshot-for-colour-blind-readers.md) | new |
| Check contrast the accessibility check cannot measure | [Check contrast the accessibility check cannot measure](../how-to/check-contrast-the-accessibility-check-cannot-measure.md) | new |
| Run the site's accessibility check and read its output | [Run the site's accessibility check and read its output](../how-to/run-the-sites-accessibility-check-and-read-its-output.md) | new |
| Write a text version for a plot | [Write a text version for a plot](../how-to/write-a-text-version-for-a-plot.md) | new |
| Write alt text and a text version for a tissue figure | [Write alt text and a text version for a tissue figure](../how-to/write-alt-text-and-a-text-version-for-a-tissue-figure.md) | new |
| Soma volume (Cavalieri) | [Measure soma volume and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md) | new |
| Annotator agreement on soma circles | [Measure how consistently annotators draw soma circles](../how-to/measure-how-consistently-annotators-draw-soma-circles.md) | new |
| Sections a failed brute-force registration skipped | [Find the sections a failed brute-force registration skipped](../how-to/find-the-sections-a-failed-brute-force-registration-skipped.md) | new |
| Certificate for an nginx volume server | [Get and renew a certificate for an nginx volume server](../how-to/get-and-renew-a-certificate-for-an-nginx-volume-server.md) | new |
| Read health-check output | [Read health-check output and fix an unhealthy container](../how-to/read-health-check-output-and-fix-an-unhealthy-container.md) | new |
| WSL VM memory and swap on the dev box | [Size the dev box's WSL VM memory and swap](../how-to/size-the-dev-boxs-wsl-vm-memory-and-swap.md) | new |
| Swap and memory on a compute host | [Swap and memory on a Linux compute host](../explanation/swap-and-memory-headroom-on-a-linux-compute-host.md) | new |
| Memory on the GPU host | [Memory on the GPU host](../explanation/memory-on-the-gpu-host.md) | new |
| Out-of-memory kills after an incident | [Find and read out-of-memory kills after an incident](../how-to/find-and-read-out-of-memory-kills-after-an-incident.md) | new |
| Find and read a stack's saved before-action console logs | [Find and read a stack's saved before-action console logs](../how-to/find-and-read-a-stacks-saved-before-action-console-logs.md) | new |
| Recover from a lost or stolen operator machine | [Recover from a lost or stolen operator machine](../how-to/recover-from-a-lost-or-stolen-operator-machine.md) | new |
| Run an incident from first report to all-clear | [Run an incident from first report to all-clear](../how-to/run-an-incident-from-first-report-to-all-clear.md) | new |
| Save every host's logs before a restart, for an incident | [Save every host's logs before a restart, for an incident](../how-to/save-every-hosts-logs-before-a-restart-for-an-incident.md) | new |
| Test SQL Server memory cap | [Check or change the test SQL Server's memory cap](../how-to/check-or-change-the-test-sql-servers-memory-cap.md) | new |
| Sections with the wrong pixel size | [Fix sections with the wrong pixel size](../how-to/fix-sections-with-the-wrong-pixel-size.md) | new |
| Brute force on GPU workers | [Run brute-force registration on GPU workers](../how-to/run-brute-force-registration-on-gpu-workers.md) | new; untested on GPU |
| Placing boundary markers (layer borders) | [Place boundary markers for a layer](../how-to/place-boundary-markers-for-a-layer.md) | new |
| Reading a volume's structure types, notes and keys | [Read a volume's structure types before you start](../how-to/read-a-volumes-structure-types-before-you-start.md) | new |
| Why a container restarted | [Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md) | new |
| What each server log records, and what it never records | [What each server log records, and what it never records](../explanation/what-each-server-log-records-and-what-it-never-records.md) | new |
| What the services see as the client address | [What the services see as the client address](../explanation/what-the-services-see-as-the-client-address.md) | new |
| Segmentation containers: one tag, different builds | [How the segmentation model containers share one image tag but run different builds](../explanation/how-the-segmentation-model-containers-share-one-image-tag-but-run-different-builds.md) | new |
| Bump a Nornir package's version | [Bump a Nornir package's version](../how-to/bump-a-nornir-packages-version.md) | new |
| Update a Nornir checkout to the latest submodule tips | [Update a Nornir checkout to the latest submodule tips](../how-to/update-a-nornir-checkout-to-the-latest-submodule-tips.md) | new |
| Check that a class is complete | [Check that a class is complete before population statistics](../how-to/check-that-a-class-is-complete-before-population-statistics.md) | new |
| Soma size per class | [Measure soma size per class](../how-to/measure-soma-size-per-class.md) | new |
| Ship a Nornir change across submodules | [Ship a Nornir change across submodules](../how-to/ship-a-nornir-change-across-submodules.md) | new |
| Add a file to the Nornir test corpus | [Add a file to the Nornir test corpus](../how-to/add-a-file-to-the-nornir-test-corpus.md) | new |
| Update a stack after a floating-tag pull | [Update a stack after a floating-tag pull](../how-to/update-a-stack-after-a-floating-tag-pull.md) | new |
| What pruning removes from the image store | [What pruning removes from the dev box's image store](../explanation/what-pruning-removes-from-the-dev-boxs-image-store.md) | new |
| Boundary markers (layer borders, depth) | [Boundary markers](../explanation/boundary-markers.md) | new |
| Write a Nornir test | [Write a Nornir test](../how-to/write-a-nornir-test.md) | new |
| Release Nornir images | [Release Nornir images](../how-to/release-nornir-images.md) | new |
| What changes for annotators in each Viking release | [Viking change log](viking/client/changelog.md) | umbrella (pulled from Viking-Net4.8) |
| Which build each service container runs | [Find which build each service container runs](../how-to/find-which-build-each-service-container-runs.md) | new |
| How a schema step reaches each volume | [How one schema step travels from a commit to each volume](../explanation/how-one-schema-step-travels-from-a-commit-to-each-volume.md) | new |
| Run the Nornir test suites | [Run the Nornir test suites](../how-to/run-the-nornir-test-suites.md) | new |
| Profile and debug GPU stages | [Profile and debug GPU (CuPy) stages](../how-to/profile-and-debug-gpu-stages.md) | new |
| Debug and profile Nornir Python in the programmer shell | [Debug and profile Nornir Python in the programmer shell](../how-to/debug-and-profile-nornir-python.md) | new |
| Debug the Viking client | [Debug the Viking client](../how-to/debug-the-viking-client.md) | new |
| Mosaic regularity and density of a class | [Measure a class's mosaic](../how-to/measure-a-class-mosaic-regularity-and-density.md) | new |
| Truncation at the top and bottom of the volume | [Check truncation at the top and bottom of the volume](../how-to/check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md) | new |
| A gap in the registration chain | [Find and fix a gap in the registration chain](../how-to/find-and-fix-a-gap-in-the-registration-chain.md) | new |
| Serve a volume over HTTPS | [Serve a volume over HTTPS](../how-to/serve-a-volume-over-https-for-viking-and-the-segmentation-server.md) | new |
| Check a volume's annotation schema version | [Check a volume's annotation schema version before publishing it](../how-to/check-a-volumes-annotation-schema-version-before-publishing-it.md) | new |
| Dev box gRPC projects vs the web host's stack | [How the dev box's gRPC annotation projects differ from the web host's stack](../explanation/how-the-dev-boxs-grpc-annotation-projects-differ-from-the-web-hosts-stack.md) | new |
| Publish a volume folder to the web server | [Publish a volume folder to the web server](../how-to/publish-a-volume-folder-to-the-web-server.md) | new |
| Which StosMap goes with which StosGroup | [How StosMaps pick the pairs each VikingXML lists](../explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md) | new |
| Point VikingAU at a dev box gRPC service | [Point VikingAU at a dev box gRPC annotation service safely](../how-to/point-vikingau-at-a-dev-box-grpc-annotation-service.md) | new |
| gRPC annotation introspection client | [Register or replace the gRPC annotation introspection client](../how-to/register-or-replace-the-grpc-annotation-introspection-client.md) | new |
| Oblique gap junction vs adherens | [Tell an oblique gap junction from an adherens junction](../how-to/tell-an-oblique-gap-junction-from-an-adherens-junction.md) | new |
| Ribbonless synapse versus a synapse whose ribbon was missed | [Tell a bipolar cell's ribbonless synapse from a ribbon synapse whose ribbon was missed](../how-to/tell-a-bipolar-cells-ribbonless-synapse-from-a-ribbon-synapse-whose-ribbon-was-missed.md) | new |
| Tell a conventional synapse from an oblique membrane cut or a fold | [Tell a conventional synapse from an oblique membrane cut or a fold](../how-to/tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md) | new |
| Tell a ribbon synapse from a ribbon cut obliquely across sections | [Tell a ribbon synapse from a ribbon cut obliquely across sections](../how-to/tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md) | new |
| Synapse or gap junction cut flat versus membrane cut at a slant | [Tell a synapse or gap junction cut flat from a membrane cut at a slant](../how-to/tell-a-synapse-or-gap-junction-cut-flat-from-a-membrane-cut-at-a-slant.md) | new |
| Type a cell from all evidence | [Type an unlabelled cell from CMP, stratification and partners together](../tutorials/type-an-unlabelled-cell-from-cmp-stratification-and-partners.md) | new |
| Confirm a soma from nucleus, size and sections | [Confirm a soma: nucleus, size and the sections it spans](../how-to/confirm-a-soma-nucleus-size-and-the-sections-it-spans.md) | new |
| Judge a small structure | [Judge a small structure: zoom, contrast and adjacent sections](../how-to/judge-a-small-structure-zoom-contrast-and-adjacent-sections.md) | new |
| Recording a cell class when the soma is outside the volume | [Record a cell's class when the soma is outside the volume or the class is uncertain](../how-to/record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md) | new |
| Edge effects on per-cell counts | [Check for edge effects](../how-to/check-for-edge-effects-by-distance-from-the-volume-edge.md) | new |
| Dev box gRPC annotation services for RC1 and RC2 | [Operate the dev box's gRPC annotation services for RC1 and RC2](../how-to/operate-the-dev-boxs-grpc-annotation-services.md) | new |
| Set up a gRPC annotation service for a new or WCF-only volume | [Set up a gRPC annotation service for a new or WCF-only volume](../how-to/set-up-a-grpc-annotation-service-for-a-new-volume.md) | new |
| Add or change a name on the dev box's reverse proxy | [Add, change or remove a name on the dev box's reverse proxy safely](../how-to/add-change-or-remove-a-name-on-the-dev-boxs-reverse-proxy.md) | new |
| Give the proxy and Identity their own address on the public VLAN | [Give the proxy and Identity their own address on the public VLAN](../how-to/give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md) | new |
| Before creating a Docker network on a shared host | [Before creating a Docker network on a shared host](../how-to/before-creating-a-docker-network-on-a-shared-host.md) | new |
| Move a segmentation model between networks without a gap | [Move a segmentation model between networks without a gap](../how-to/move-a-segmentation-model-between-networks-without-a-gap.md) | new |
| Route a name through the web host's proxy | [Route a name through the web host's proxy](../how-to/route-a-name-through-the-web-hosts-proxy.md) | new |
| Routing a segmentation model from a compute host to the proxy | [Route a segmentation model from a compute host to the web host's proxy](../how-to/route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md) | new |
| Run the proxy and segmentation on one host over the backend network | [Run the proxy and segmentation on one host over the backend network](../how-to/run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md) | new |
| Run the web host's proxy behind a TLS-terminating load balancer | [Run the web host's proxy behind a TLS-terminating load balancer](../how-to/run-the-web-hosts-proxy-behind-a-tls-terminating-load-balancer.md) | new |
| How About.xml works | [How About.xml works](../explanation/how-about-xml-works.md) | new |
| Re-publish one StosGroup | [Re-publish one StosGroup after hand edits](../how-to/re-publish-one-stosgroup-after-hand-edits.md) | new |
| Update Docker Desktop on the dev box | [Update Docker Desktop on the dev box safely](../how-to/update-docker-desktop-on-the-dev-box-safely.md) | new |
| Public names the dev box serves | [Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md) | new |
| What CreateVikingXML writes | [What CreateVikingXML writes and when it rewrites](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md) | new |
| Annotators' caches after a registration change | [Check that annotators' Viking caches match the server](../how-to/check-annotators-viking-caches-after-a-registration-change.md) | new |
| Recover the dev box after a restart | [Recover the dev box after a Docker Desktop or WSL restart](../how-to/recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md) | new |
| Free disk space on the dev box | [Free disk space on the dev box](../how-to/free-disk-space-on-the-dev-box.md) | new |
| Free disk space inside a volume | [Free disk space inside a volume](../how-to/free-disk-space-inside-a-volume.md) | new |
| Keep a Windows dev box's C | [Keep a Windows dev box's C: drive from filling](../how-to/keep-a-windows-dev-boxs-c-drive-from-filling.md) | new |
| Keep import caches off an archived capture | [Keep import caches off an archived capture](../how-to/keep-import-caches-off-an-archived-capture.md) | new |
| Measure refine memory on one full-size section pair | [Measure refine memory on one full-size section pair](../how-to/measure-refine-memory-on-one-full-size-section-pair.md) | new |
| Size a build host's memory and concurrency | [Size a build host's memory and concurrency](../how-to/size-a-build-hosts-memory-and-concurrency.md) | new |
| Fix the training container's /storage4 mount | [Fix a broken /storage4 mount in the training container](../how-to/fix-a-broken-storage4-mount-in-the-training-container.md) | new; from Sam2Trainer docker/ |
| Check and compact the WSL virtual disk | [Check and compact the WSL virtual disk](../how-to/check-and-compact-the-wsl-virtual-disk.md) | new |
| Mount the NAS in WSL | [Mount the NAS in WSL for the training mirror](../how-to/mount-the-nas-in-wsl-for-the-training-mirror.md) | new; from Sam2Trainer scripts/WSL/wsl-training.README |
| Restore gallery review lists | [Restore the gallery review lists from a backup](../how-to/restore-the-gallery-review-lists-from-a-backup.md) | new |
| CMP intensity per cell | [Export molecular (CMP) channel intensities per cell](../how-to/export-cmp-channel-intensities-per-cell.md) | new |
| Convergence and divergence | [Measure convergence and divergence of a pathway](../how-to/measure-convergence-and-divergence-of-a-pathway.md) | new |
| Build a robustness table for convergence onto AII cells | [Build a robustness table for convergence onto AII cells](../how-to/build-a-robustness-table-for-convergence-onto-aii-cells.md) | new |
| Check rod bipolar terminal completeness before a rod pathway analysis | [Check rod bipolar terminal completeness before a rod pathway analysis](../how-to/check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md) | new |
| Compare where AII cells get bipolar input with where they couple | [Compare where AII cells get bipolar input with where they couple](../how-to/compare-where-aii-cells-get-bipolar-input-with-where-they-couple.md) | new |
| Rod bipolar to AII convergence and divergence per AII cell | [Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](../how-to/count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md) | new |
| Find where along the IPL depth AII–cone bipolar gap junctions sit | [Find where along the IPL depth AII–cone bipolar gap junctions sit](../how-to/find-where-along-the-ipl-depth-aii-cone-bipolar-gap-junctions-sit.md) | new |
| Divergence using the AII-only share of rod bipolar outputs | [Measure divergence with the AII-only share of rod bipolar outputs as the linking rule](../how-to/measure-divergence-with-the-aii-only-share-of-rod-bipolar-outputs-as-the-linking-rule.md) | new |
| Plot AII coupling density against tracing extent, per cell | [Plot AII coupling density against tracing extent, per cell](../how-to/plot-aii-coupling-density-against-tracing-extent-per-cell.md) | new |
| Test whether AII cells trade one coupling partner for another | [Test whether AII cells trade one coupling partner for another](../how-to/test-whether-aii-cells-trade-one-coupling-partner-for-another.md) | new |
| Rod bipolar share of AII inputs as the convergence linking rule | [Use the rod bipolar share of AII inputs as the linking rule for convergence](../how-to/use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md) | new |
| Evaluate a model before serving | [Evaluate a model and decide whether to serve it](../how-to/evaluate-a-model-and-decide-whether-to-serve-it.md) | new |
| Mirror and select a training set | [Mirror and select a training set on the WSL disk](../how-to/mirror-and-select-a-training-set-on-the-wsl-disk.md) | new; from Sam2Trainer scripts/WSL/wsl-training.README |
| Your first change to Viking | [Your first change to Viking](../tutorials/your-first-change-to-viking.md) | new |
| Your first change to Nornir | [Your first change to Nornir: from clone to a tested pipeline change](../tutorials/your-first-change-to-nornir.md) | new |
| How Nornir, Viking and Sam2Trainer fit together | [How Nornir, Viking and Sam2Trainer fit together](../explanation/how-nornir-viking-and-sam2trainer-fit-together.md) | new |
| Recognise organelles | [Recognise organelles in the tissue](../explanation/recognise-organelles.md) | new |
| Recognise a soma's nucleus and organelles | [Recognise a soma's nucleus and organelles](../how-to/recognise-a-somas-nucleus-and-organelles.md) | new |
| Tell a cistern contact from a conventional synapse across sections | [Tell a cistern contact from a conventional synapse across sections](../how-to/tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md) | new |
| Coated vesicle or endosome versus synaptic vesicle | [Tell a coated vesicle or endosome from a synaptic vesicle near the membrane](../how-to/tell-a-coated-vesicle-or-endosome-from-a-synaptic-vesicle-near-the-membrane.md) | new |
| Dense-core vesicle or multivesicular body versus vesicle cluster | [Tell a dense-core vesicle or multivesicular body from a vesicle cluster at a release site](../how-to/tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md) | new |
| Tell a fold's crease from a membrane | [Tell a fold's crease from a membrane](../how-to/tell-a-folds-crease-from-a-membrane.md) | new |
| Tell a knife mark or chatter from a membrane | [Tell a knife mark or chatter from a membrane](../how-to/tell-a-knife-mark-or-chatter-from-a-membrane.md) | new |
| Tell a stain-precipitate speck from a dense-core vesicle or glycogen | [Tell a stain-precipitate speck from a dense-core vesicle or glycogen](../how-to/tell-a-stain-precipitate-speck-from-a-dense-core-vesicle-or-glycogen.md) | new |
| Tell an annular gap junction from a gap junction at the membrane | [Tell an annular gap junction from a gap junction at the membrane](../how-to/tell-an-annular-gap-junction-from-a-gap-junction-at-the-membrane.md) | new |
| Hide and show structure types | [Hide and show structure types](../how-to/hide-and-show-structure-types.md) | new |
| Operate the training container and the galleries | [Operate the training container and the galleries](../how-to/operate-the-training-container-and-the-galleries.md) | new; from Sam2Trainer README "Run / Dev Container" and "Gallery hostnames" |
| Watch a training run's health | [Watch a training run's health](../how-to/watch-a-training-runs-health.md) | new |
| Check a restored registration reached the server | [Check that a restored registration reached the server](../how-to/check-that-a-restored-registration-reached-the-server.md) | new |
| How a volume's UserSettings.xml is served | [How a volume's UserSettings.xml is served and updated](../explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md) | new |
| Preview a WPF dialog offscreen | [Preview a WPF dialog or help control without starting Viking](../how-to/preview-a-wpf-dialog-or-help-control-without-starting-viking.md) | new |
| Section-correction service messages | [Section-correction service messages](../reference/section-correction-service-messages.md) | new |
| Run training and serving on one GPU | [Run training and serving on one GPU safely](../how-to/run-training-and-serving-on-one-gpu.md) | new; pause and resume not run |
| Place a structure type that has no key | [Place a structure type that has no key](../how-to/place-a-structure-type-that-has-no-key.md) | new |
| Organelles and markers | [Mark organelles and markers](../how-to/mark-organelles-and-markers.md) | new; several conventions wait on the lab lead |
| VikingAU commands and options | [VikingAU commands and options](../reference/vikingau-commands-and-options.md) | new |
| Add a Viking user setting | [Add a Viking user setting or preference end to end](../how-to/add-a-viking-user-setting-or-preference.md) | new |
| Write a Viking client unit test | [Write a Viking client unit test](../how-to/write-a-viking-client-unit-test.md) | new |
| Size a new compute host | [Size a new compute host](../how-to/size-a-new-compute-host.md) | new; some figures not measured |
| Add a new host to the deployment | [Add a new host to the deployment](../how-to/add-a-new-host-to-the-deployment.md) | new |
| Find containers a host runs outside its stacks | [Find containers a host runs outside its stacks](../how-to/find-containers-a-host-runs-outside-its-stacks.md) | new |
| Rebuild the web host on new hardware | [Rebuild the web host on new hardware](../how-to/rebuild-the-web-host-on-new-hardware.md) | new |
| Recreate one container after its bind-mounted script or setting changed | [Recreate one container after its bind-mounted script or setting changed](../how-to/recreate-one-container-after-its-bind-mounted-file-or-setting-changed.md) | new |
| Replace a failed compute host | [Replace a failed compute host](../how-to/replace-a-failed-compute-host.md) | new |
| Segmentation server error messages | [Segmentation server error messages](../reference/segmentation-server-error-messages.md) | new |
| Ribbon material that is not a synapse | [Mark ribbon material that is not a synapse](../how-to/mark-ribbon-clusters-and-loops.md) | new |
| Empty the correction service's cache | [Empty the section-correction service's transform cache](../how-to/empty-the-section-correction-services-transform-cache.md) | new; untested |
| Tell users about a change | [Tell users about a change](../how-to/tell-users-about-a-change.md) | new |
| Capacity of the services | [Capacity of the services](../reference/capacity-of-the-services.md) | new; database size on disk not measured |
| Where two classes contact in the IPL | [Find where two classes contact each other in the IPL](../how-to/find-where-two-classes-contact-each-other-in-the-ipl.md) | new; script media/scripts/class_contacts.py |
| Choose cells for a compartmental model | [Choose cells for a compartmental model](../how-to/choose-cells-for-a-compartmental-model.md) | new; script media/scripts/model_candidates.py |
| Cluster cells and test with partners | [Cluster cells by stratification and test the clusters with their partners](../tutorials/cluster-cells-by-stratification-and-test-with-partners.md) | new tutorial |
| Add a key or help entry to a Viking command | [Add a key, mouse gesture or help entry to a Viking command](../how-to/add-a-key-or-help-entry-to-a-viking-command.md) | new |
| Viking client test projects | [Viking client test projects on each branch](../reference/viking-client-test-projects-on-each-branch.md) | new |
| Refresh positions headless | [Refresh volume positions headless with VikingAU](../how-to/refresh-volume-positions-headless-with-vikingau.md) | new; writing steps untested; RC1 (WCF) not supported yet |
| Re-run an analysis after the volume positions are refreshed | [Re-run an analysis after the volume positions are refreshed](../how-to/re-run-an-analysis-after-the-volume-positions-are-refreshed.md) | new |
| Preview what a volume-position refresh will change before it runs | [Preview what a volume-position refresh will change before it runs](../how-to/preview-what-a-volume-position-refresh-will-change-before-it-runs.md) | new |
| Roll back a SliceToVolume1 rebuild | [Roll back a SliceToVolume1 rebuild after positions were refreshed](../how-to/roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md) | new; server steps untested |
| Duplicate synapse halves | [Find and clean up duplicate synapse halves](../how-to/find-and-clean-up-duplicate-synapse-halves.md) | new |
| Synapses without a ribbon | [Choose the type of a synapse without a ribbon](../how-to/choose-the-type-of-a-synapse-without-a-ribbon.md) | new |
| Find the log line behind a failure | [Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md) | new |
| Correlate one slow export across Export, OData and the database by time | [Correlate one slow export across Export, OData and the database by time](../how-to/correlate-one-slow-export-across-export-odata-and-the-database.md) | new |
| Find the slow stage of a build from its timing logs | [Find the slow stage of a build from its timing logs](../how-to/find-the-slow-stage-of-a-build-from-its-timing-logs.md) | new |
| Read a Nornir build log | [Read a Nornir build log](../how-to/read-a-nornir-build-log.md) | new |
| Read the Export service's log for one failed export | [Read the Export service's log for one failed export](../how-to/read-the-export-services-log-for-one-failed-export.md) | new |
| Read the gallery-router's and the galleries' logs | [Read the gallery-router's and the galleries' logs](../how-to/read-the-gallery-routers-and-the-galleries-logs.md) | new |
| Read the gRPC annotation service's log for one user report | [Read the gRPC annotation service's log for one user report](../how-to/read-the-grpc-annotation-services-log-for-one-user-report.md) | new |
| Read the IIS W3C log for one OData or Export request | [Read the IIS W3C log for one OData or Export request](../how-to/read-the-iis-w3c-log-for-one-odata-or-export-request.md) | new |
| Read the proxy's logs for one name | [Read the proxy's logs for one name](../how-to/read-the-proxys-logs-for-one-name.md) | new |
| Read the segmentation server's request log for one user report | [Read the segmentation server's request log for one user report](../how-to/read-the-segmentation-servers-request-log-for-one-user-report.md) | new |
| Tell a slow OData query from a slow script | [Tell a slow OData query from a slow script](../how-to/tell-a-slow-odata-query-from-a-slow-script.md) | new |
| Plan a maintenance window | [Plan a maintenance window](../how-to/plan-a-maintenance-window.md) | new; quiet-hours count tested on a sample log only |
| Port a Net4.8 client fix to dev | [Port a Net4.8 client fix to dev](../how-to/port-a-net48-client-fix-to-dev.md) | new |
| Viking repository checks in the client tests | [Viking repository checks in the client tests](../reference/viking-repository-checks-in-the-client-tests.md) | new |
| Trace a dyad or triad | [Trace a dyad or triad](../how-to/trace-a-dyad-or-triad.md) | new |
| Fix a synapse half on the wrong cell or type | [Fix a synapse half on the wrong cell or of the wrong type](../how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md) | new |
| Mark contacts that carry no signal | [Mark contacts that carry no signal](../how-to/mark-contacts-that-carry-no-signal.md) | new |
| Viking's architecture tests | [Viking's architecture tests](../reference/vikings-architecture-tests.md) | new |
| The Viking user changelog | [The Viking user changelog](../reference/the-viking-user-changelog.md) | new |
| Check positions are in one frame | [Check that an annotated volume's positions are all in one frame](../how-to/check-that-an-annotated-volumes-positions-are-in-one-frame.md) | new; script media/scripts/volume_frame_check.py |
| Check a cell's volume positions are current before an analysis | [Check a cell's volume positions are current before an analysis](../how-to/check-a-cells-volume-positions-are-current-before-an-analysis.md) | new |
| Rebuild SliceToVolume1 on an annotated volume | [Rebuild SliceToVolume1 on an annotated volume](../how-to/rebuild-slicetovolume1-on-an-annotated-volume.md) | new |
| Remove a correction set | [Remove a correction set no context uses](../how-to/remove-a-correction-set-no-context-uses.md) | new; removal steps untested |
| Switch a volume's default transform | [Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md) | new; server steps untested |
| Release a Viking client build | [Release a Viking client build](../how-to/release-a-viking-client-build.md) | new; read from scripts, not run |
| Write a decision record | [Write a decision record](../how-to/write-a-decision-record.md) | new; records stay in each repo |
| Shared C# libraries across dev and Net4.8 | [Shared C# libraries across dev and Net4.8](../explanation/shared-csharp-libraries-across-dev-and-net48.md) | new |
| Review-site questions | [Answer review questions](../how-to/answer-review-questions.md) | new |
| Check, restart and restore the review site | [Check, restart and restore the review site](../how-to/check-restart-and-restore-the-review-site.md) | new |
| Entry pages by role | [Start here](../start/index.md) | new |
| Alignment theory | [Alignment theory](../explanation/alignment-theory.md) | Nornir `overview_alignment_theory.rst` (Translate report and manual offsets: [Fix tile placement with manual offsets](../how-to/fix-tile-placement-with-manual-offsets.md)) |
| Export annotations (CSV, OData, network and morphology formats) | [Export annotations](../how-to/export-annotations.md) | new (Viking `export/` reference stays pulled) |
| Structure types and allowed links | [Structure types and links](structure-types-and-links.md) | new |
| What each structure type looks like in the tissue (RC1 gallery) | [Recognise structures in the tissue](../explanation/recognise-structures.md) | new |
| Viking error messages | [Viking error messages](viking-error-messages.md) | new |
| Set up the server hosts | [Set up the server hosts](../how-to/set-up-server-hosts.md) | Nornir `deployment/index.rst` ("Zero to running") |
| Host layout | [Host layout](host-layout.md) | Nornir `deployment/host_layout.rst` |
| `stack.ps1` commands | [stack.ps1 commands](stack-commands.md) | Nornir `deployment/stacks_and_commands.rst` |
| stack.ps1 health line | [Read a stack's health line in stack.ps1 status and up](../how-to/read-a-stacks-health-line-in-stack-ps1-status.md) | new |
| Docker health checks | [What a Docker health check tells you](../explanation/what-a-docker-health-check-tells-you.md) | new |
| stack.ps1 -Target SSH failures | [Read stack.ps1 -Target SSH failures](../how-to/read-stack-ps1-target-ssh-failures.md) | new |
| How stack.ps1 builds a stack's compose command | [How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md) | new |
| Add or remove an operator's SSH key on every host | [Add or remove an operator's SSH key on every host](../how-to/add-or-remove-an-operators-ssh-key-on-every-host.md) | new |
| Check that every operator machine's targets file agrees with the hosts | [Check that every operator machine's targets file agrees with the hosts](../how-to/check-that-every-operator-machines-targets-file-agrees-with-the-hosts.md) | new |
| Check what `stack.ps1 <stack> up` would change on a host | [Check what `stack.ps1 <stack> up` would change on a host](../how-to/check-what-stack-ps1-up-would-change-on-a-host.md) | new |
| Find where a stack's setting or secret is set | [Find where a stack's setting or secret is set](../how-to/find-where-a-stacks-setting-or-secret-is-set.md) | new |
| Hand a host over to another operator | [Hand a host over to another operator](../how-to/hand-a-host-over-to-another-operator.md) | new |
| Move a gRPC service stack to another host | [Move a gRPC service stack to another host](../how-to/move-a-grpc-service-stack-to-another-host.md) | new |
| Read `stack.ps1 doctor` output line by line | [Read `stack.ps1 doctor` output line by line](../how-to/read-stack-doctor-output-line-by-line.md) | new |
| Read `stack.ps1` config and up refusals | [Read `stack.ps1` config and up refusals](../how-to/read-stack-ps1-config-and-up-refusals.md) | new |
| Rehearse a stack change on a scratch layout | [Rehearse a stack change on a scratch layout](../how-to/rehearse-a-stack-change-on-a-scratch-layout.md) | new |
| Rehearse an operator machine's first deploy against one host | [Rehearse an operator machine's first deploy against one host](../how-to/rehearse-an-operator-machines-first-deploy-against-one-host.md) | new |
| Retire a stack from a host | [Retire a stack from a host](../how-to/retire-a-stack-from-a-host.md) | new |
| Set up a new operator machine | [Set up a new operator machine](../how-to/set-up-a-new-operator-machine.md) | new |
| Set up the operator machine's targets file | [Set up the operator machine's targets file](../how-to/set-up-the-operator-machines-targets-file.md) | new |
| Take over a host from another operator | [Take over a host from another operator](../how-to/take-over-a-host-from-another-operator.md) | new |
| Turn a compose profile on or off safely | [Turn a compose profile on or off safely](../how-to/turn-a-compose-profile-on-or-off-safely.md) | new |
| Undo a bad run-env or host.env change on one stack | [Undo a bad run-env or host.env change on one stack](../how-to/undo-a-bad-run-env-or-host-env-change-on-one-stack.md) | new |
| Deploy and update stacks | [Deploy and update stacks](../how-to/deploy-and-update-stacks.md) | Nornir `deployment/stacks_and_commands.rst` |
| Build appliance (`nornir-build`) | [Run the build appliance](../how-to/run-the-build-appliance.md) | Nornir `deployment/nornir_build_appliance.rst` |
| Programmer shell (`nornir-dev`) | [Start the Nornir programmer shell](../how-to/nornir-programmer-shell.md) | Nornir `deployment/nornir_dev_and_worker.rst` |
| Cursor worker (`nornir-cursor-worker`) | [Run the Cursor worker](../how-to/run-the-cursor-worker.md) | Nornir `deployment/nornir_dev_and_worker.rst` |
| Build dashboard (`nornir-dashboard`) | [Watch builds on the dashboard](../how-to/watch-builds-on-the-dashboard.md) | Nornir `deployment/dashboard.rst` |
| Server host troubleshooting | [Troubleshoot the server hosts](../how-to/troubleshoot-server-hosts.md) | Nornir `deployment/troubleshooting.rst` |
| Migrating from the old Docker layout | [Migrate from the old Docker layout](../how-to/migrate-from-the-old-docker-layout.md) | Nornir `deployment/migrating_from_old_layout.rst` |
| Nornir overview | [Nornir](../explanation/nornir.md) | Nornir `overview.rst` |
| Viking overview (what it is for, ideas, client/server split) | [Viking: how annotators trace circuits](../explanation/viking.md) | new (Viking `index.rst` keeps its welcome text) |
| Nornir concepts (volume folder structure, glossary) | [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md), [Glossary](glossary.md) | Nornir `concepts.rst` |
| Getting started with Nornir | [Get started with Nornir](../how-to/get-started-with-nornir.md) | Nornir `start.rst` |
| Build a volume | [Build a volume](../how-to/build-a-volume.md) | Nornir `guides/build_volume.rst` |
| TEM scripts (how to run them) | [Run the TEM scripts](../how-to/run-the-tem-scripts.md) | Nornir `guides/tem_scripts.rst` (stage flags and file formats stay there as reference) |
| Use Pyre (stos editor) | [Correct a registration in Pyre](../how-to/correct-a-registration-in-pyre.md) | Nornir `guides/pyre_use.rst` |
| Review a group's pairs in Pyre | [Review every pair of a group in Pyre](../how-to/review-every-pair-of-a-group-in-pyre.md) | new |
