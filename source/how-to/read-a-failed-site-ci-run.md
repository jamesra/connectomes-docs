---
page-kind: how-to
sources:
  - connectomes-docs:.github/workflows/site.yml (triggers, concurrency group site, the steps and their order, publish skipped on pull requests)
  - connectomes-docs:scripts/pull_reference.py (local checkout or --clone)
  - connectomes-docs:scripts/fetch_media.py (its messages; download errors are reported per file)
  - connectomes-docs:scripts/check_examples.py (the summary line)
  - connectomes-docs:scripts/check_a11y.py (the [umbrella] and [legacy] summary lines)
  - "Checked 2026-12-07 with gh 2.96.0: gh run list and gh run view of the site workflow, and --log-failed of four failed runs (runs 47609567843, 47641344599, 47725210006, 47739902023) and of cancelled runs before and after the concurrency change in commit 03f0133"
---

# Read a failed site CI run

Find which step of the `site` workflow failed, read its error in the log, and fix the page or run it again.

Every push to `main` of connectomes-docs starts the `site` workflow (`.github/workflows/site.yml`), and so does a
schedule every three hours. A run that fails publishes nothing: the site keeps serving the last good build, so a
failure is easy to miss. To check whether the live site is behind, see [Check that the documentation site serves the
latest build](check-and-roll-back-the-documentation-site.md).

You need the [GitHub CLI](https://cli.github.com/) (`gh`), signed in with any account that can read the repository.

## 1. List the runs

```bash
gh run list -R jamesra/connectomes-docs --workflow site --limit 10
```

Each line gives the status, the conclusion, the commit's first line, the branch, the event (`push`, `schedule`,
`pull_request`, `workflow_dispatch`), the run ID, the time it took and when it started. Look for `failure`. For
`cancelled`, go to {ref}`step 5 <site-ci-cancelled-runs>`.

## 2. Find the failed step

```bash
gh run view <run id> -R jamesra/connectomes-docs
```

The one job, `build`, lists its steps; the failed one has an `X`, the steps after it a `-` (not run):

```text
X build in 2m13s (ID 146368559031)
  ✓ Run python scripts/fetch_media.py
  X Run sphinx-build -W --keep-going -b html source _build/html
  - Run actions/setup-node@v4
  - Run python scripts/check_a11y.py _build/html
  - Publish to the site branch
```

The steps run in this order; the table says what each one's failure usually means.

| Step | Fails when | Read |
|---|---|---|
| `Run pip install -r requirements.txt` | A package in `requirements.txt` cannot be installed. | The last `ERROR:` line of the log. |
| `Run python scripts/pull_reference.py` | The Viking repository's reference pages cannot be cloned. | The `git` error at the end of the log. |
| `Run python scripts/fetch_media.py` | A figure or movie in `media/manifest.json` cannot be downloaded or does not match its hash. | {ref}`Step 4, fetch_media <site-ci-fetch-media>`. |
| `Run sphinx-build -W --keep-going ...` | Any Sphinx warning. Every warning is an error here. | {ref}`Step 4, Sphinx <site-ci-sphinx>`. |
| `Run python scripts/check_examples.py --no-runs` | A command on a page does not match the code, or an RC1 URL or record on a page is wrong. The page examples run daily in the separate `examples` workflow. | [Read and fix a check_examples.py failure](read-and-fix-a-check-examples-failure.md). |
| `Run python scripts/check_a11y.py _build/html` | Any accessibility error on a page of this site (not under `reference/viking/`). | [Run the site's accessibility check](run-the-sites-accessibility-check-and-read-its-output.md). |
| `Publish to the site branch` | The push to the `site` branch was refused. Skipped on pull requests. | The action's error; tell the site's owner (Docs). |

The examples step is new in the workflow: runs that list no `check_examples.py` step were made before it was added,
and the first runs with it (2026-12-07) still ran every example on each push.

## 3. Get the error from the log

```bash
gh run view <run id> -R jamesra/connectomes-docs --log-failed > failed.log
```

The log of a failed job can run to more than a thousand lines, most of it setup. Each line is
`build<TAB><step><TAB><time> <text>`, and in gh 2.96.0 the step column often reads `UNKNOWN STEP` for every line, so
find the step by its own markers instead:

```bash
grep -n '##\[group\]Run \|##\[error\]' failed.log
```

`##[group]Run <command>` opens each step; `##[error]Process completed with exit code 1.` ends the one that failed.
The error you want is in the lines just above the `##[error]` line. The lines carry terminal colour codes such as
`^[[91m` (red, Sphinx warnings) and `^[[01m` (bold); ignore them.

The same log is on the run's web page (the `View this run on GitHub` URL that `gh run view` prints), where the
failed step is opened for you.

## 4. Fix the cause

(site-ci-sphinx)=
### Sphinx: warnings treated as errors

The log lists every warning with its page and line, then a summary:

```text
/home/runner/work/connectomes-docs/connectomes-docs/source/how-to/update-docker-desktop-on-the-dev-box-safely.md:24: WARNING: 'myst' cross-reference target not found: 'recover-the-gpu-workstation-...' [myst.xref_missing]
build finished with problems, 35 warnings (with warnings treated as errors).
```

The path after `connectomes-docs/connectomes-docs/` is the file in your checkout. Build locally to see the same list
(step 1 of [Add or change a page on this site](contribute-to-this-site.md)); the run above failed because a page was
renamed and the links to its old name were left.

| Warning | Cause | Fix |
|---|---|---|
| `'myst' cross-reference target not found: '<file>.md'` | A link to a page that was renamed or deleted, or a misspelt file name. | Fix the link. After a rename, search the whole `source` folder for the old name. |
| `local id not found in doc '<page>': '<id>'` | A link `<page>.md#<heading>` to a heading on another page. MyST heading anchors are off on this site, so such links never resolve. | Put an explicit label line `(my-label)=` above the heading and link with ``{ref}`text <my-label>` ``. Labels are site-wide, so make them unique. |
| `undefined label: '<label>'` | A `{ref}` to a label that no page defines, or that was renamed. | Fix the label name, or add the `(<label>)=` line above the heading. |
| `page-kind missing or not one of ...` | No `page-kind:` front matter. | See the troubleshooting table of [Add or change a page on this site](contribute-to-this-site.md). |
| `document isn't included in any toctree` | A page outside the globbed folders. | Same table. |
| A warning on a page under `reference/viking/` | A page pulled from the Viking repository at build time, often after a scheduled run picked up a Viking change. | Fix it in the Viking repository; the page is generated here. |

Locally, `pull_reference.py` reads your own Viking checkouts (`D:\src\git\Viking` and `D:\src\git\Viking-Net4.8`,
or the folders in `VIKING_DEV_DIR` and `VIKING_NET48_DIR`) when they exist; CI clones GitHub. To build the Viking
pages as CI does, run `python scripts/pull_reference.py --clone` before the Sphinx build.

(site-ci-fetch-media)=
### fetch_media.py

| Log line | Cause | Fix |
|---|---|---|
| `fetch_media: <name> has no release_tag` | A manifest entry was added before its file was uploaded. | Upload the file and set `release_tag` ([Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md)). |
| `fetch_media: <name> from <url> does not match its manifest hash` | The release asset is not the file the manifest names. | Upload the new file to a new release and update `output_sha256`; never overwrite an asset. |
| A traceback ending `KeyError: 'output_sha256'` | A manifest entry has no `output_sha256`. | Add it (the file's SHA-256). |
| `fetch_media: <name> from <url> failed: HTTP Error 404: Not Found` (before 2026-12-07: a traceback) | No asset of that name in that release. | Check the release's assets: `gh release view <release_tag> -R jamesra/connectomes-docs`. |
| `fetch_media: <name> from <url> failed: HTTP Error 504: Gateway Time-out` or another 5xx (before 2026-12-07: a traceback) | GitHub's download server failed for a moment. | Nothing is wrong with the pages: re-run (step 6). |

### check_examples.py and check_a11y.py

Both end with one summary line. `check_examples.py` prints `checked: {...}; failures: <n>` after its `FAIL` lines;
`check_a11y.py` prints `[umbrella] <n> pages, <n> errors` (these fail the run) and
`[legacy] <n> pages, <n> errors (reported, not failing)`. Search the log for `FAIL ` or for the page names above
the `[umbrella]` line, then follow the page in the step table.

(site-ci-cancelled-runs)=
## 5. Cancelled runs

All runs share one concurrency group, `site`. Since 2026-12-07 (commit 03f0133) a running build is never stopped: it
finishes, and GitHub keeps at most **one** waiting run. A newer push replaces the waiting run, which then shows as
`cancelled`. So after several quick pushes, most runs are cancelled and only the newest one publishes, after the
running build. That is normal; nothing needs doing.

`gh run view <run id>` tells the two kinds of cancelled run apart:

| What `gh run view` shows | Meaning |
|---|---|
| `JOBS` with nothing under it | The run was waiting and was replaced by a newer push (the normal case now). |
| `X build in ...` and the annotation `Canceling since a higher priority waiting request for site exists` | A run cancelled while building. Before 2026-12-07 the workflow did this to every running build when a new push came in. |
| `X build in ...` and `The operation was canceled.` only | Someone cancelled it by hand (`gh run cancel` or the web page). |

Your change is published by the newest run that succeeds after your push, because each run builds the tip of `main`.
A commit that never had a successful run of its own is still on the site once a later run succeeds.

## 6. Run it again

When the cause was outside the pages (a 5xx from GitHub, an RC1 outage during the examples step), re-run only the
failed job:

```bash
gh run rerun <run id> -R jamesra/connectomes-docs --failed
```

A re-run builds the same commit as before, not the tip of `main`, and it waits in the same concurrency group as new
pushes. To build the current `main` without a push (for example after a Viking reference change), start a new run:

```bash
gh workflow run site -R jamesra/connectomes-docs --ref main
```

## Check

```bash
gh run list -R jamesra/connectomes-docs --workflow site --limit 3
```

The newest run reads `completed success`. Then [check that the live site serves it](check-and-roll-back-the-documentation-site.md).

## Related

- [From a commit to a running service](../explanation/from-a-commit-to-a-running-service.md): what CI does in each
  repository.
- [Fix a linkcheck failure](fix-a-linkcheck-failure.md): broken outside links, checked weekly by the separate `linkcheck` workflow, not by `site`.
