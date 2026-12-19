---
page-kind: how-to
sources:
  - connectomes-docs:source/conf.py (linkcheck_ignore and its comments)
  - connectomes-docs:.github/workflows/linkcheck.yml (weekly, never blocks publishing)
  - connectomes-docs:scripts/linkcheck_issue.py (the one `linkcheck` issue)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (gate 2, Links)
  - connectomes-docs:requirements.txt (Sphinx; linkcheck is one of its builders)
  - "Checked 2026-12-07 with Sphinx 9.2.0: linkcheck of a scratch copy of the whole site, and of a two-page scratch project with one link of each status"
---

# Fix a linkcheck failure

Run Sphinx's link checker on this site, read its report, and decide for each bad link whether to fix it, update it,
or leave it.

Links to pages outside this site break without warning: a repository is renamed, a publisher moves its articles.
Sphinx's `linkcheck` builder requests every outside link and reports the ones that fail. It runs every Monday
in its own workflow, `linkcheck`, which never blocks publishing: broken links and time-outs go into one open GitHub
issue labelled `linkcheck` (updated each week, closed when every link works again), and redirects are listed in that
run's log. Run it yourself before you push a page with new outside links. Links between pages of this site
are checked by the normal build instead ([Read a failed site CI run](read-a-failed-site-ci-run.md)).

## 1. Run it

From the root of your connectomes-docs checkout, after step 1 of [Add or change a page on this
site](contribute-to-this-site.md) (the build needs the pulled Viking pages):

```bash
python -m sphinx -b linkcheck source _build/linkcheck
```

It checks every page; naming one page on the command line does not narrow it. It requests each distinct link once,
but the whole site took about 12 minutes on 2026-12-07. The exit code is 1 when any link is broken; redirects alone
leave it at 0.

It writes two files in `_build/linkcheck/`:

- `output.txt`: one line per link that is not fine (broken or redirected).
- `output.json`: one JSON object per link, including those that worked, were ignored or were not checked.

To see only your page:

```bash
grep 'my-page.md' _build/linkcheck/output.txt
```

On Windows the page paths in the report use backslashes (`how-to\my-page.md`), so search for the file name.

## 2. Read output.txt

Each line is `<page>:<line>: [<status>] <link>: <detail>` for a broken link, and
`<page>:<line>: [redirected <how>] <link> to <new link>` for a redirect. From a run of the whole site on 2026-12-07,
which found no broken link:

```text
how-to/connect-to-a-volume.md:141: [redirected with Found] https://github.com/jamesra/connectomes-docs/issues/new to https://github.com/login?return_to=...
explanation/alignment-theory.md:176: [redirected permanently] https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3017751/ to https://pmc.ncbi.nlm.nih.gov:443/articles/PMC3017751/
how-to/choose-the-type-of-a-synapse-without-a-ribbon.md:38: [redirected with Found] https://doi.org/10.1016/j.preteyeres.2013.08.002 to https://linkinghub.elsevier.com/retrieve/pii/S1350946213000554
```

And from a scratch project with bad links on purpose:

```text
index.md:11: [broken] https://github.com/jamesra/no-such-repo-xyz: 404 Client Error: Not Found for url: https://github.com/jamesra/no-such-repo-xyz
index.md:11: [broken] https://github.com/jamesra/connectomes-docs#no-such-anchor-xyz: Anchor 'no-such-anchor-xyz' not found
index.md:11: [broken] https://doi.org/10.1002/cne.21234: 403 Client Error: Forbidden for url: https://onlinelibrary.wiley.com/doi/10.1002/cne.21234
```

The page is relative to `source/`; the line is the line of the paragraph, list item or table that holds the link.
Statuses that never appear in `output.txt` are in `output.json`: `working`, `ignored` (matched by
`linkcheck_ignore`), `rate-limited` (HTTP 429; Sphinx waits and tries again) and `unchecked` (`#...` links within the
site and `mailto:` links).

## 3. Decide what each line needs

| Status and detail | What it means | What to do |
|---|---|---|
| `[broken] ... 404 Client Error: Not Found` | The page is gone or the link was mistyped. | Open the site and find where the page went; link there. If it is gone, link to an archived copy or remove the link and the claim that rested on it. |
| `[broken] ... Anchor '<name>' not found` | The page loads but has no element with that id. Links to a heading in a file or README on GitHub always fail this way, even when the heading exists: GitHub makes those anchors by script (checked 2026-12-07). | Check the heading in a browser. On GitHub, link to the file without the `#...` part; elsewhere, fix the anchor. |
| `[broken] ... 403 Client Error: Forbidden` | The server refused an automated request. Many publishers do this to every robot, even for pages that exist. | Open the link in a browser (step 4). |
| `[broken] ...: unauthorized` (HTTP 401), or a redirect to a sign-in page | The page needs an account. | Readers can't open it either: link to a public page, or say on the page that it needs a sign-in. |
| `[timeout] ...`, or `[broken]` with `Max retries exceeded` or a 5xx code | The server was down or slow during the run. (A 503 is not reported at all: it counts as `ignored` with `service unavailable` in `output.json`.) | Run again later. If it still fails, treat it as a 404. |
| `[redirected permanently] <old> to <new>` | The link moved for good (301 or 308). | Replace the link with the new address. |
| `[redirected with Found]` or `[redirected temporarily]` | A temporary redirect (302, 303, 307): `doi.org` sending you to the publisher, a "latest" URL sending you to a version. | Keep the link. A DOI link is the stable one; don't replace it with the publisher's address. |

## 4. Check a 403 by hand

1. Open the link in a browser that is not signed in to the publisher (a private window).
2. If the page shows the article or document, the link is good and only robots are refused.
3. If it shows a "not found" page, treat it as a 404 (step 3).

A link that is good in the browser but refused to robots belongs in `linkcheck_ignore`.

## 5. When linkcheck_ignore is justified

`linkcheck_ignore` in `source/conf.py` is a list of regular expressions; a link that matches one is not requested
(status `ignored`). It is justified only when **all** of these hold:

- The link works in a browser (step 4), and the run fails with 403 or another refusal, not 404.
- Other links to the same host are refused the same way, so it is the host, not the page.
- The pattern is as narrow as it can be: the host, or the DOI prefix of one publisher
  (`r"https://doi\.org/10\.1002/.*"`), never a whole domain like `doi.org` or a pattern that matches everything.

It is not justified for a 404, a time-out, a link that needs a sign-in, or a page you didn't want to fix today: the
ignored link is then never checked again, and readers find it broken.

The file is owned by the site's owner (Docs). Send them the pattern, the link that failed, the status, and the date
you checked it in a browser; the comment above each group of patterns records that date.

## 6. Try a fix on a scratch copy

To test an ignore pattern, or a replacement link, without touching your checkout:

1. Copy `source` and `media` side by side into a scratch folder. Pages offer scripts from `../media/scripts/` as
   downloads, so a copy of `source` alone builds with `download file not readable` warnings.

   ```bash
   mkdir /tmp/linkcheck
   cp -r source media /tmp/linkcheck/
   ```

2. Edit the copy (`/tmp/linkcheck/source/conf.py` or the page).
3. Run linkcheck on the copy:

   ```bash
   python -m sphinx -q -b linkcheck /tmp/linkcheck/source /tmp/linkcheck/out
   ```

4. Read `/tmp/linkcheck/out/output.txt`, then delete the folder.

For a single link, a two-file project is faster than the whole site: a folder with a `conf.py` holding
`extensions = ["myst_parser"]` (and the `linkcheck_ignore` you are trying) and an `index.md` holding the link.

## Check

Run step 1 again. `grep` for your page finds no `[broken]` line, and no `[redirected permanently]` line you could
have updated.
