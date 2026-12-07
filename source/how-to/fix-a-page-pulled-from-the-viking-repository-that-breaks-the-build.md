---
page-kind: how-to
sources:
  - connectomes-docs:scripts/pull_reference.py (what is pulled from which branch, local checkout or --clone, VIKING_DEV_DIR and VIKING_NET48_DIR, every fix-up message)
  - connectomes-docs:scripts/viking_shortcuts.py (the shortcuts page is generated from the Net4.8 client code)
  - connectomes-docs:source/conf.py (pagekind_exempt covers reference/viking/)
  - connectomes-docs:.github/workflows/site.yml (pull_reference runs before the build; the schedule every three hours)
  - connectomes-docs:.gitignore (source/reference/viking/ is generated)
  - "Viking:Documentation/source (dev: server, deployment, developerdocs, export, decisions; Net4.8: Client) and VikingChangelog.md (Net4.8)"
  - "Viking commit 873c845d3 (absolute :doc: targets made relative, so the pull no longer rewrites them)"
  - "Checked 2026-12-07 with Sphinx 9.2.0 on a scratch copy of the site and of Viking dev's Documentation folder, with a missing :doc: target, an absolute :doc:, a link to an unpulled page, a missing image and a page in no toctree; and pull_reference.py --clone"
---

# Fix a page pulled from the Viking repository that breaks the build

Find the Viking page behind a build warning under `reference/viking/`, reproduce it on a scratch copy, and fix it
on the right Viking branch.

The pages under [Viking reference](../reference/viking/index.md) are written in the Viking repository, next to the
code. `scripts/pull_reference.py` copies them into `source/reference/viking/` before every build, and CI rebuilds
the site every three hours to pick up Viking changes. So a Viking commit can fail this site's build with no change
here, and while it fails the site publishes nothing new. The copies are deleted and rewritten on every run: an edit
to them here is lost, and the fix always goes into Viking.

## 1. Find the Viking file and branch

A warning names the copy, for example:

```text
...\source\reference\viking\server\server\troubleshooting.rst:19: WARNING: unknown document: 'no-such-page' [ref.doc]
```

Map the path after `reference/viking/` back to Viking:

| Path under `reference/viking/` | Viking branch | File in Viking |
|---|---|---|
| `client/changelog.md` | `Net4.8` | `VikingChangelog.md` |
| `client/shortcuts.md` | `Net4.8` | Generated from the client's key tables and `Clients/Viking/WebAnnotation/UserSettings.xml` ([Add a key, mouse gesture or help entry to a Viking command](add-a-key-or-help-entry-to-a-viking-command.md)) |
| `client/<file>` | `Net4.8` | `Documentation/source/Client/<file>` |
| `server/<folder>/<file>`, where `<folder>` is `server`, `deployment`, `developerdocs`, `export` or `decisions` | `dev` | `Documentation/source/<folder>/<file>` |
| `index.md` | none | Written by `pull_reference.py` itself; a problem here is a script problem (tell the site's owner, Docs). |

The line number is the same in the Viking file, with two exceptions the fix-up list names: a line that states a
password is left out of the copy, so later lines move up by one; a "moved" page gets an orphan marker added at the
top (two lines in reStructuredText).

## 2. Read the fix-up list

`pull_reference.py` changes some things so a page builds here, and prints each change at the end of its run (in CI,
in the log of the `Run python scripts/pull_reference.py` step):

```text
Fix-ups made to pulled pages (fix them in the Viking repos):
- dev:Documentation/source/server/troubleshooting.rst: :doc:`no-such-page`: no such page in the Viking repo
```

Each line starts with the branch and the Viking file. A clean run prints `No fix-ups.`. Some fix-ups break the build
and some only report:

| Fix-up message | Breaks the build? | Fix in Viking |
|---|---|---|
| `` :doc:`<target>`: no such page in the Viking repo `` | Yes: `WARNING: unknown document: '<target>'` | Correct the target, or remove the link. |
| `<file>: file not in the Viking repo (the build will warn)` | Yes: `WARNING: image file not readable: reference/viking/...` | Add the image, or correct its path. |
| `` :doc:`<target>` points at /reference/viking/... `` | No; the script rewrote it. | Make the target relative (`../../deployment/sql`, not `/deployment/sql`); Viking commit 873c845d3 did this for two pages. |
| `` :doc:`<target>` is not pulled; linked to https://github.com/... `` | No; the link now opens GitHub. | Usually nothing: the page is in a folder this site doesn't pull (such as `methods/`). |
| `<file> copied to <dest>` | No. | Nothing: an image or download outside the page's folder was copied next to it. |
| `in no toctree; listed under Other pages in the index` | No. | Add the page to its folder's `toctree.rst`. |
| `moved stub: marked orphan, left out of the toctrees` and `toctree entry '<name>' is a moved stub; removed` | No. | Remove the stub from the Viking toctree, or delete the stub. |
| `removed the UTF-8 byte-order mark` | No. | Save the file as UTF-8 without a byte-order mark. |
| `<branch>:<file>:<line>: states a password; line left out of the site` | No, but the line is missing from the public page. | Remove the password from the page; say where an authorised reader finds it instead. |
| `<branch>:<file>:<line>: names an internal IP address; replaced on the site` | No. | Replace the address with a host name or a placeholder. |
| `folder missing; nothing pulled from it` or `file missing; not pulled` | Yes when other pages link to it. | The folder or file was moved or renamed in Viking: put it back, or tell the site's owner (Docs) so the script follows the move. |

Warnings that come with no fix-up (for example `Block quote ends without a blank line; unexpected unindent.
[docutils]`) are ordinary reStructuredText or Markdown errors in the
Viking file.

## 3. Build what CI builds

`pull_reference.py` reads your own Viking checkouts when they exist (`D:\src\git\Viking` for `dev` and
`D:\src\git\Viking-Net4.8` for `Net4.8`, or the folders in `VIKING_DEV_DIR` and `VIKING_NET48_DIR`). It reads their
working trees as they are: uncommitted edits, and whatever branch is checked out. CI clones GitHub instead. To see
exactly what CI saw:

```bash
python scripts/pull_reference.py --clone
python -m sphinx -E -W --keep-going -b html source _build/html
```

`--clone` makes a sparse, shallow clone of each branch under `_build/viking-src/` (under a minute) and ignores your
checkouts. If CI failed on a Viking page and this build passes, the Viking pages have changed since: run CI again
([Read a failed site CI run](read-a-failed-site-ci-run.md), step 6).

## 4. Reproduce and test the fix on a scratch copy

Other people and agents may be working in your site checkout and your Viking checkouts, and `pull_reference.py`
rewrites `source/reference/viking/` in the site checkout it runs from. So try the fix on copies:

1. Copy the site's `scripts`, `source` and `media` folders into a scratch folder, for example `~/scratch/site`. The
   script writes its output next to its own folder, so the copy's run leaves your checkout alone.
2. Export the Viking branch's committed files into a second scratch folder. For `dev` (server pages):

   ```bash
   mkdir -p ~/scratch/viking-dev
   git -C <Viking checkout> archive --format=tar -o ~/scratch/viking-dev.tar origin/dev Documentation/source
   tar -xf ~/scratch/viking-dev.tar -C ~/scratch/viking-dev
   ```

   For `Net4.8` (client pages) also include `VikingChangelog.md Clients`: the shortcuts page is generated from the
   client code. Run `git fetch` first so `origin/<branch>` is current. `tar` is built into Windows 10 and later.
3. Edit the Viking file in the scratch copy.
4. Pull from the scratch copy and build. In PowerShell set the variable first
   (`$env:VIKING_DEV_DIR = "$HOME\scratch\viking-dev"`); in bash:

   ```bash
   cd ~/scratch/site
   VIKING_DEV_DIR=~/scratch/viking-dev python scripts/pull_reference.py
   python -m sphinx -W --keep-going -b html source ~/scratch/html
   ```

   Use `VIKING_NET48_DIR` for a client page. The other branch is still read from your own checkout, or cloned.
5. Repeat 3 and 4 until the fix-up list has no line that breaks the build and Sphinx prints no warning. Then delete
   the scratch folders.

## 5. Fix it in Viking and tell the owner

1. Make the same edit in the Viking file on the branch from step 1: `dev` for server pages, `Net4.8` for client
   pages. Don't make it on the other branch; the site pulls each folder from one branch only.
2. If you work on Viking, commit and push it there. Otherwise open an issue on
   [jamesra/Viking](https://github.com/jamesra/Viking/issues) for the Viking owner, with the Sphinx warning, the
   fix-up line and the fix you tested in step 4.
3. After the push, start a site build instead of waiting up to three hours for the scheduled one:

   ```bash
   gh workflow run site -R jamesra/connectomes-docs --ref main
   ```

Don't work around a Viking page on this site (editing the copy, or adding a special case to `pull_reference.py`):
the copy is rewritten on the next run, and the script belongs to the site's owner (Docs). Send a proposal there
instead.

## Check

```bash
gh run list -R jamesra/connectomes-docs --workflow site --limit 3
```

The newest run reads `completed success`, and its `pull_reference.py` step no longer lists the fix-up.
