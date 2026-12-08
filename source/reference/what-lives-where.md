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
| Connect to a volume | [Connect to a volume](../how-to/connect-to-a-volume.md) | new |
| Find a cell by its number | [Find a cell](../how-to/find-a-cell.md) | new |
| First Viking session (tutorial: RC1, cell 180) | [First Viking session](../tutorials/first-viking-session.md) | new |
| Install Viking | [Install Viking](../how-to/install-viking.md) | Viking `index.rst` ("Viking Client Installation") |
| Share a location (positions, location numbers, bookmarks, `viking://` links) | [Share a location](../how-to/share-a-location.md) | new |
| Annotation data model (structures, locations, links) | [Annotation data model](../explanation/annotation-data-model.md) | new |
| Annotation record fields (structures, locations, links, types, sizes) | [Annotation records](annotation-records.md) | new (split from the annotation data model) |
| View the CMP molecular channels | [View molecular channels](../how-to/view-molecular-channels.md) | new |
| Make figures from a volume (Capture Screen, Export Frames, Export Tiles, scale, citing) | [Make figures from a volume](../how-to/capture-images-and-frames.md) | new |
| Analyse a cell's network (tutorial) | [Analyse a cell's network](../tutorials/analyze-a-cell-network.md) | new |
| Pen Mode and segmentation | [Draw outlines](../how-to/draw-outlines-pen-and-segmentation.md) | new |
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
| Nornir build log messages | [Nornir build messages](../reference/nornir-build-messages.md) | new |
| Daily service checks, log locations | [Check the services each day](../how-to/check-the-services-each-day.md) | new |
| Segmentation models: add, swap, caches, GPU | [Operate the segmentation server](../how-to/operate-the-segmentation-server.md) | new; reference stays in the Viking deployment pages |
| Working alongside other annotators: status tags, Last Editor, Review-only actions | [Work alongside other annotators](../how-to/work-alongside-other-annotators.md) | new |
| Choosing a segmentation service and model | [Choose a segmentation service](../how-to/choose-a-segmentation-service.md) | new |
| Annotation conventions (placement, linking) | [Annotation conventions](../explanation/annotation-conventions.md) | new; from the 2014 Marshak-lab guide and code defaults |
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
| Disk space on a host | [Free disk space on a host](../how-to/free-disk-space-on-a-host.md) | new |
| Re-running a build after a change | [Re-run a build after a change](../how-to/re-run-a-build-after-a-change.md) | new |
| Nornir locks and `-no-delete` | [Locks and no-delete](nornir-locks-and-no-delete.md) | new |
| Training set from another lab's volume (remote VikingXML) | [Export from another lab's volume](../how-to/export-a-training-set-from-another-labs-volume.md) | new |
| Client code against the local test stack | [Run client code against the local test stack](../how-to/run-client-code-against-the-local-test-stack.md) | new |
| Adding a gRPC call end to end | [Add a gRPC call](../how-to/add-a-grpc-call.md) | new; Viking `developerdocs/grpc` stays the reference |
| Debugging the IIS services (OData, Export, WCF) | [Debug the IIS services](../how-to/debug-the-iis-services.md) | new |
| Cell depth in the retina (IPL stratification) | [Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md) | new |
| Partner classes of a cell class | [Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md) | new |
| How far to trust labels | [Which labels to trust](../explanation/which-labels-to-trust.md) | new |
| Reviewing a finished cell | [Review a finished cell](../how-to/review-a-finished-cell.md) | new |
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
| Pen tablet set-up | [Set up a pen tablet](../how-to/set-up-a-pen-tablet.md) | new |
| EF Core migrations for Identity | [Add an Identity migration](../how-to/add-an-identity-migration.md) | new; supersedes the migration sections of Viking `Servers/Identity.DataContext/README.md` |
| Running the WCF annotation server locally | [Run the WCF annotation server locally](../how-to/run-the-wcf-annotation-server-locally.md) | new |
| Identity certificate renewal | [Renew the Identity certificate](../how-to/renew-the-identity-certificate.md) | new |
| Restoring one volume's annotation database | [Restore a volume's annotation database](../how-to/restore-a-volume-annotation-database.md) | new; untested on a real backup |
| Whole-volume metadata backup and rollback | [Back up and roll back a volume](../how-to/back-up-and-roll-back-a-volume.md) | new |
| Reading the mosaic report | [Read the mosaic report](../how-to/read-the-mosaic-report.md) | new |
| Code histograms for older crushed volumes | [Compute code histograms](../how-to/compute-code-histograms-for-older-crushed-volumes.md) | new |
| Synapse size and position across a class | [Measure synapse size and position](../how-to/measure-synapse-size-and-position.md) | new |
| Class-by-class connectivity matrix | [Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md) | new |
| Viewer and Annotation Preferences | [Preferences reference](viewer-and-annotation-preferences.md) | new; settings of the Viking-Net4.8 client, which has no reference site of its own |
| Reporting a bad section or registration | [Report a bad section](../how-to/report-a-bad-section.md) | new |
| Channels and contrast while tracing | [Change channels and contrast while tracing](../how-to/change-channels-and-contrast-while-tracing.md) | new |
| Viking mesh views (Section menu) | [Check a registration with the mesh views](../how-to/check-a-registration-with-the-mesh-views.md) | new |
| Review Changes feed | [Watch others' edits with the review feed](../how-to/watch-others-edits-with-the-review-feed.md) | new |
| Annotation history from change data capture | [Recover annotation history](../how-to/recover-annotation-history-from-change-data-capture.md) | new; untested on live data |
| Duende IdentityServer upgrades | [Upgrade Duende IdentityServer](../how-to/upgrade-duende-identityserver.md) | new |
| Cloudflare token and Let's Encrypt account | [Rotate the Cloudflare token and Let's Encrypt account](../how-to/rotate-the-cloudflare-token-and-lets-encrypt-account.md) | new |
| Translate report and manual offsets | [Fix tile placement with manual offsets](../how-to/fix-tile-placement-with-manual-offsets.md) | Nornir `guides/tem_scripts.rst` (link left) |
| Copy or move a volume | [Copy or move a volume](../how-to/copy-or-move-a-volume.md) | new |
| Find bad section pairs | [Find bad section pairs](../how-to/find-bad-section-pairs.md) | new |
| Section corrections (annotator view) | [Section corrections for annotators](../explanation/section-corrections-for-annotators.md) | new |
| Volume → Transform choices | [Choose the volume transform](../how-to/choose-the-volume-transform.md) | new |
| Duende licence key | [Set up and check the Duende licence key](../how-to/set-up-and-check-the-duende-licence-key.md) | new |
| Change-data-capture job and transaction log | [Watch the CDC job and transaction log](../how-to/watch-the-change-data-capture-job-and-transaction-log.md) | new; untested |
| Dev box certificates to viking-certs | [Move a dev box service to viking-certs](../how-to/move-a-dev-box-service-to-viking-certs.md) | new; untested |
| Registered vs corrected positions in exports | [Corrected positions in exports](../explanation/corrected-positions-in-exports.md) | new |
| Viking image cache | [Clear Viking's image cache](../how-to/clear-vikings-image-cache.md) | new |
| Per-section mosaic, channels, references and contrast | [Make one section look different](../how-to/make-one-section-look-different.md) | new |
| Synapse density along a cell | [Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md) | new; script `media/scripts/synapse_density.py` |
| Reciprocal and serial motifs | [Find reciprocal and serial motifs](../how-to/find-reciprocal-and-serial-motifs.md) | new; script `media/scripts/motifs.py` |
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
| Dendritic field coverage and tiling | [Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md) | new; script `media/scripts/field_coverage.py` |
| Network export fields (JSON, GraphML, TLP, DOT) | [Network export fields](network-export-fields.md) | new |
| Move Viking to a new computer | [Move Viking to a new computer](../how-to/move-viking-to-a-new-computer.md) | new |
| Render a cell in 3D | [Render a cell in 3D](../how-to/render-a-cell-in-3d.md) | new; script `media/scripts/render_cell_3d.py` |
| IIS certificate install and renewal | [Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md) | new; changing steps untested |
| Deploy the IIS services, roll back, what -Action Export deletes | [Deploy the IIS services and roll back](../how-to/deploy-the-iis-services-and-roll-back.md) | new; share-writing steps untested |
| Common tracing mistakes, link-direction check | [Find and fix common tracing mistakes](../how-to/find-and-fix-common-tracing-mistakes.md) | new |
| Split or merge a cell | [Split or merge a cell](../how-to/split-or-merge-a-cell.md) | new |
| Trial slice-to-volume compared in Viking | [Build a trial slice-to-volume and compare it in Viking](../how-to/build-a-trial-slice-to-volume-and-compare-it-in-viking.md) | new |
| nornir-build utility commands (list, report, repair) | [nornir-build utility commands](nornir-build-utility-commands.md) | new |
| IIS host health and cleanup | [Check the IIS host's health](../how-to/check-the-iis-host.md) | new; cleanup step untested |
| A volume's test (Debug) IIS applications | [Add or remove a volume's test IIS applications](../how-to/add-or-remove-a-volumes-test-iis-applications.md) | new; IIS-changing steps untested |
| Retire a volume's IIS applications and pools | [Retire a volume's IIS applications and pools](../how-to/retire-a-volumes-iis-applications-and-pools.md) | new; IIS-changing steps untested |
| Claim a cell, hand it on, take one over | [Pick a cell to trace and hand it on](../how-to/pick-a-cell-and-hand-it-on.md) | new |
| Branch points and tangential processes | [Trace across a branch point and a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md) | new; two clips |
| TEM script step names (-start-at, -stop-after) | [TEMImport, TEMBuild and TEMAlign step names](tem-script-step-names.md) | new |
| Warp-metric heat maps | [Read the stos warp-metric heat maps](../how-to/read-the-stos-warp-metric-heat-maps.md) | new; media 07k |
| Stratification profile of a cell or class | [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md) | new; media 07j |
| Match an unlabelled cell to a class | [Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md) | new |
| Bulk SWC export to navis or NEURON | [Export a class's skeletons to navis or NEURON](../how-to/export-a-class-of-skeletons-to-navis-or-neuron.md) | new; NEURON step untested on Windows |
| Change an IIS pool account's password | [Change an IIS pool account's password](../how-to/change-an-iis-pool-accounts-password.md) | new; changing steps untested |
| Who calls a volume's OData (IIS logs) | [Who calls a volume's OData](who-calls-a-volumes-odata.md) | new |
| Export Portal (static /Export page) | [Deploy and check the Export Portal](../how-to/deploy-and-check-the-export-portal.md) | new; deploy steps untested |
| Locked or expired service account | [A service account is locked or expired](../how-to/recover-a-locked-or-expired-service-account.md) | new; AD steps untested |
| Varicosities and rapidly narrowing processes | [Trace a varicosity and a rapidly narrowing process](../how-to/trace-a-varicosity-and-a-rapidly-narrowing-process.md) | new; two clips (07n) |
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
| Check your own cell before Done | [Check your own cell before you tag it Done](../how-to/check-your-own-cell-before-you-tag-it-done.md) | new |
| Annotations slow or missing in Viking | [Find why annotations load slowly or are missing](../how-to/find-why-annotations-load-slowly-or-are-missing-in-viking.md) | new |
| Fix or delete another annotator's annotation | [Move or delete an annotation another annotator made](../how-to/move-or-delete-an-annotation-another-annotator-made.md) | new |
| Undo an edit, recover a deleted annotation | [Undo an edit or get back a deleted annotation](../how-to/undo-an-edit-or-get-back-a-deleted-annotation.md) | new |
| GPU resets and lost CUDA contexts | [Find why the GPU reset and a segmentation server lost its CUDA context](../how-to/find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md) | new |
| Find lost work across Nornir submodules | [Find lost work across Nornir's submodules](../how-to/find-lost-work-across-nornir-submodules.md) | new; from nornir-commit-push Audit mode |
| Add or replace a scripted figure | [Add or replace a scripted figure on this site](../how-to/add-or-replace-a-scripted-figure-on-this-site.md) | new |
| Narrow the brute-force search | [Narrow the brute-force search with -AngleRange and -NoFlipCheck](../how-to/narrow-the-brute-force-search-with-anglerange-and-noflipcheck.md) | new |
| Add newly captured sections to a volume | [Add newly captured sections to a volume](../how-to/add-newly-captured-sections-to-a-volume.md) | new |
| Rebuild one section after replacing its tiles | [Rebuild one section after replacing its tiles](../how-to/rebuild-one-section-after-replacing-its-tiles.md) | new |
| Clock sync and skew | [Clock sync on the hosts and what a skewed clock breaks](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md) | new |
| Dev box console log rotation | [Rotate Docker console logs on the dev box](../how-to/rotate-docker-console-logs-on-the-dev-box.md) | new |
| Get commits out of a Nornir dev container | [Get commits out of a Nornir dev container](../how-to/get-commits-out-of-a-nornir-dev-container.md) | new |
| Colour-blind check for figures | [Check a figure for colour-blind readers](../how-to/check-a-figure-for-colour-blind-readers.md) | new |
| Soma volume (Cavalieri) | [Measure soma volume and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md) | new |
| Annotator agreement on soma circles | [Measure how consistently annotators draw soma circles](../how-to/measure-how-consistently-annotators-draw-soma-circles.md) | new |
| Sections a failed brute-force registration skipped | [Find the sections a failed brute-force registration skipped](../how-to/find-the-sections-a-failed-brute-force-registration-skipped.md) | new |
| Certificate for an nginx volume server | [Get and renew a certificate for an nginx volume server](../how-to/get-and-renew-a-certificate-for-an-nginx-volume-server.md) | new |
| Read health-check output | [Read health-check output and fix an unhealthy container](../how-to/read-health-check-output-and-fix-an-unhealthy-container.md) | new |
| WSL VM memory and swap on the dev box | [Size the dev box's WSL VM memory and swap](../how-to/size-the-dev-boxs-wsl-vm-memory-and-swap.md) | new |
| Swap and memory headroom on a compute host | [Swap and memory headroom on a Linux compute host](../explanation/swap-and-memory-headroom-on-a-linux-compute-host.md) | new |
| Memory on the GPU host | [Memory on the GPU host](../explanation/memory-on-the-gpu-host.md) | new |
| Out-of-memory kills after an incident | [Find and read out-of-memory kills after an incident](../how-to/find-and-read-out-of-memory-kills-after-an-incident.md) | new |
| Test SQL Server memory cap | [Check or change the test SQL Server's memory cap](../how-to/check-or-change-the-test-sql-servers-memory-cap.md) | new |
| Sections with the wrong pixel size | [Fix sections with the wrong pixel size](../how-to/fix-sections-with-the-wrong-pixel-size.md) | new |
| Brute force on GPU workers | [Run brute-force registration on GPU workers](../how-to/run-brute-force-registration-on-gpu-workers.md) | new; untested on GPU |
| Placing boundary markers (layer borders) | [Place boundary markers for a layer](../how-to/place-boundary-markers-for-a-layer.md) | new |
| Reading a volume's structure types, notes and keys | [Read a volume's structure types before you start](../how-to/read-a-volumes-structure-types-before-you-start.md) | new |
| Why a container restarted | [Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md) | new |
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
| Type a cell from all evidence | [Type an unlabelled cell from CMP, stratification and partners together](../tutorials/type-an-unlabelled-cell-from-cmp-stratification-and-partners.md) | new |
| Edge effects on per-cell counts | [Check for edge effects](../how-to/check-for-edge-effects-by-distance-from-the-volume-edge.md) | new |
| Dev box gRPC annotation services for RC1 and RC2 | [Operate the dev box's gRPC annotation services for RC1 and RC2](../how-to/operate-the-dev-boxs-grpc-annotation-services.md) | new |
| Add or change a name on the dev box's reverse proxy | [Add, change or remove a name on the dev box's reverse proxy safely](../how-to/add-change-or-remove-a-name-on-the-dev-boxs-reverse-proxy.md) | new |
| How About.xml works | [How About.xml works](../explanation/how-about-xml-works.md) | new |
| Re-publish one StosGroup | [Re-publish one StosGroup after hand edits](../how-to/re-publish-one-stosgroup-after-hand-edits.md) | new |
| Update Docker Desktop on the dev box | [Update Docker Desktop on the dev box safely](../how-to/update-docker-desktop-on-the-dev-box-safely.md) | new |
| Public names the dev box serves | [Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md) | new |
| What CreateVikingXML writes | [What CreateVikingXML writes and when it rewrites](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md) | new |
| Annotators' caches after a registration change | [Check that annotators' Viking caches match the server](../how-to/check-annotators-viking-caches-after-a-registration-change.md) | new |
| Recover the dev box after a restart | [Recover the dev box after a Docker Desktop or WSL restart](../how-to/recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md) | new |
| Free disk space on the dev box | [Free disk space on the dev box](../how-to/free-disk-space-on-the-dev-box.md) | new |
| Fix the training container's /storage4 mount | [Fix a broken /storage4 mount in the training container](../how-to/fix-a-broken-storage4-mount-in-the-training-container.md) | new; from Sam2Trainer docker/ |
| Check and compact the WSL virtual disk | [Check and compact the WSL virtual disk](../how-to/check-and-compact-the-wsl-virtual-disk.md) | new |
| Mount the NAS in WSL | [Mount the NAS in WSL for the training mirror](../how-to/mount-the-nas-in-wsl-for-the-training-mirror.md) | new; from Sam2Trainer scripts/WSL/wsl-training.README |
| Restore gallery review lists | [Restore the gallery review lists from a backup](../how-to/restore-the-gallery-review-lists-from-a-backup.md) | new |
| CMP intensity per cell | [Export molecular (CMP) channel intensities per cell](../how-to/export-cmp-channel-intensities-per-cell.md) | new |
| Convergence and divergence | [Measure convergence and divergence of a pathway](../how-to/measure-convergence-and-divergence-of-a-pathway.md) | new |
| Evaluate a model before serving | [Evaluate a model and decide whether to serve it](../how-to/evaluate-a-model-and-decide-whether-to-serve-it.md) | new |
| Mirror and select a training set | [Mirror and select a training set on the WSL disk](../how-to/mirror-and-select-a-training-set-on-the-wsl-disk.md) | new; from Sam2Trainer scripts/WSL/wsl-training.README |
| Your first change to Viking | [Your first change to Viking](../tutorials/your-first-change-to-viking.md) | new |
| How Nornir, Viking and Sam2Trainer fit together | [How Nornir, Viking and Sam2Trainer fit together](../explanation/how-nornir-viking-and-sam2trainer-fit-together.md) | new |
| Recognise organelles | [Recognise organelles in the tissue](../explanation/recognise-organelles.md) | new |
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
| Roll back a SliceToVolume1 rebuild | [Roll back a SliceToVolume1 rebuild after positions were refreshed](../how-to/roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md) | new; server steps untested |
| Duplicate synapse halves | [Find and clean up duplicate synapse halves](../how-to/find-and-clean-up-duplicate-synapse-halves.md) | new |
| Synapses without a ribbon | [Choose the type of a synapse without a ribbon](../how-to/choose-the-type-of-a-synapse-without-a-ribbon.md) | new |
| Find the log line behind a failure | [Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md) | new |
| Plan a maintenance window | [Plan a maintenance window](../how-to/plan-a-maintenance-window.md) | new; quiet-hours count tested on a sample log only |
| Port a Net4.8 client fix to dev | [Port a Net4.8 client fix to dev](../how-to/port-a-net48-client-fix-to-dev.md) | new |
| Viking repository checks in the client tests | [Viking repository checks in the client tests](../reference/viking-repository-checks-in-the-client-tests.md) | new |
| Trace a dyad or triad | [Trace a dyad or triad](../how-to/trace-a-dyad-or-triad.md) | new |
| Fix a synapse half on the wrong cell or type | [Fix a synapse half on the wrong cell or of the wrong type](../how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md) | new |
| Mark contacts that carry no signal | [Mark contacts that carry no signal](../how-to/mark-contacts-that-carry-no-signal.md) | new |
| Viking's architecture tests | [Viking's architecture tests](../reference/vikings-architecture-tests.md) | new |
| The Viking user changelog | [The Viking user changelog](../reference/the-viking-user-changelog.md) | new |
| Check positions are in one frame | [Check that an annotated volume's positions are all in one frame](../how-to/check-that-an-annotated-volumes-positions-are-in-one-frame.md) | new; script media/scripts/volume_frame_check.py |
| Rebuild SliceToVolume1 on an annotated volume | [Rebuild SliceToVolume1 on an annotated volume](../how-to/rebuild-slicetovolume1-on-an-annotated-volume.md) | new |
| Remove a correction set | [Remove a correction set no context uses](../how-to/remove-a-correction-set-no-context-uses.md) | new; removal steps untested |
| Switch a volume's default transform | [Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md) | new; server steps untested |
| Release a Viking client build | [Release a Viking client build](../how-to/release-a-viking-client-build.md) | new; read from scripts, not run |
| Write a decision record | [Write a decision record](../how-to/write-a-decision-record.md) | new; records stay in each repo |
| Shared C# libraries across dev and Net4.8 | [Shared C# libraries across dev and Net4.8](../explanation/shared-csharp-libraries-across-dev-and-net48.md) | new |
| Review-site questions | [Answer review questions](../how-to/answer-review-questions.md) | new |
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
| stack.ps1 -Target SSH failures | [Read stack.ps1 -Target SSH failures](../how-to/read-stack-ps1-target-ssh-failures.md) | new |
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
