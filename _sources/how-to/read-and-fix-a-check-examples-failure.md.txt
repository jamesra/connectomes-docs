---
page-kind: how-to
sources:
  - connectomes-docs:scripts/check_examples.py (every FAIL message below; --offline, --only, -v; HELD pages)
  - connectomes-docs:.github/workflows/site.yml (every push: check_examples.py --no-runs, with GITHUB_TOKEN)
  - connectomes-docs:.github/workflows/examples.yml (daily: --only run; one `examples` issue via scripts/examples_issue.py)
  - connectomes-docs:.cursor/skills/docs-improve-loop/docs.md (Examples run in the build)
  - connectomes-deploy:stack.ps1 (actions, certs sub-actions, parameters the stack check reads)
  - nornir:nornir-buildmanager/scripts/TEMAlign.sh (the step chain -start-at is checked against)
  - "Checked 2026-12-07: the messages were reproduced by running check_examples.py (offline and online) on a scratch copy of a page with one broken example of each kind, not on a site page; the pip-install exit, time-out, RC1-unreachable and section 6 messages are quoted from the script"
---

# Read and fix a check_examples.py failure

Find the example a `FAIL` line points at, tell which of the script's three checks failed, and fix the page (or the
mark above the example).

`scripts/check_examples.py` runs in the site build on every push without the page examples (`--no-runs`): a wrong
command, URL or record stops the site from publishing. The examples themselves run once a day in the `examples`
workflow (about 45 minutes against RC1); a failure there keeps one GitHub issue labelled `examples` open and does not
stop publishing. What it
checks, and the `% check:` marks, are introduced in [Add or change a page on this
site](contribute-to-this-site.md); this page is for when it says no.

## 1. Run it the way CI does

From the repository root:

```bash
export GITHUB_TOKEN=$(gh auth token)
python scripts/check_examples.py --offline
```

In PowerShell, set the token with `$env:GITHUB_TOKEN = gh auth token`. The token only raises GitHub's rate limit; any
account works.

| Option | Runs | Use it when |
|---|---|---|
| *(none)* | All three checks: commands against GitHub, RC1 fetches, and the runnable examples | Before you push a page with a `% check: run` example. The daily `examples` workflow runs the examples part. |
| `--no-runs` | Commands against GitHub and RC1 fetches; no example runs | What CI runs on every push. |
| `--offline` | Commands against GitHub, unmarked-block and JSON-parse checks. **No RC1 fetch and no example runs at all** | Every page change; it takes seconds, not minutes. |
| `--only exists` / `--only rc1` / `--only run` | One check, on every page | You are fixing one kind of failure. |
| `-v` | Also prints each `ok` and `--` (not checked) line | You want to see that your block was checked at all. |

`--offline` still needs the internet: the command check reads the code on GitHub. The script has no option to check
one page; `--only run` runs every page's examples, each in a fresh virtual environment.

## 2. Read the FAIL line

Each failure is one line, then a summary:

```text
  FAIL how-to/my-page.md:40: stack.ps1: no parameter -Tial
checked: {'exists': 7, 'run': 2, 'unchecked': 2}; failures: 13; warnings: 0
```

| Where part | Points at |
|---|---|
| `how-to/my-page.md:40` | Line 40 of `source/how-to/my-page.md`: the opening fence of the block (the line with three backticks), not the bad line inside it. Every command in one block reports the same line. |
| `how-to/my-page.md (inline)` | Inline code in the page's prose or tables, e.g. a backticked `stack.ps1 ...` command. Search the page for the text in the message. |
| `how-to/my-page.md` (no line) | A URL anywhere on the page, or the page's Python examples run as one session. |
| `RC1` or `source` | Not a page: RC1 is down (a `WARN` line), or GitHub could not be read (section 6). |

The script exits 1 on any failure. A `WARN` line does not fail it: RC1 did not answer (a connection error, a
time-out or HTTP 5xx), so that URL, record or page's runs were not checked. Pages listed in `HELD` at the top of the script are skipped and print
`held <page>: <reason>`.

## 3. Commands against the code (the "exists" check)

Commands in `bash`, `powershell` and `console` blocks, and inline code that starts with `stack`, `TEM...` or a
`.ps1`/`.sh` name, are **not run**. Their names and options are looked up in the code on GitHub, on the branch each
repository deploys from (connectomes-deploy `main`, nornir and nornir-buildmanager `dev`, Viking `dev`, {term}`Sam2Trainer`
`master`). A change you made in a code repository counts only once it is pushed.

% check: skip-inline the messages below start with command names but are not commands
| Message | What it checked | Fix |
|---|---|---|
| `stack: 'nosuchstack' is neither a stack key nor a tool verb` | The first word after `stack.ps1` is a stack key in one of the four `stacks.psd1` registries, or a tool verb such as `doctor`, `certs`, `secrets`. | Use a stack key as `stack.ps1 list` shows it. |
| `stack viking-segmentation: no action 'restartt' (has ['build', 'config', ...])` | The action is in `stack.ps1`'s `$StackActions`. | Pick one from the list in the message. |
| `stack certs: no action 'nosuchaction' (has ['acme-eab', 'install-iis', ...])` | `certs` and `secrets` sub-actions. | Pick one from the list. |
| `stack secrets new: no stack 'nosuchstack'` | `secrets new <stack>` names a real stack. | Use the stack key. |
| `stack.ps1: no parameter -Tial` | Every `-Name` is in the script's `param()` block (aliases count). | Fix the spelling; read the script's `param()` block on GitHub. |
| `stack.ps1 -Images: 'nosuch' not in ['build', 'ghcr', 'load']` | A value given to a `[ValidateSet(...)]` parameter. | Use a listed value, or a `<placeholder>`. |
| `stack -Target: 'nosuchhost' is not a target in host/example.targets.psd1` | `-Target`, `-From`, `-To` values. | Use a target `stack.ps1 targets` shows, `all`, or `<target>`. |
| `rebuild-and-start.ps1 (via stack.ps1 viking-segmentation model): no parameter -NoSuchModelOption` | Parameters `stack.ps1 <stack> model` passes on to the stack's model script. | Check the model script's `param()` block. |
| `stack.ps1 -WhatIf: no SupportsShouldProcess` | `-WhatIf` or `-Confirm` on a script without `SupportsShouldProcess`, which would ignore them. | Drop the switch; if the script should have a dry run, ask its owner. |
| `TEMNoSuch: no nornir-buildmanager scripts/TEMNoSuch.sh` | A `TEM*` command has a script in nornir-buildmanager. | Use the name from [Run the TEM scripts](run-the-tem-scripts.md). |
| `TEMAlign: option -no-such-option is not a nornir-build or pipeline option` | The option is a `nornir-build` global option or a `Pipelines.xml` argument. | Fix the option; `nornir-build <Pipeline> --help` lists them. |
| `TEMAlign -start-at NoSuchStep: not a step of the chain ['CreateBlobFilter', ...]` | `-start-at` / `-stop-after` name a step in the script's chain, or its 1-based number. A step that appears twice needs `#1` or `#2`. | Pick a step from the list in the message. |
| `NoSuchScript.ps1: not found in ['jamesra/connectomes-deploy', ...]` | A `.ps1` or `.sh` exists by name in one of the listed repositories. | Fix the name; a renamed script also means the page's `sources:` is stale ([Find the pages a code change affects](find-the-pages-a-code-change-affects.md)). |
| `TEMAlign.sh: no option --no-such-flag` | A `--flag` given to a `.sh` script appears somewhere in that script's text. | Fix the flag. |
| `git clone https://github.com/jamesra/connectomes-docs.git -b nosuchbranch: repository or branch not found` | `git ls-remote` finds the repository and the `-b` branch. | Use the branch the repository works on. |
| `pytest marker 'nosuchmarker' not declared in nornir pytest.ini` | Each word in `pytest -m "..."` is a marker in nornir's `pytest.ini`. | Use a declared marker. |
| `soma_size.py: no option --no-such-option` | `python media/scripts/<name>.py --opt`: the option is an `add_argument` in that script. | Fix the option. Scripts outside `media/scripts/` are not checked. |
| `https://raw.githubusercontent.com/.../no-such-file.txt: HTTP 404` | A `curl` of a raw GitHub file answers HEAD with 200. | Fix the path or branch. |
| `nornir-docker/no-such-file.txt does not exist` | Any token containing `nornir-docker/<path>` (except a file the command creates) exists in nornir-docker. | Fix the path. |

A command the script has no rule for (Docker, `ssh`, `git -C`, `cd`) is not checked; `-v` lists it as
`-- not checked: ...`. `<placeholders>` and `$variables` are never checked, so write `-Target <target>` when the value
doesn't matter.

**When the page is right and the check is wrong**, for example a retired script named on purpose, put
`% check: skip <reason>` directly above the block, or `% check: skip-inline <reason>` directly above the paragraph or
table (it holds until the next blank line). Say the reason; reviewers read it. The table above carries one, because its
messages start with command names.

## 4. Runnable examples (the "run" check)

% check: skip-inline the messages quote marks and code
| Message | Cause | Fix |
|---|---|---|
| `python example has no '% check: run' or '% check: skip <reason>' line above it` | A `python`, `console` or `pycon` block, or a `{literalinclude}` with `:start-after:`, has no mark. Shown even with `--offline`. | Add `% check: run` on the line above the opening fence (blank lines between are allowed; indent it with the block inside a list). If the block can't run as a reader would, `% check: skip <reason>`. |
| `json does not parse: Illegal trailing comma before end of object: line 1 column 15 (char 14)` | Every `json` block must be valid JSON, marked or not. Shown even with `--offline`. | Fix the JSON. For JSON with `...` in it, use a `text` block. |
| `run: only python commands can run here: cd somewhere` | A `console` block marked `run` holds a line that is not `python ...`. Only `python`, `python -m pip install ...` and `python <script>` run. | Move other commands to a `bash` or `powershell` block, or mark the block `skip`. |
| `exit 1: 1 Python blocks as one session`, then up to 15 lines of the error | The page's `python` blocks, run in order as one script, failed. The page's `{download}` and `{literalinclude}` files are copied into the empty folder first. | Read the traceback lines under the message. The usual causes: a later block uses a name an earlier, skipped block defined; a package missing from the page's `pip install` line; a file the page doesn't offer. |
| `exit 1: python -m pip install ...` | A `pip install` in a `console` block failed. | Fix the package name. |
| `timed out: ...` | A command ran over 900 s. | Make the example smaller (fewer records, `$top=`). |

Runs happen only without `--offline` and `--no-runs`, so a page with `% check: run` passes those and can still fail in
the daily `examples` run. Printed
output is never compared with the page: counts grow as annotators trace.

## 5. RC1 records and URLs (the "rc1" check)

Only without `--offline`. Every literal `https://websvc.codepharm.net/RC1/OData/...` or `.../RC1/Export/...` URL on a
page is fetched (read-only; Motif exports never), and every `json` block marked `% check: odata <path>` is compared
key by key with that RC1 record.

% check: skip-inline the messages quote marks and code
| Message | Cause | Fix |
|---|---|---|
| `https://websvc.codepharm.net/RC1/OData/<set>: HTTP 404` | The URL on the page answers with an error. | Fix the URL; try it in a browser. A URL with `<` or `{` in it is not fetched, so write placeholders as `<ID>`. |
| `Locations(1457679).Z: page 113, RC1 '112'` | One key of the page's JSON differs from the live record. Numbers are compared to the page's decimal places; a string ending in `...)` is compared as a prefix. | Copy the live value. If annotators changed the record, choose a record that won't change, or drop the key. |
| `OData Locations(1): HTTP 404` | The record in the mark doesn't exist (deleted or merged). | Pick a live record and update the JSON. |
| `WARN RC1: https://websvc.codepharm.net/RC1/OData/ is unreachable (...)` | RC1 is down or unreachable from where you ran it. The RC1 URLs, records and the runs of pages that use RC1 are not checked; the check still passes. | Not your page. Tell the server's operator if it lasts; run the check again once RC1 answers. |

## 6. Failures that aren't about a page

% check: skip-inline the messages quote script output
| Message | Cause | Fix |
|---|---|---|
| `source: GitHub tree of jamesra/<repo>@<branch>: HTTP 403 (set GITHUB_TOKEN if rate-limited)` | GitHub's anonymous limit ran out while listing a repository. | Set `GITHUB_TOKEN` (step 1) and run again. |
| `source: jamesra/<repo>@<branch>: <path> not found` | A file the script itself reads (`stack.ps1`, a `stacks.psd1`, `nornir_buildmanager/build.py`) moved in its repository. | The script needs updating; tell the site's owner (Docs). |
| A Python traceback ending in `URLError` | No internet. | Connect; `--offline` still reads GitHub. |

## Check

Run the command from step 1 again. The last line ends `failures: 0`.

## Related

- [Add or change a page on this site](contribute-to-this-site.md): the marks and the whole check-before-push list.
- [Find the pages a code change affects](find-the-pages-a-code-change-affects.md): when a failure means the code moved.
