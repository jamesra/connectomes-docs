---
page-kind: landing
---

# Start here: developer

For people who change Nornir, Viking or the servers, and for agents working in the repositories.

## First steps

1. [From tissue to circuit](../explanation/tissue-to-circuit.md): the scientific goal your changes serve.
2. [Architecture: context and containers](../explanation/architecture/index.md): the systems and how they connect.
3. [Build and test the tools from source](../how-to/build-and-test-from-source.md): clone each repository on its
   branch, build and test.
4. [Your first change to Viking](../tutorials/your-first-change-to-viking.md): clone, change, test and revert
   one help line.
5. [Your first change to Nornir](../tutorials/your-first-change-to-nornir.md): a pipeline help change, its tests
   in the programmer shell, reverted.
6. [Run the servers locally for development](../how-to/run-the-servers-locally.md): a local stack to test against.
7. [Make a change that spans repositories](../how-to/make-a-cross-repo-change.md): protos, database schema, OData,
   client mirror.
8. [From a commit to a running service](../explanation/from-a-commit-to-a-running-service.md): what carries each kind
   of change to users, and what CI does.
9. [Write a decision record](../how-to/write-a-decision-record.md): record why a choice was made, in the repository it
   is about.
10. [What lives where](../reference/what-lives-where.md): which docs belong on this site and which stay in each
   repository.
11. [Add or change a page on this site](../how-to/contribute-to-this-site.md): document what you changed.

## Understand the systems

- [Nornir](../explanation/nornir.md): the packages.
- [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md): the processing pipeline.
- [How a volume folder is organised](../explanation/nornir-volume-structure.md): the on-disk shape your code reads.
- [Annotation records](../reference/annotation-records.md): the database shape your code reads.
- [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md): where the IIS services
  run and how they get there.
- [Transform files across the repositories](../explanation/transform-files-across-the-repositories.md): who writes
  and who reads .mosaic, .stos and VikingXML.
- [How Nornir, Viking and Sam2Trainer fit together](../explanation/how-nornir-viking-and-sam2trainer-fit-together.md):
  the files and services the repositories hand each other.

## Work on Nornir

- [Nornir programmer shell](../how-to/nornir-programmer-shell.md): a Linux container with your checkout, test data and a
  GPU.
- [Get commits out of a Nornir dev container](../how-to/get-commits-out-of-a-nornir-dev-container.md): push from
  Windows; bundles from a clone volume.
- [The Cursor worker](../how-to/run-the-cursor-worker.md): Cursor's self-hosted cloud agent for Nornir.
- [Write a Nornir pipeline stage](../how-to/write-a-nornir-pipeline-stage.md): add a step to the pipeline.
- [Debug and profile Nornir Python](../how-to/debug-and-profile-nornir-python.md): pdb, debugpy, py-spy and gdb in
  the programmer shell.
- [Read a Nornir build log](../how-to/read-a-nornir-build-log.md): where the log files are, what the lines mean,
  and how to find a crash.
- [Run the Nornir test suites](../how-to/run-the-nornir-test-suites.md): markers, test data, the CI list, reading a failure.
- [Profile and debug GPU (CuPy) stages](../how-to/profile-and-debug-gpu-stages.md): which backend ran, out-of-memory, GPU
  memory logging, CPU/GPU parity.
- [Write a Nornir test](../how-to/write-a-nornir-test.md): base classes, inputs, markers, proving it fails, the CI list.
- [Release Nornir images](../how-to/release-nornir-images.md): VERSION, clean-clone build, publish, dev-cursor-base
  refresh.
- [Ship a Nornir change across submodules](../how-to/ship-a-nornir-change-across-submodules.md): commit order,
  pointer bump, push order, which CI runs where.
- [Add a file to the Nornir test corpus](../how-to/add-a-file-to-the-nornir-test-corpus.md): where test inputs live,
  keeping them small, updating every copy and the CI pack.
- [Bump a Nornir package's version](../how-to/bump-a-nornir-packages-version.md): pyproject, package-versions.yaml, the
  verify script.
- [Update a Nornir checkout to the latest submodule tips](../how-to/update-a-nornir-checkout-to-the-latest-submodule-tips.md):
  update-submodules.ps1 without merging local work.
- [Find lost work across Nornir's submodules](../how-to/find-lost-work-across-nornir-submodules.md): unpushed
  commits, detached HEADs, stashes, worktrees and unrecorded pointers, before you delete a clone.

## Change Viking and the servers

- [Add a structure type or an annotation field](../how-to/add-a-structure-type-or-annotation-field.md): every place
  a new type or field must go.
- [Add a gRPC call end to end](../how-to/add-a-grpc-call.md): proto, server and client.
- [Run client code against the local test stack](../how-to/run-client-code-against-the-local-test-stack.md): point
  a gRPC client (`dev`) at your local servers.
- [Run the WCF annotation server against a local SQL Server](../how-to/run-the-wcf-annotation-server-locally.md): a Debug build in
  IIS Express on the local test database.
- [Debug the IIS services](../how-to/debug-the-iis-services.md): run and debug the export and OData services.
- [Release a Viking client build](../how-to/release-a-viking-client-build.md): Viking Test first, then the signed
  release.
- [Shared C# libraries across dev and Net4.8](../explanation/shared-csharp-libraries-across-dev-and-net48.md): why
  Geometry and VolumeModel exist twice and how fixes are ported.
- [Viking's architecture tests](../reference/vikings-architecture-tests.md): which projects may reference which, and
  how a rule changes.
- [The Viking user changelog](../reference/the-viking-user-changelog.md): what goes in VikingChangelog.md and what
  ChangelogTests checks.
- [Port a Net4.8 client fix to dev](../how-to/port-a-net48-client-fix-to-dev.md): copy a fix as a new commit, what
  stays per branch.
- [Viking repository checks in the client tests](../reference/viking-repository-checks-in-the-client-tests.md): what
  HelpCoverageTests, UserSettingsSchemaTests and the preference-default tests enforce.
- [Add a key, mouse gesture or help entry to a Viking command](../how-to/add-a-key-or-help-entry-to-a-viking-command.md):
  one table for the key and its help line.
- [Viking client test projects on each branch](../reference/viking-client-test-projects-on-each-branch.md): target
  frameworks, categories and filters.
- [Add a Viking user setting or preference end to end](../how-to/add-a-viking-user-setting-or-preference.md): one
  default for install, Reset and the tests.
- [Write a Viking client unit test](../how-to/write-a-viking-client-unit-test.md): shared statics, temp folders, fakes,
  categories.
- [How a volume's UserSettings.xml is served and updated](../explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md):
  where hotkeys come from, when clients refresh, what a server edit does.
- [Preview a WPF dialog or help control without starting Viking](../how-to/preview-a-wpf-dialog-or-help-control-without-starting-viking.md):
  render Viking.UI.WPF to a PNG.
- [Debug the Viking client](../how-to/debug-the-viking-client.md): run under the debugger, trace output and logs,
  attach.

## Change the Identity server

- [Debug the Identity server locally](../how-to/debug-the-identity-server-locally.md): run it under a debugger.
- [Add an EF Core migration to Identity](../how-to/add-an-identity-migration.md): change its database schema.
- [Upgrade Duende IdentityServer](../how-to/upgrade-duende-identityserver.md): move to a new IdentityServer
  release.

## Look it up

- [Glossary](../reference/glossary.md): terms used across the site.
- [Example volumes](../reference/example-volumes.md): the volumes examples may use.
- [Ports and remote access](../reference/ports-and-remote-access.md): which service listens where.
- [Accounts and tokens](../how-to/accounts-and-tokens.md): the service accounts, secrets and tokens.
- [Nornir code reference](https://nornir.github.io/): pipelines, packages and settings.
- [Viking reference](../reference/viking/index.md): written in the Viking repository and copied here at each build.
- [Check a figure for colour-blind readers](../how-to/check-a-figure-for-colour-blind-readers.md): simulate
  deuteranopia, protanopia and tritanopia.
- [Check a Viking or Pyre screenshot for colour-blind readers](../how-to/check-a-viking-or-pyre-screenshot-for-colour-blind-readers.md):
  simulate a tool screenshot; report failures to the tool's owner.
- [Add captions and a still image to a movie on this site](../how-to/add-captions-and-a-still-image-to-a-movie-on-this-site.md):
  WebM and MP4, WebVTT captions, the still, the text version, and a check script.
- [Check contrast the accessibility check cannot measure](../how-to/check-contrast-the-accessibility-check-cannot-measure.md):
  text over images, transparent colours, both colour schemes, the theme colours.
- [Run the site's accessibility check](../how-to/run-the-sites-accessibility-check-and-read-its-output.md): what each
  pa11y error means and how to fix it.
- [Check a page with the keyboard and a screen reader](../how-to/check-a-page-with-the-keyboard-and-a-screen-reader.md):
  focus order, skip link, diagrams, movies and tables with NVDA or Narrator.
- [Write alt text and a text version for a tissue figure](../how-to/write-alt-text-and-a-text-version-for-a-tissue-figure.md):
  volume, section, scale and what is marked, and when the numbers go in a text version.
- [Check a page at phone and iPad width](../how-to/check-a-page-at-phone-and-ipad-width.md): screenshots at five
  widths, and a Console check for overflow, cut-off tables and menus.
- [Write a text version for a plot](../how-to/write-a-text-version-for-a-plot.md): a table of the plot's numbers,
  built from the figure script's CSV.
- [Read and fix a check_examples.py failure](../how-to/read-and-fix-a-check-examples-failure.md): each FAIL
  message, what it checked, and the fix.
- [Preview the site locally while you edit](../how-to/preview-the-site-locally-while-you-edit.md): sphinx-autobuild,
  and the fresh build that shows what CI will say.
- [Fix a page pulled from the Viking repository that breaks the build](../how-to/fix-a-page-pulled-from-the-viking-repository-that-breaks-the-build.md):
  map the warning to its Viking branch and file, read the fix-up list, reproduce on a scratch copy.
- [Add or change a diagram and check it at every width](../how-to/add-or-change-a-diagram-and-check-it-at-every-width.md):
  the Mermaid block, accTitle, label size at 768 px, screenshots.
- [Write a Viking reference page that builds in both places](../how-to/write-a-viking-reference-page-that-builds-in-both-places.md):
  folder and branch, links and labels, images, checking both builds.
- [Find the pages a code change affects](../how-to/find-the-pages-a-code-change-affects.md): match your commit's
  files against every page's `sources:`, and fix stale entries.
- [Read a failed site CI run](../how-to/read-a-failed-site-ci-run.md): find the failed step of the `site` workflow,
  read its log, cancelled runs, re-run.
- [Fix a linkcheck failure](../how-to/fix-a-linkcheck-failure.md): run Sphinx linkcheck, broken vs redirected vs
  403, when `linkcheck_ignore` is justified.
