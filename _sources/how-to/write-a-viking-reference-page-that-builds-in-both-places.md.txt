---
page-kind: how-to
sources:
  - connectomes-docs:scripts/pull_reference.py (the folders and branches pulled; link, image, toctree, password and IP fix-ups; VIKING_DEV_DIR and VIKING_NET48_DIR)
  - connectomes-docs:source/conf.py (myst_enable_extensions without heading anchors; sphinxcontrib.mermaid; pagekind_exempt for reference/viking/)
  - "Viking:Documentation/source/conf.py (dev: myst_parser, sphinxarg.ext, sphinxcontrib.httpdomain, no Mermaid; Net4.8: reStructuredText only, no myst_parser)"
  - "Viking:Documentation/source/index.rst and the toctree.rst of each pulled folder (dev and Net4.8)"
  - "Viking:Documentation/source/deployment/toctree.rst (links to this site as full URLs)"
  - "Checked 2026-12-07: a probe page in a scratch export of Viking dev's Documentation folder, built with Viking's own conf.py and pulled into a scratch copy of this site and built with -W"
---

# Write a Viking reference page that builds in both places

Write a page in the Viking repository's `Documentation/source` so that it builds in Viking's own Sphinx project and,
pulled by `scripts/pull_reference.py`, on this site with `-W`.

Viking's reference pages (servers, deployment, gRPC, export, the client) are written next to the code, so the
commit that changes the code changes the page. This site copies them into
[Viking reference](../reference/viking/index.md) at every build. The two builds differ: Viking's `conf.py` has
different extensions, this site's build fails on any warning, and the copy lands in a folder of a larger site. A page
written only for one of them can break the other. To fix a page that already breaks this site's build, see
[Fix a page pulled from the Viking repository that breaks the build](fix-a-page-pulled-from-the-viking-repository-that-breaks-the-build.md).

## 1. Put the page where it is pulled

Only these folders of `Documentation/source` are pulled, each from one branch:

| Topic | Branch | Folder | Format |
|---|---|---|---|
| Using the Viking client | `Net4.8` | `Client/` | reStructuredText (`.rst`) only: Net4.8's `conf.py` has no MyST, so a `.md` page there is not built by Viking. |
| Servers | `dev` | `server/` | `.rst` or MyST Markdown (`.md`) |
| Deployment | `dev` | `deployment/` | `.rst` or `.md` |
| Developer documentation (gRPC, meshes) | `dev` | `developerdocs/` | `.rst` or `.md` |
| Export | `dev` | `export/` | `.rst` or `.md` |
| Decision records | `dev` | `decisions/` | `.md`, named `NNNN-<title>.md` (the index lists `[0-9]*`) |

A page anywhere else (`methods/`, `about.rst`, the top `index.rst`, `client/` on `dev`) stays on Viking's own site
only. A topic that isn't about one repository's code (a task across repositories, an explanation, a tutorial)
belongs on this site instead ([What lives where](../reference/what-lives-where.md)).

## 2. Add it to its folder's toctree

Add a line to the folder's `toctree.rst` (or, in `developerdocs/grpc/`, to `grpc/toctree.rst`), for example in
`deployment/toctree.rst`:

% check: skip reStructuredText in the Viking repository; nothing to run
```rst
.. toctree::
   :maxdepth: 2

   TLS certificates <tls>
   Backups <backups>
```

Without it, Viking warns `document isn't included in any toctree`, and this site lists the page under "Other pages"
with a fix-up. A decision record needs no line: the `decisions/index.md` glob finds it.

## 3. Write links that resolve in both builds

| Link to | Write | Not |
|---|---|---|
| Another pulled page | A relative `:doc:` (rst) or `{doc}` (MyST): `` :doc:`tls` ``, `` :doc:`../server/troubleshooting` `` | An absolute target (`` :doc:`/deployment/sql` ``): the pull has to rewrite it and reports a fix-up. |
| A section of a page | An explicit label with a `viking-` prefix, then `:ref:` (below) | A Markdown heading link. Heading anchors are off in both builds: `[x](page.md#a-heading)` warns in both, and `[x](#a-heading)` warns in Viking's (`Error, no command xref target`). |
| A page on this site | Its full URL: `` `Set up server hosts <https://connectomes.pitt.edu/how-to/set-up-server-hosts.html>`__ `` | `:doc:` or `:ref:` to a site page: Viking's build has no such page or label. |
| A Viking page that isn't pulled | A GitHub URL, or nothing | `:doc:`: the pull turns it into a GitHub link and reports a fix-up. |
| Code | A GitHub URL on the page's branch | A path on your own disk. |

**Labels.** The pulled pages share one set of labels with the whole site, which already has general ones such as
`links` and `child-structures`. A Viking label with the same name fails this site's build with `duplicate label`.
Start every label with `viking-` and the page's topic:

% check: skip reStructuredText in the Viking repository; nothing to run
```rst
.. _viking-backups-schedule:

Schedule
========

See :ref:`viking-backups-schedule`.
```

In a MyST page the label line is `(viking-backups-schedule)=` above the heading, and the link is
`` {ref}`viking-backups-schedule` ``.

## 4. Add images the pull can copy

1. Put the image in the page's folder, or in another folder of the same branch's pulled set, and refer to it by a
   relative path: `.. image:: ../server/IIS/IISSSLCert.png`.
2. Give it alt text (`:alt:` in rst, the `[...]` in Markdown) that says what it shows.
3. Show tissue only from a volume on [Example volumes](../reference/example-volumes.md), and no host names, user
   names or tokens in a screenshot.

An image outside the pulled folders is still copied (fix-up `copied to`); a missing one breaks this site's build with
`image file not readable`.

## 5. Leave out what one build can't read

| Don't use | Why |
|---|---|
| Mermaid (`.. mermaid::`, ` ```{mermaid} `) | Viking's `conf.py` has no Mermaid extension: its build stops the page with `ERROR: Unknown directive type "mermaid".` Draw the diagram on a page of this site and link to it. |
| A Markdown page on `Net4.8` | Net4.8 builds reStructuredText only. |
| Passwords, even example ones (`password "admin"`) | The site is public. The pull leaves the line out and reports it, so the page reads wrong. Say where an authorised reader finds the value. |
| Internal IP addresses (10.x, 172.16-31.x, 192.168.x) | The pull replaces them with `<internal address>`. Use a host name placeholder such as `<iis host>`. |
| Private host names, tokens, connection strings | The pull does not detect them, so nothing stops them reaching the public site. Check by eye. |
| A byte-order mark | Save as UTF-8 without one; the pull removes it and reports a fix-up. |

`page-kind` is optional on pulled pages (this site exempts `reference/viking/`). If you add it, use a field on the
first line of an rst page (`:page-kind: reference`) or front matter in a `.md` page; Sphinx keeps both out of the
page text.

## 6. Build it in Viking

From a Viking checkout on the page's branch, in a virtual environment:

```bash
python -m pip install sphinx myst-parser sphinxcontrib-httpdomain sphinx-argparse
python -m sphinx -E -b html Documentation/source _build/viking-docs
```

Viking's build doesn't use `-W`, and its branches already carry a few warnings. Compare with a build of the branch
before your change: there must be no new warning that names your page.

## 7. Build it here

Pull your working tree into a scratch copy of this site and build with `-W`. The scratch copy keeps the pull from
rewriting `source/reference/viking/` in a checkout someone else is building
([Fix a page pulled from the Viking repository that breaks the build](fix-a-page-pulled-from-the-viking-repository-that-breaks-the-build.md),
step 4, has the copy commands). For a `dev` page, in bash:

```bash
cd ~/scratch/site
VIKING_DEV_DIR=<your Viking checkout> python scripts/pull_reference.py
python -m sphinx -E -W --keep-going -b html source ~/scratch/html
```

Use `VIKING_NET48_DIR` for a client page. `pull_reference.py` reads the working tree as it is, so your uncommitted
page is included. Then:

1. The end of the pull's output must have no line that names your page. `No fix-ups.` is the goal.
2. Sphinx must print no warning.
3. Open `~/scratch/html/reference/viking/server/<folder>/<page>.html` (client pages: `reference/viking/client/`)
   and check its images and links.

Commit the page in Viking with the code change. This site picks it up at its next scheduled build, within three
hours.

## Troubleshooting

| Message | Build | Fix |
|---|---|---|
| `WARNING: duplicate label <name>, other instance in ...` | This site | Rename your label with a `viking-` prefix. |
| `WARNING: undefined label: '<name>'` | Either | The label is on a page that build doesn't have: a site page (Viking) or an unpulled page (here). Use a URL. |
| `WARNING: local id not found in doc '<page>': '<slug>'` | Either | A heading link to another page; use an explicit label and `:ref:`. |
| `WARNING: Error, no command xref target from <page>:<slug>` | Viking | A heading link on the same page (`[x](#slug)`); use an explicit label and `{ref}`. |
| `ERROR: Unknown directive type "mermaid".` | Viking | Remove the diagram (step 5). |
| `WARNING: unknown document: '<target>'` | Either | Correct the `:doc:` target; it is relative to the page's folder. |
| `` :doc:`/...` points at /reference/viking/... `` | Pull fix-up | Make the target relative. |
| `in no toctree; listed under Other pages in the index` | Pull fix-up | Add the page to its folder's `toctree.rst` (step 2). |
| `toctree contains reference to nonexisting document` | Viking | The toctree line's name or case doesn't match the file. Names are case-sensitive even on Windows. |
