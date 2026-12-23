---
page-kind: landing
---

# Start here: developer

Start here if you build, test, change or release Nornir, Viking, the servers or this site, as a person or as an AI
agent working in the repositories.

## Read these first

1. [Architecture](../explanation/architecture/index.md): the systems and how they connect.
2. [Build and test the tools from source](https://github.com/jamesra/Viking/blob/dev/guides/how-to/build-and-test-from-source.md): clone each repository on its branch, build and test.
3. [Your first change to Viking: from clone to a tested fix](https://github.com/jamesra/Viking/blob/dev/guides/tutorials/your-first-change-to-viking.md): change, test and revert one help line.
4. [Your first change to Nornir: from clone to a tested pipeline change](https://github.com/jamesra/nornir/blob/dev/guides/tutorials/your-first-change-to-nornir.md): a pipeline help change and its tests, reverted.

## Build and test

### Nornir

- [Start the Nornir programmer shell](https://github.com/jamesra/nornir/blob/dev/guides/how-to/nornir-programmer-shell.md): a Linux container with your checkout, test data and a GPU.
- [Run the Nornir test suites](https://github.com/jamesra/nornir/blob/dev/guides/how-to/run-the-nornir-test-suites.md): markers, test data, the CI list, reading a failure.
- [Write a Nornir test](https://github.com/jamesra/nornir/blob/dev/guides/how-to/write-a-nornir-test.md): base classes, inputs, markers, proving it fails, the CI list.
- [Add a file to the Nornir test corpus](https://github.com/jamesra/nornir/blob/dev/guides/how-to/add-a-file-to-the-nornir-test-corpus.md): small inputs, every copy and the CI pack.
- [Debug and profile Nornir Python in the programmer shell](https://github.com/jamesra/nornir/blob/dev/guides/how-to/debug-and-profile-nornir-python.md): pdb, debugpy, py-spy and gdb.
- [Profile and debug GPU (CuPy) stages](https://github.com/jamesra/nornir/blob/dev/guides/how-to/profile-and-debug-gpu-stages.md): which backend ran, out-of-memory, CPU/GPU parity.
- [Read a Nornir build log](../how-to/read-a-nornir-build-log.md): where the logs are, what the lines mean, finding a crash.

### Viking

- [Viking client test projects on each branch](https://github.com/jamesra/Viking/blob/dev/guides/reference/viking-client-test-projects-on-each-branch.md): target frameworks, categories and filters.
- [Write a Viking client unit test](https://github.com/jamesra/Viking/blob/dev/guides/how-to/write-a-viking-client-unit-test.md): shared statics, temp folders, fakes, categories.
- [Viking repository checks in the client tests](https://github.com/jamesra/Viking/blob/dev/guides/reference/viking-repository-checks-in-the-client-tests.md): what HelpCoverageTests, UserSettingsSchemaTests and the default tests enforce.
- [Viking's architecture tests](https://github.com/jamesra/Viking/blob/dev/guides/reference/vikings-architecture-tests.md): which projects may reference which, and how a rule changes.
- [Debug the Viking client](https://github.com/jamesra/Viking/blob/Net4.8/guides/how-to/debug-the-viking-client.md): the debugger, trace output and logs, attach.
- [Preview a WPF dialog or help control without starting Viking](https://github.com/jamesra/Viking/blob/dev/guides/how-to/preview-a-wpf-dialog-or-help-control-without-starting-viking.md): render Viking.UI.WPF to a PNG.

## Make a change

- [Write a Nornir pipeline stage](https://github.com/jamesra/nornir/blob/dev/guides/how-to/write-a-nornir-pipeline-stage.md): add a step to the pipeline.
- [Add a key, mouse gesture or help entry to a Viking command](https://github.com/jamesra/Viking/blob/Net4.8/guides/how-to/add-a-key-or-help-entry-to-a-viking-command.md): one table for the key and its help line.
- [Add a Viking user setting or preference end to end](https://github.com/jamesra/Viking/blob/Net4.8/guides/how-to/add-a-viking-user-setting-or-preference.md): one default for install, Reset and the tests.
- [Debug the Identity server and management site locally](https://github.com/jamesra/Viking/blob/dev/guides/how-to/debug-the-identity-server-locally.md): run it under a debugger.
- [Add an EF Core migration to Identity and test it locally](https://github.com/jamesra/Viking/blob/dev/guides/how-to/add-an-identity-migration.md): change its database schema.
- [Upgrade Duende IdentityServer and migrate the grants database](https://github.com/jamesra/Viking/blob/dev/guides/how-to/upgrade-duende-identityserver.md): move to a new IdentityServer release.
- [Write a decision record](https://github.com/jamesra/Viking/blob/dev/guides/how-to/write-a-decision-record.md): record why a choice was made, in the repository it is about.
- [Viking server decision records](https://github.com/jamesra/Viking/blob/dev/Documentation/source/decisions/index.md): the choices already recorded for the Viking servers.

## Run the servers locally

- [Run the servers locally for development](https://github.com/jamesra/Viking/blob/dev/guides/how-to/run-the-servers-locally.md): a local stack to test against.
- [Run client code against the local test stack](https://github.com/jamesra/Viking/blob/dev/guides/how-to/run-client-code-against-the-local-test-stack.md): point a gRPC client (`dev`) at your local servers.
- [Run the WCF annotation server against a local SQL Server](https://github.com/jamesra/Viking/blob/Net4.8/guides/how-to/run-the-wcf-annotation-server-locally.md): a Debug build in IIS Express on the test database.
- [Debug the IIS services (Export, OData, WCF)](https://github.com/jamesra/Viking/blob/dev/guides/how-to/debug-the-iis-services.md): run and debug the export and OData services.
- [Query annotations with OData](../how-to/query-annotations-with-odata.md): ready-made queries for the questions scientists ask most.

## Change code across repositories

- [Make a change that spans repositories](https://github.com/jamesra/Viking/blob/dev/guides/how-to/make-a-cross-repo-change.md): protos, database schema, OData, client mirror.
- [Add a gRPC call end to end](https://github.com/jamesra/Viking/blob/dev/guides/how-to/add-a-grpc-call.md): proto, server and client.
- [Add a structure type or an annotation field](https://github.com/jamesra/Viking/blob/dev/guides/how-to/add-a-structure-type-or-annotation-field.md): every place a new type or field must go.
- [Ship a Nornir change across submodules](https://github.com/jamesra/nornir/blob/dev/guides/how-to/ship-a-nornir-change-across-submodules.md): commit order, pointer bump, push order, which CI runs where.
- [Update a Nornir checkout to the latest pushed submodule tips](https://github.com/jamesra/nornir/blob/dev/guides/how-to/update-a-nornir-checkout-to-the-latest-submodule-tips.md): update-submodules.ps1 without merging local work.
- [Find lost work across Nornir's submodules](https://github.com/jamesra/nornir/blob/dev/guides/how-to/find-lost-work-across-nornir-submodules.md): unpushed commits, detached HEADs, stashes and worktrees.
- [Get commits out of a Nornir dev container](https://github.com/jamesra/nornir/blob/dev/guides/how-to/get-commits-out-of-a-nornir-dev-container.md): push from Windows; bundles from a clone volume.
- [Run the Cursor worker](https://github.com/jamesra/nornir/blob/dev/guides/how-to/run-the-cursor-worker.md): Cursor's self-hosted cloud agent for Nornir.
- [Shared C# libraries across `dev` and `Net4.8`](https://github.com/jamesra/Viking/blob/dev/guides/explanation/shared-csharp-libraries-across-dev-and-net48.md): why Geometry and VolumeModel exist twice.
- [Port a `Net4.8` client fix to `dev`](https://github.com/jamesra/Viking/blob/dev/guides/how-to/port-a-net48-client-fix-to-dev.md): copy a fix as a new commit; what stays per branch.

## Release

- [From a commit to a running service](https://github.com/jamesra/Viking/blob/dev/guides/explanation/from-a-commit-to-a-running-service.md): what carries each kind of change to users, and what CI does.
- [Bump a Nornir package's version](https://github.com/jamesra/nornir/blob/dev/guides/how-to/bump-a-nornir-packages-version.md): pyproject, package-versions.yaml, the verify script.
- [Release Nornir images](https://github.com/jamesra/nornir/blob/dev/guides/how-to/release-nornir-images.md): VERSION, clean-clone build, publish, dev-cursor-base refresh.
- [The Viking user changelog](https://github.com/jamesra/Viking/blob/Net4.8/guides/reference/the-viking-user-changelog.md): what goes in VikingChangelog.md and what ChangelogTests checks.

## Document your change on this site

### Write and build pages

- [Add or change a page on this site](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/contribute-to-this-site.md): document what you changed.
- [What lives where](../reference/what-lives-where.md): which docs belong on this site and which stay in each repository.
- [Find the pages a code change affects](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/find-the-pages-a-code-change-affects.md): match your commit's files against every page's `sources:`.
- [Preview the site locally while you edit](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/preview-the-site-locally-while-you-edit.md): sphinx-autobuild, and the fresh build CI runs.
- [Write a Viking reference page that builds in both places](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/write-a-viking-reference-page-that-builds-in-both-places.md): folder, branch, links, images, both builds.
- [Fix a page pulled from the Viking repository that breaks the build](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/fix-a-page-pulled-from-the-viking-repository-that-breaks-the-build.md): map the warning to its branch and file.
- [Read and fix a check_examples.py failure](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/read-and-fix-a-check-examples-failure.md): each FAIL message, what it checked, and the fix.
- [Read a failed site CI run](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/read-a-failed-site-ci-run.md): the failed step of the `site` workflow, cancelled runs, re-run.
- [Fix a linkcheck failure](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/fix-a-linkcheck-failure.md): broken, redirected or 403, and when `linkcheck_ignore` is justified.

### Figures, diagrams and movies

- [Add or replace a scripted figure on this site](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/add-or-replace-a-scripted-figure-on-this-site.md): the script, its GitHub Release asset and `media/manifest.json`.
- [Add or change a diagram and check it at every width](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/add-or-change-a-diagram-and-check-it-at-every-width.md): the Mermaid block, accTitle, label size, screenshots.
- [Add captions and a still image to a movie on this site](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/add-captions-and-a-still-image-to-a-movie-on-this-site.md): WebM and MP4, WebVTT captions, the still, the text version.
- [Write alt text and a text version for a tissue figure](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/write-alt-text-and-a-text-version-for-a-tissue-figure.md): volume, section, scale and what is marked.
- [Write a text version for a plot](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/write-a-text-version-for-a-plot.md): a table built from the figure script's CSV.

### Accessibility and screen sizes

- [Check a figure for colour-blind readers](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/check-a-figure-for-colour-blind-readers.md): simulate deuteranopia, protanopia and tritanopia.
- [Check a Viking or Pyre screenshot for colour-blind readers](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/check-a-viking-or-pyre-screenshot-for-colour-blind-readers.md): report failures to the tool's owner.
- [Check contrast the accessibility check cannot measure](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/check-contrast-the-accessibility-check-cannot-measure.md): text over images, transparent colours, both schemes.
- [Run the site's accessibility check and read its output](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/run-the-sites-accessibility-check-and-read-its-output.md): what each pa11y error means and the fix.
- [Check a page with the keyboard and a screen reader](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/check-a-page-with-the-keyboard-and-a-screen-reader.md): focus order, skip link, diagrams, movies and tables.
- [Check a page at phone and iPad width](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/check-a-page-at-phone-and-ipad-width.md): screenshots at five widths and an overflow check.

## Reference and background

### How the systems fit together

- [From tissue to circuit](../explanation/tissue-to-circuit.md): the scientific goal your changes serve.
- [How Nornir, Viking and Sam2Trainer fit together for a developer](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-nornir-viking-and-sam2trainer-fit-together.md): the files and services the repositories hand each other.
- [Nornir](../explanation/nornir.md): the packages.
- [What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md): the processing pipeline.
- [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md): the on-disk shape your code reads.
- [Transform files across the repositories](https://github.com/jamesra/nornir/blob/dev/guides/explanation/transform-files-across-the-repositories.md): who writes and who reads .mosaic, .stos and VikingXML.
- [Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md): which {term}`StosGroup` each program reads.

### Annotations and servers

- [How annotations are stored](../explanation/annotation-data-model.md): what the records in an annotation database mean.
- [Annotation records](../reference/annotation-records.md): the database shape your code reads.
- [How a volume's UserSettings.xml is served and updated](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md): where hotkeys come from and what a server edit does.
- [Set up accounts and tokens](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/accounts-and-tokens.md): the service accounts, secrets and tokens.

### Look-up pages

- [Glossary](../reference/glossary.md): terms used across the site.
- [Example volumes](../reference/example-volumes.md): the volumes examples may use.
- [Nornir code reference](https://nornir.github.io/): pipelines, packages and settings.
- [Viking reference](../reference/viking/index.md): written in the Viking repository and copied here at each build.
