---
page-kind: how-to
sources:
  - "connectomes-docs:.cursor/skills/docs-improve-loop/categories.md (2. Freshness: audit start commits, the git log range per page's globs, owners of code-repo reference pages)"
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (Page kind and sources gate)
  - "connectomes-docs:scripts/check_examples.py (page_repos: how sources: prefixes map to repositories)"
  - connectomes-docs:scripts/pull_reference.py (reference/viking/ is copied from the Viking repository)
  - "connectomes-docs:source/how-to/contribute-to-this-site.md (the sources: format)"
  - "Checked 2026-12-07: the script below run on Viking Net4.8 commit 6d3f00401 and nornir-buildmanager commits 9044f44 and 33c84a1; the rename commands on Viking commit c3d3320cd"
---

# Find the pages a code change affects

List the pages on this site that describe the code you changed, from their `sources:` front matter, and bring them
up to date in the same piece of work.

Every page except the landing pages names the code it describes in front matter. Nothing in the build reads that
list except to choose where `check_examples.py` looks up a script: it doesn't check that the paths exist, and a page
whose code changed still builds. Finding it is up to you.

## The sources: entries

```yaml
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (the TEMAlign arguments)"
  - connectomes-deploy:stack.ps1
```

Each entry is `<prefix>:<path or glob>`, optionally followed by a note. Entries with a note are quoted. The prefix
names a checkout, not a GitHub repository:

| Prefix | Repository and branch | Path is relative to |
|---|---|---|
| `Viking` | [jamesra/Viking](https://github.com/jamesra/Viking), `dev` | The repository root |
| `Viking-Net4.8` | The same repository, branch `Net4.8` | The repository root |
| `nornir` | [jamesra/nornir](https://github.com/jamesra/nornir), `dev` | The umbrella root, so a submodule file starts with its folder: `nornir-buildmanager/...`, `nornir-docker/...` |
| `nornir-docker` | [jamesra/nornir-docker](https://github.com/jamesra/nornir-docker), `main` (a few pages use it instead of `nornir:nornir-docker/...`; search both) | The repository root |
| {term}`Sam2Trainer` | [jamesra/Sam2SegmentationTrainer](https://github.com/jamesra/Sam2SegmentationTrainer), `master` | The repository root |
| `connectomes-deploy` | connectomes-deploy, `main` | The repository root |
| `connectomes-docs` | This site, `main` | The repository root |

Other entries (`Papers:<PMID>`, `image:...`, `"Checked <date>: ..."`) name a paper, an image or the check the writer
ran; they are not code.

## Steps

1. **List the files your change touched**, as paths from the repository root. For one commit:

   ```bash
   git show --name-only --format= <commit>
   ```

   For everything since a commit, `git diff --name-only <old commit>..HEAD`. In a nornir submodule, put the
   submodule's folder in front of each path (`nornir-buildmanager/` + `nornir_buildmanager/operations/block.py`).

2. **For one or two files, search for the file name.** In your connectomes-docs checkout:

   ```bash
   grep -rl --include='*.md' 'AnnotationOverlay.cs' source --exclude-dir=viking
   ```

   Search for the file name, not the whole path: some entries are globs (`Clients/Viking/WebAnnotation/Commands/**`)
   and some name only the folder. Search for the folder too.

3. **For a whole commit or range, match every path against every page's entries** with this script. Save it as
   `pages_for_change.py`:

   % check: skip needs a connectomes-docs checkout and paths from a code commit
   ```python
   import fnmatch, re, sys
   from pathlib import Path

   docs = Path(sys.argv[1])          # your connectomes-docs checkout
   prefix = sys.argv[2]              # the sources: prefix, e.g. Viking-Net4.8 or nornir
   changed = sys.argv[3:]            # changed paths, written as the sources: entries write them

   def covers(entry: str, path: str) -> bool:
       entry = entry.rstrip("/")
       return (fnmatch.fnmatch(path, entry) or path.startswith(entry + "/")
               or fnmatch.fnmatch(path, entry.replace("/**", "/*")))

   for page in sorted((docs / "source").rglob("*.md")):
       rel = page.relative_to(docs / "source").as_posix()
       head = re.match(r"(?s)---\n(.*?)\n---", page.read_text(encoding="utf-8"))
       entries = re.findall(rf'(?m)^\s+-\s+"?{re.escape(prefix)}:([^\s"]+)', head[1] if head else "")
       hits = sorted({p for p in changed for e in entries if covers(e, p)})
       if hits:
           print(f"{rel}: {', '.join(hits)}")
   ```

   Run it with the paths from step 1, from inside the code checkout:

   ```bash
   python pages_for_change.py <connectomes-docs checkout> Viking-Net4.8 $(git show --name-only --format= <commit>)
   ```

   It prints one line per page, with the changed files that page names. A path containing a space is cut at the
   space; search for those by hand (step 2).

4. **Read each listed page against your diff.** Check what a reader would copy or rely on: commands, options and
   their defaults, paths, menu and setting names, error messages, ports, and what the tool does to the images or
   annotations. Fix what is no longer true. A page that is still true needs no edit.

5. **Fix the `sources:` entries themselves** when a file moved, was renamed or was deleted. Find where it went:

   ```bash
   git log --oneline --name-status -1 --diff-filter=DR -- <old path>
   git show --stat --format=%h <commit it printed>
   ```

   The first command finds the commit that removed the path; the second shows a rename as
   `Servers/docs/{ => sync}/sync.sh`. Then point the entry at the new path, or remove it if the page no longer depends on that file. Add an entry when
   the page now depends on a file it didn't name.

6. **Pages under `source/reference/viking/` are copies.** `scripts/pull_reference.py` copies them from the Viking
   repository at each build; edit them there, in the same commit as the code.

7. **Regenerate a figure or movie** whose input data or script changed:
   [Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md).

8. **Check and commit**, as in [Add or change a page on this site](contribute-to-this-site.md).
   Name the code commit in the docs commit message, so a reader can match them.

## The freshness audit

The site's maintenance loop (the Docs session) runs the same search without you. For each repository it remembers the
last commit it checked; at each run it lists the commits since then that touch any page's `sources:` paths
(`git log --oneline <last checked>..<head> -- <paths>`), reads each diff against the pages, fixes what is no longer
true, and then moves its marker on. When a commit changes behaviour that a reference page **in the code repository**
describes, it does not edit that page; it tells the repository's owner.

So a page you miss is caught at the loop's next run, but only if its `sources:` names the file you changed. A page with
a stale or missing entry is never flagged; that is why step 5 matters.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| The script prints nothing, but you know a page describes the code | The page's entries use another prefix (`Viking` for `Viking-Net4.8` code that exists on both branches), or don't name the file. | Run it with the other prefix; search for the file name (step 2); add the entry the page lacks. |
| Every page in a folder is listed | An entry names a whole folder or a `**` glob. | Read only the pages whose subject the change touches; narrow the entry if it is broader than the page. |
| `check_examples.py` fails with `<name>.ps1: not found in [...]` after a rename | The page names the old script. | [Read and fix a check_examples.py failure](read-and-fix-a-check-examples-failure.md); then fix `sources:` (step 5). |
