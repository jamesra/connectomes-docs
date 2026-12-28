"""Check that the commands and examples on the umbrella pages run, or at least name things that exist.

Every page under ``source/`` except ``reference/viking/`` (pulled from the Viking repo) is read. Three classes:

(a)+(b) **Run.** A ``python`` or ``console`` block, or a ``{literalinclude}`` snippet (``:start-after:``), marked
    with a MyST comment line ``% check: run`` right above it, is run as a reader would: per page, in a fresh
    virtual environment and an empty folder that holds the files the page offers ({download} and literalinclude
    targets). ``python -m pip install ...`` lines install into that environment, ``python <script> ...`` lines run,
    and the Python blocks run in order as one session (the reader's ``>>>`` prompt) after the console lines
    above them; a script line below a Python block runs at that point of the session. A
    non-zero exit fails the check. Printed output is not compared (the counts grow as annotators trace).
    Every such block must carry ``% check: run`` or ``% check: skip <reason>``; an unmarked one fails the check.
(b) **RC1, read-only.** Every literal ``https://websvc.codepharm.net/RC1/OData/...`` or ``.../RC1/Export/...`` URL on
    a page is fetched with GET (first 64 KiB only, 60 s timeout); a bare OData entity set gets ``$top=1``. Motif
    exports are never fetched. Other websvc URLs (the site root, installers) get HEAD. A ``json`` block marked
    ``% check: odata <path>`` (e.g. ``Locations(6735)``) is compared key by key with that RC1 record: numbers to
    the page's precision, strings ending in ``...)`` by prefix. Every ``json`` block must parse. RC1 unreachable
    (connection error, time-out or HTTP 5xx) only warns, so an RC1 outage does not stop the site publishing; then
    the runs of pages that use RC1 are skipped with a warning too. A 4xx or a wrong value fails.
(c) **Exists.** Lines in ``bash``/``powershell``/``console`` blocks and inline code spans that start with a known
    command are checked against the code on GitHub (default branches the deploy uses), not run:
    ``stack``/``stack.ps1`` (connectomes-deploy ``stack.ps1``: tool verbs, stack keys from all four registries,
    actions, ``certs``/``secrets`` sub-actions, parameter names, ``ValidateSet`` values, ``-Target`` keys of
    ``host/example.targets.psd1``); ``TEM*`` and ``CMP*`` (nornir-buildmanager ``scripts/<name>.sh`` exists, its options are
    nornir-build global options or ``Pipelines.xml`` arguments, ``-start-at``/``-stop-after`` steps are in the
    script's chain); ``nornir-build`` (each ``--then`` segment's pipeline is in ``Pipelines.xml`` or is a build.py
    command such as ``help``; options before the first pipeline are build.py root options, the others are that
    pipeline's ``Arguments`` or the file-level ones, matched exactly although argparse would accept a prefix;
    ``-start-at``/``-stop-after`` steps are in the chain; ``help <Pipeline>`` names a pipeline); any ``*.ps1`` (found by name in connectomes-deploy, nornir-docker, nornir-buildmanager, Viking
    dev and Sam2Trainer master, the repos the page's ``sources:`` name first; parameters and ``ValidateSet`` values from its ``param()``
    block, ``-WhatIf`` needs ``SupportsShouldProcess``; parameters ``stack.ps1 <stack> model`` forwards are checked against
    the stack's ``ModelScript``); any ``*.sh`` (found by name, ``--flags`` appear in it);
    ``git clone`` (repository and ``-b`` branch exist); ``curl`` of raw.githubusercontent.com (HEAD 200);
    ``pytest -m`` (markers declared in nornir ``pytest.ini``); ``python <media script> --opt`` (option is an
    ``add_argument``); ``nornir-docker/...`` paths (file exists). Not checked: anything needing a host, GPU,
    Windows GUI or credentials (Docker, systemd, ssh, Viking), argument values other than the above, and
    placeholders like ``<name>``. ``% check: skip <reason>`` above a block leaves it out; ``% check: skip-inline
    <reason>`` above a paragraph or table leaves out its inline code (e.g. names of retired scripts).

Usage: python scripts/check_examples.py [--offline] [--no-runs] [--only run|rc1|exists] [-v]
``--offline`` skips (b) and every page's runs (section c), not only those that need RC1. ``--no-runs`` skips only the runs (CI on every push; a daily job runs them). Set GITHUB_TOKEN to raise GitHub's API rate limit.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import venv
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

from script_deps import SCRIPTS, missing

SITE_ROOT = Path(__file__).resolve().parent.parent
SOURCE = SITE_ROOT / "source"
EXCLUDE = ("reference/viking/",)
#: Pages another agent holds; their blocks are checked once they are released (remove the entry then).
HELD = {
    "tutorials/build-your-first-volume.md": "held for review (2026-12-06)",
}

RC1 = "https://websvc.codepharm.net/RC1"
TIMEOUT = 60  # seconds per HTTP request or git/curl command: limit protecting the check from a hung server (provisional)
SUBPROCESS_TIMEOUT_S = 900  # seconds for one example-block command (clone, build): limit protecting the run (provisional)
PAGE_READ_LIMIT = 64 * 2**10  # bytes read of a page: enough for a motif match; the 64 KiB in the module docstring
PROBE_READ_LIMIT = 4 * 2**10  # bytes read when only the status matters
RECORD_READ_LIMIT = 8 * 2**20  # bytes: one OData record or raw source file; larger is not an example
TREE_READ_LIMIT = 32 * 2**20  # bytes: GitHub recursive tree listing of a whole repository
UA = {"User-Agent": "connectomes-docs-example-check"}

#: (owner/repo, branch) of the code the pages describe.
REPOS = {
    "deploy": ("jamesra/connectomes-deploy", "main"),
    "nornir": ("jamesra/nornir", "dev"),
    "buildmanager": ("jamesra/nornir-buildmanager", "dev"),
    "nornir-docker": ("jamesra/nornir-docker", "main"),
    "viking": ("jamesra/Viking", "dev"),
    "sam2": ("jamesra/Sam2SegmentationTrainer", "master"),
    "pyre": ("jamesra/nornir-pyre", "dev"),
}
STACK_REGISTRIES = [("deploy", "stacks.psd1"), ("viking", "deploy/stacks.psd1"),
                    ("nornir-docker", "dev-stacks.psd1"), ("sam2", "deploy/stacks.psd1")]
#: Script names that exist on a host only as links to a repo file.
SCRIPT_ALIASES = {
    "stack.ps1": ("deploy", "stack.ps1"),
    "stack.sh": ("deploy", "scripts/stack.sh"),
    # Initialize-NornirCursorWorkerLayout.ps1 links D:\Docker\Builds\nornir\build-nornir-images.ps1 to it.
    "build-nornir-images.ps1": ("nornir-docker", "docker-build.ps1"),
}
#: Repos searched for a *.ps1 / *.sh named on a page.
SCRIPT_REPOS = ["deploy", "nornir-docker", "buildmanager", "viking", "sam2", "nornir", "pyre"]
#: Prefix of a page's ``sources:`` entry -> repo key; a script name found in several repos prefers the page's repos.
SOURCE_PREFIX_REPOS = {"Viking": "viking", "Sam2Trainer": "sam2", "nornir-docker": "nornir-docker",
                       "connectomes-deploy": "deploy", "nornir-buildmanager": "buildmanager",
                       "nornir": "nornir", "nornir-pyre": "pyre"}
#: Repos named by the ``sources:`` of the page being checked (set by check_exists).
PAGE_REPOS: list[str] = []
RUN_LANGS = {"python", "console", "pycon"}
SHELL_LANGS = {"bash", "sh", "shell", "console", "powershell", "pwsh", "ps1"}
POWERSHELL_COMMON = {"verbose", "debug", "erroraction", "warningaction", "informationaction", "errorvariable",
                     "warningvariable", "outvariable", "outbuffer", "pipelinevariable"}


# --------------------------------------------------------------------------------------------------------- pages

@dataclass
class Block:
    page: str
    line: int
    kind: str  # "fence" or "literalinclude"
    lang: str
    body: list[str]
    options: dict[str, str] = field(default_factory=dict)
    arg: str = ""
    mark: str = ""  # text after "% check:", or ""


FENCE = re.compile(r"^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})\s*(?P<info>.*)$")
MARK = re.compile(r"^\s*%\s*check:\s*(?P<mark>.*?)\s*$")


def pages() -> list[Path]:
    out = []
    for p in sorted(SOURCE.rglob("*.md")):
        rel = p.relative_to(SOURCE).as_posix()
        if not rel.startswith(EXCLUDE):
            out.append(p)
    return out


def select_pages(names: list[str]) -> set[str]:
    """Resolve ``--page`` values (relative to ``source/``, or absolute) to the pages' ``source/``-relative names.

    Raises ``SystemExit`` with a message for a path that is not a checked page.
    """
    known = {p.relative_to(SOURCE).as_posix() for p in pages()}
    chosen: set[str] = set()
    for name in names:
        path = Path(name)
        try:
            rel = (path if path.is_absolute() else SOURCE / path).resolve().relative_to(SOURCE.resolve()).as_posix()
        except ValueError:
            raise SystemExit(f"--page {name}: not under {SOURCE}")
        if rel not in known:
            raise SystemExit(f"--page {name}: no such page (or excluded from checking): {rel}")
        chosen.add(rel)
    return chosen


def parse_blocks(path: Path) -> list[Block]:
    return parse_lines(path.relative_to(SOURCE).as_posix(), path.read_text(encoding="utf-8").splitlines(), 0)


def parse_lines(rel: str, lines: list[str], offset: int) -> list[Block]:
    blocks: list[Block] = []
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        fence, info, start = m["fence"], m["info"].strip(), i
        body = []
        i += 1
        while i < len(lines) and not re.match(rf"^\s*{re.escape(fence[0])}{{{len(fence)},}}\s*$", lines[i]):
            body.append(lines[i])
            i += 1
        i += 1
        prev = start - 1
        while prev >= 0 and not lines[prev].strip():
            prev -= 1
        mm = MARK.match(lines[prev]) if prev >= 0 else None
        mark = mm["mark"] if mm else ""
        line_no = offset + start + 1
        d = re.match(r"^\{(?P<name>[\w-]+)\}\s*(?P<arg>.*)$", info)
        if d and d["name"] != "literalinclude":
            # Directives may nest fences ({container}); scan their body as well.
            blocks += parse_lines(rel, body, line_no)
        elif d:
            options, rest = {}, []
            for b in body:
                om = re.match(r"^\s*:([\w-]+):\s*(.*)$", b)
                if om and not rest:
                    options[om[1]] = om[2].strip().strip('"').strip("'")
                else:
                    rest.append(b)
            blocks.append(Block(rel, line_no, "literalinclude", options.get("language", ""), rest, options,
                                d["arg"].strip(), mark))
        else:
            lang = info.split()[0].lower() if info else ""
            indent = len(m["indent"])
            blocks.append(Block(rel, line_no, "fence", lang,
                                [b if indent == 0 else b[indent:] if b[:indent].isspace() else b.lstrip() for b in body], mark=mark))
    return blocks


def strip_fences(text: str) -> str:
    """Page text without fenced blocks (for inline code spans and URLs in prose)."""
    return re.sub(r"(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1\s*$", "", text)


# --------------------------------------------------------------------------------------------------------- report

class Report:
    def __init__(self, verbose: bool):
        self.verbose = verbose
        self.failures: list[str] = []
        self.warnings: list[str] = []
        self.counts: dict[str, int] = {}
        self.rc1_down = False

    def ok(self, where: str, what: str, cls: str):
        self.counts[cls] = self.counts.get(cls, 0) + 1
        if self.verbose:
            print(f"  ok   {where}: {what}")

    def fail(self, where: str, what: str):
        self.failures.append(f"{where}: {what}")
        print(f"  FAIL {where}: {what}")

    def warn(self, where: str, what: str):
        """RC1 unavailable: reported, but does not fail the check."""
        self.warnings.append(f"{where}: {what}")
        print(f"  WARN {where}: {what}")

    def note(self, where: str, what: str):
        self.counts["unchecked"] = self.counts.get("unchecked", 0) + 1
        if self.verbose:
            print(f"  --   {where}: {what}")


# --------------------------------------------------------------------------------------------------------- http

def rc1_unavailable(status) -> bool:
    """True for a connection error or time-out (a message string) or an HTTP 5xx: the server, not the page."""
    return not isinstance(status, int) or status >= 500


def http(url: str, method: str = "GET", limit: int = PAGE_READ_LIMIT) -> tuple[int, bytes]:
    headers = dict(UA)
    if "api.github.com" in url and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(url, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, (r.read(limit) if method == "GET" else b"")
    except urllib.error.HTTPError as e:
        return e.code, b""


@cache
def raw(repo: str, path: str) -> str | None:
    name, branch = REPOS[repo]
    status, body = http(f"https://raw.githubusercontent.com/{name}/{branch}/{path}", limit=RECORD_READ_LIMIT)
    return body.decode("utf-8", "replace") if status == 200 else None


@cache
def tree(repo: str) -> list[str]:
    name, branch = REPOS[repo]
    status, body = http(f"https://api.github.com/repos/{name}/git/trees/{branch}?recursive=1", limit=TREE_READ_LIMIT)
    if status != 200:
        raise RuntimeError(f"GitHub tree of {name}@{branch}: HTTP {status} (set GITHUB_TOKEN if rate-limited)")
    return [t["path"] for t in json.loads(body)["tree"] if t["type"] == "blob"]


def need(repo: str, path: str) -> str:
    text = raw(repo, path)
    if text is None:
        raise RuntimeError(f"{REPOS[repo][0]}@{REPOS[repo][1]}: {path} not found")
    return text


# --------------------------------------------------------------------------------------------------------- (c) exists
GITHUB_ANCHOR = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/blob/([\w.-]+)/([^\s)#>`]+\.md)#([\w-]+)")


def github_anchors(markdown: str) -> set[str]:
    """The heading anchors GitHub gives a Markdown file."""
    found: set[str] = set()
    for heading in re.findall(r"(?m)^#{1,6}\s+(.*?)\s*#*\s*$", strip_fences(markdown)):
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
        n, unique = 0, slug
        while unique in found:
            n += 1
            unique = f"{slug}-{n}"
        found.add(unique)
    return found


def check_anchors(page: str, text: str, rep: Report):
    """Sphinx linkcheck cannot read GitHub's anchors (conf.py), so they are checked against the file's headings."""
    repos = {name_branch: key for key, name_branch in REPOS.items()}
    for name, branch, path, anchor in set(GITHUB_ANCHOR.findall(text)):
        key = repos.get((name, branch))
        target = raw(key, path) if key else None
        if key is None:
            rep.fail(page, f"anchor: {name}@{branch} is not in REPOS, so #{anchor} cannot be checked")
        elif target is None or anchor not in github_anchors(target):
            rep.fail(page, f"anchor: {path} in {name}@{branch} has no heading #{anchor}")
        else:
            rep.ok(page, f"{path}#{anchor}", "exists")


def ps_params(text: str) -> tuple[dict[str, list[str] | None], bool]:
    """Script-level param() names (lower case; aliases too) -> ValidateSet values or None; SupportsShouldProcess."""
    m = re.search(r"(?im)^\s*param\s*\(", text)
    if not m:
        return {}, False
    depth, i = 0, m.end() - 1
    for j in range(i, len(text)):
        depth += {"(": 1, ")": -1}.get(text[j], 0)
        if depth == 0:
            break
    body = text[i + 1:j]
    parts, depth, cur = [], 0, ""
    for ch in body:
        depth += {"(": 1, ")": -1, "[": 1, "]": -1, "{": 1, "}": -1}.get(ch, 0)
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    params: dict[str, list[str] | None] = {}
    for part in parts:
        part = re.sub(r"(?m)#.*$", "", part)
        vs = re.search(r"\[ValidateSet\(([^)]*)\)\]", part, re.I)
        values = [v.lower() for v in re.findall(r"'([^']*)'|\"([^\"]*)\"", vs[1]) for v in v if v] if vs else None
        aliases = re.findall(r"\[Alias\(([^)]*)\)\]", part, re.I)
        bare = part
        while re.search(r"\[[^\[\]]*\]", bare):
            bare = re.sub(r"\[[^\[\]]*\]", "", bare)  # attributes and types, e.g. [Parameter(Mandatory = $true)]
        names = re.findall(r"\$(\w+)", bare)
        if not names:
            continue
        for n in [names[0]] + [a for al in aliases for a in re.findall(r"'([^']+)'", al)]:
            params[n.lower()] = values
    should = bool(re.search(r"SupportsShouldProcess\s*(=\s*\$true)?", text[:m.start()], re.I))
    return params, should


def check_ps_args(where: str, name: str, text: str, args: list[str], rep: Report):
    params, should = ps_params(text)
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            break
        if re.match(r"^-[A-Za-z]\w*:?$", a):
            p = a[1:].rstrip(":").lower()
            if p in ("whatif", "confirm"):
                (rep.ok if should else rep.fail)(where, f"{name} {a}" + ("" if should else ": no SupportsShouldProcess"),
                                                 *(("exists",) if should else ()))
            elif p in POWERSHELL_COMMON:
                rep.ok(where, f"{name} {a}", "exists")
            elif p not in params:
                rep.fail(where, f"{name}: no parameter {a}")
            else:
                vals = params[p]
                if vals is not None and i + 1 < len(args) and not placeholder(args[i + 1]):
                    v = args[i + 1].lower()
                    (rep.ok(where, f"{name} {a} {v}", "exists") if v in vals
                     else rep.fail(where, f"{name} {a}: '{args[i + 1]}' not in {vals}"))
                else:
                    rep.ok(where, f"{name} {a}", "exists")
                if i + 1 < len(args) and not args[i + 1].startswith("-") and not switch(text, p):
                    i += 1
        i += 1


def switch(text: str, p: str) -> bool:
    return bool(re.search(rf"\[switch\]\s*\${p}\b", text, re.I))


def placeholder(a: str) -> bool:
    return a.startswith("<") or a in ("...", "…") or a.startswith("$")


@cache
def stack_model():
    text = need("deploy", "stack.ps1")
    tools = re.findall(r"'([\w-]+)'", re.search(r"\$ToolVerbs\s*=\s*@\(([^)]*)\)", text)[1])
    actions = re.findall(r"'([\w-]+)'", re.search(r"\$StackActions\s*=\s*@\(([^)]*)\)", text)[1])

    def sub_actions(func: str) -> set[str]:
        body = re.search(rf"(?ms)^function {func}\b.*?^\}}", text)[0]  # ends at the first column-0 brace
        found = set(re.findall(r"(?m)^\s*'([\w-]+)'\s*\{", body))
        for grp in re.findall(r"\$_ -in ([^}]+)\}", body):
            found |= set(re.findall(r"'([\w-]+)'", grp))
        return found

    certs = sub_actions("Invoke-CertsTool")
    sec = re.search(r"(?ms)^\s*'secrets'\s*\{.*?default", text)[0]
    secrets = set(re.findall(r"'([\w-]+)'\s*\{", sec)) | set(re.findall(r"'([\w-]+)'", "".join(
        re.findall(r"\$_ -in ([^}]+)\}", sec))))
    secrets.discard("secrets")
    stacks = set()
    for repo, path in STACK_REGISTRIES:
        reg = need(repo, path)
        stacks |= set(re.findall(r"(?m)^\s{8}'([\w-]+)'\s*=\s*@\{", reg))
    targets = set(re.findall(r"(?m)^\s{8}([\w-]+)\s*=\s*@\{", need("deploy", "host/example.targets.psd1")))
    return text, set(tools), set(actions), certs, secrets, stacks, targets


def check_model_script(where: str, pos: list[str], args: list[str], rep: Report):
    """Check parameters that `stack.ps1 <stack> model` forwards against that stack's ModelScript."""
    key = next((t for t in pos if t != "model"), "")
    for repo, path in STACK_REGISTRIES:
        m = re.search(rf"(?ms)^\s{{8}}'{re.escape(key)}'\s*=\s*@\{{(.*?)^\s{{8}}\}}", need(repo, path))
        script = re.search(r"ModelScript\s*=\s*'([^']+)'", m[1]) if m else None
        if script:
            text = need(repo, script[1])
            check_ps_args(where, f"{script[1].split('/')[-1]} (via stack.ps1 {key} model)", text, args, rep)
            return
    rep.fail(where, f"stack {key} model: the stack has no ModelScript to take {args}")


def check_stack(where: str, args: list[str], rep: Report):
    text, tools, actions, certs, secrets, stacks, targets = stack_model()
    pos, named, i = [], [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            break
        if a.startswith("-") and len(a) > 1:
            named.append(a)
            if i + 1 < len(args) and not args[i + 1].startswith("-") and not switch(text, a[1:]):
                named.append(args[i + 1])
                p, v = a[1:].lower(), args[i + 1]
                if p in ("target", "from", "to") and not placeholder(v):
                    ok = v in targets or v == "all" and p == "target" or v == "local" and p in ("from", "to")
                    (rep.ok(where, f"stack {a} {v}", "exists") if ok
                     else rep.fail(where, f"stack {a}: '{v}' is not a target in host/example.targets.psd1"))
                i += 1
        else:
            pos.append(a)
        i += 1
    forwarded: list[str] = []
    if "model" in pos[:2]:
        # `model` passes parameters stack.ps1 does not declare on to the stack's ModelScript (ValueFromRemainingArguments).
        own = ps_params(text)[0]
        mine, k = [], 0
        while k < len(named):
            n = named[k]
            group = [n] + ([named[k + 1]] if k + 1 < len(named) and not named[k + 1].startswith("-") else [])
            k += len(group)
            known = n[1:].rstrip(":").lower() in own or n[1:].lower() in POWERSHELL_COMMON | {"whatif", "confirm"}
            (mine if known else forwarded).extend(group)
        named = mine
    check_ps_args(where, "stack.ps1", text, named, rep)
    if forwarded:
        check_model_script(where, pos, forwarded, rep)
    if not pos or placeholder(pos[0]):
        return
    if len(pos) > 1 and pos[0] in actions and (pos[1] in stacks or pos[1] == "all"):
        pos[0], pos[1] = pos[1], pos[0]  # stack.ps1 takes stack and action in either order
    first = pos[0]
    act = pos[1] if len(pos) > 1 else ""
    if first in tools:
        valid = {"certs": certs, "secrets": secrets}.get(first)
        if valid is not None and act and not placeholder(act):
            (rep.ok(where, f"stack {first} {act}", "exists") if act in valid
             else rep.fail(where, f"stack {first}: no action '{act}' (has {sorted(valid)})"))
            if first == "secrets" and act == "new" and len(pos) > 2 and not placeholder(pos[2]):
                (rep.ok(where, f"stack secrets new {pos[2]}", "exists") if pos[2] in stacks
                 else rep.fail(where, f"stack secrets new: no stack '{pos[2]}'"))
        else:
            rep.ok(where, f"stack {first}", "exists")
    elif first in stacks or first == "all":
        if act and not placeholder(act) and act not in actions:
            rep.fail(where, f"stack {first}: no action '{act}' (has {actions and sorted(actions)})")
        else:
            rep.ok(where, f"stack {first} {act}".strip(), "exists")
    else:
        rep.fail(where, f"stack: '{first}' is neither a stack key nor a tool verb")


@cache
def tem_model():
    build = need("buildmanager", "nornir_buildmanager/build.py")
    pipelines = need("buildmanager", "nornir_buildmanager/config/Pipelines.xml")
    flags = set(re.findall(r"add_argument\(\s*'(-[\w-]+)'", build)) | set(re.findall(r'flag="(-[\w-]+)"', pipelines))
    return flags


def check_tem(where: str, cmd: str, args: list[str], rep: Report):
    script = raw("buildmanager", f"scripts/{cmd}.sh")
    if script is None:
        rep.fail(where, f"{cmd}: no nornir-buildmanager scripts/{cmd}.sh")
        return
    rep.ok(where, cmd, "exists")
    flags = tem_model()
    chain = re.findall(r"(?:-m nornir_buildmanager.*?\"\$VOLUME_DIR\"\s*\\\s*\n\s*|--then )([A-Z]\w+)", script, re.S)
    for i, a in enumerate(args):
        if not a.startswith("-") or re.match(r"^-\d", a):
            continue
        if a not in flags:
            rep.fail(where, f"{cmd}: option {a} is not a nornir-build or pipeline option")
            continue
        rep.ok(where, f"{cmd} {a}", "exists")
        if a in ("-start-at", "-stop-after") and i + 1 < len(args):
            check_step(where, cmd, a, args[i + 1], chain, rep)


def check_step(where: str, cmd: str, opt: str, step: str, chain: list[str], rep: Report):
    """``-start-at``/``-stop-after`` STEP: a 1-based number, Name#k, or a Name the chain has once (names ignore case)."""
    if placeholder(step) or not chain:
        return
    m = re.match(r"^(\w+?)(?:#(\d+))?$", step)
    if step.isdigit():
        good = 1 <= int(step) <= len(chain)
    elif m:
        count, k = [c.lower() for c in chain].count(m[1].lower()), int(m[2] or 0)
        good = count > 0 and (1 <= k <= count if m[2] else count == 1)
    else:
        good = False
    (rep.ok(where, f"{cmd} {opt} {step}", "exists") if good
     else rep.fail(where, f"{cmd} {opt} {step}: not a step of the chain {chain}"))


@cache
def nornir_build_model():
    """nornir-build's commands and options, from build.py and Pipelines.xml (as build.py builds its parsers)."""
    build = need("buildmanager", "nornir_buildmanager/build.py")
    xml = ElementTree.fromstring(need("buildmanager", "nornir_buildmanager/config/Pipelines.xml").lstrip("﻿"))

    def flags(elem) -> set[str]:  # an Argument's flag attribute is a comma-separated list
        return {f.strip() for a in elem.findall("Arguments/Argument") for f in a.get("flag", "").split(",")
                if f.strip().startswith("-")}

    def frozen(name: str) -> set[str]:
        return set(re.findall(r"'(-[\w-]+)'", re.search(rf"{name}\s*=\s*frozenset\(\{{([^}}]*)\}}\)", build)[1]))

    pipelines = {p.get("Name"): flags(p) | flags(xml) for p in xml.findall("Pipeline")}  # file-level Arguments: all
    utilities = set(re.findall(r"'(\w+)'", re.search(r"commands = \[([^\]]*)\]", build)[1]))  # help, RecoverLinks, ...
    util_flags = {f for call in re.findall(r"add_argument\(([^)]*)", build) for f in re.findall(r"'(-[\w-]+)'", call)}
    return pipelines, frozen("_ROOT_FLAGS_NO_VALUE"), frozen("_ROOT_FLAGS_WITH_VALUE"), utilities, util_flags


def check_nornir_build(where: str, args: list[str], rep: Report):
    """``nornir-build [root options] <Pipeline> <volume> [-Option value ...] [--then <Pipeline> [-Option ...]]...``"""
    pipelines, no_value, with_value, utilities, util_flags = nornir_build_model()
    root, helps = no_value | with_value, {"-h", "--help"}
    segments: list[list[str]] = [[]]
    for a in args:
        segments.append([]) if a == "--then" else segments[-1].append(a)
    steps, first, i = [], segments[0], 0
    while i < len(first) and first[i].startswith("-"):  # root options come before the pipeline name
        a = first[i]
        (rep.ok(where, f"nornir-build {a}", "exists") if a in root | helps
         else rep.fail(where, f"nornir-build: {a} is not a root option (has {sorted(root)})"))
        if a in with_value and i + 1 < len(first):
            if a in ("-start-at", "-stop-after"):
                steps.append((a, first[i + 1]))
            i += 1
        i += 1
    segments[0] = first[i:]
    commands = pipelines.keys() | utilities
    if len(segments[0]) > 1 and segments[0][0] not in commands and segments[0][1] in commands:
        segments[0][:2] = segments[0][1::-1]  # build.py also takes <volume> <Pipeline>
    names = []
    for seg in segments:
        if not seg or placeholder(seg[0]):
            continue
        name = seg[0]
        names.append(name)
        if name == "help":
            if len(seg) > 1 and not placeholder(seg[1]):
                (rep.ok(where, f"nornir-build help {seg[1]}", "exists") if seg[1] in commands
                 else rep.fail(where, f"nornir-build help: no pipeline '{seg[1]}' in Pipelines.xml"))
            continue
        if name in utilities:
            valid = util_flags
        elif name in pipelines:
            valid = pipelines[name]
        else:
            near = [p for p in pipelines if p.lower() == name.lower()]
            rep.fail(where, f"nornir-build: no pipeline '{name}' in Pipelines.xml" + (f" (did you mean {near[0]}?)"
                                                                                       if near else ""))
            continue
        rep.ok(where, f"nornir-build {name}", "exists")
        for a in seg[1:]:
            if not a.startswith("-") or re.match(r"^-\d", a) or a in helps:
                continue
            if a in valid:
                rep.ok(where, f"nornir-build {name} {a}", "exists")
            elif a in root:
                rep.fail(where, f"nornir-build {name}: {a} is a root option; it goes before the first pipeline name")
            else:
                rep.fail(where, f"nornir-build {name}: no option {a} (has {sorted(valid)})")
    for opt, step in steps:
        check_step(where, "nornir-build", opt, step, names, rep)


def find_script(name: str, hint: str) -> tuple[str, str] | None:
    if name in SCRIPT_ALIASES:
        return SCRIPT_ALIASES[name]
    hint = hint.replace("\\", "/").lstrip("./")
    for repo in PAGE_REPOS + [r for r in SCRIPT_REPOS if r not in PAGE_REPOS]:
        hits = [p for p in tree(repo) if p.split("/")[-1].lower() == name.lower()]
        if len(hits) > 1:
            hits = [p for p in hits if hint.lower().endswith(p.lower()) or p.count("/") == 0] or hits
        if hits:
            return repo, hits[0]
    return None


def check_script(where: str, token: str, args: list[str], rep: Report):
    name = re.split(r"[\\/]", token)[-1]
    if name.lower() == "activate.ps1":  # a Python virtual environment's own script, not one of ours
        rep.note(where, token)
        return
    found = find_script(name, token)
    if not found:
        rep.fail(where, f"{name}: not found in {[REPOS[r][0] for r in SCRIPT_REPOS]}")
        return
    text = need(*found)
    rep.ok(where, f"{name} -> {REPOS[found[0]][0]}/{found[1]}", "exists")
    if name.endswith(".ps1"):
        check_ps_args(where, name, text, args, rep)
    else:
        for a in args:
            if a.startswith("--") and len(a) > 2:
                (rep.ok(where, f"{name} {a}", "exists") if a in text else rep.fail(where, f"{name}: no option {a}"))


def check_git_clone(where: str, args: list[str], rep: Report):
    url = next((a for a in args if a.startswith("https://")), None)
    branch = args[args.index("-b") + 1] if "-b" in args else None
    if not url:
        return
    cmd = ["git", "ls-remote", "--heads", url] + ([branch] if branch else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT)
    if r.returncode != 0 or (branch and not r.stdout.strip()):
        rep.fail(where, f"git clone {url}" + (f" -b {branch}" if branch else "") + ": repository or branch not found")
    else:
        rep.ok(where, f"git clone {url} {branch or ''}".strip(), "exists")


def check_pytest(where: str, args: list[str], rep: Report):
    if "-m" not in args:
        return
    expr = args[args.index("-m") + 1]
    ini = need("nornir", "pytest.ini")
    declared = set(re.findall(r"(?m)^\s+(\w+):", ini.split("markers", 1)[1]))
    for name in set(re.findall(r"\w+", expr)) - {"not", "and", "or"}:
        (rep.ok(where, f"pytest marker {name}", "exists") if name in declared
         else rep.fail(where, f"pytest marker '{name}' not declared in nornir pytest.ini"))


def check_media_python(where: str, args: list[str], rep: Report):
    # The page may name the script bare (soma_size.py) or by its repo path (media/scripts/soma_size.py).
    name = Path(args[0]).name
    script = SITE_ROOT / "media" / "scripts" / name
    if not script.is_file():
        return
    text = script.read_text(encoding="utf-8")
    for a in args[1:]:
        if a.startswith("--"):
            (rep.ok(where, f"{name} {a}", "exists") if re.search(rf"add_argument\(\s*\"{a}\"", text)
             else rep.fail(where, f"{name}: no option {a}"))


def split_commands(line: str) -> list[str]:
    out, cur, q = [], "", ""
    i = 0
    while i < len(line):
        ch = line[i]
        if q:
            q = "" if ch == q else q
        elif ch in "'\"":
            q = ch
        elif line.startswith(("&&", "||"), i) or ch in "|;":
            out.append(cur)
            cur = ""
            i += 2 if line.startswith(("&&", "||"), i) else 1
            continue
        elif ch == "#" and (i == 0 or line[i - 1].isspace()):
            break
        cur += ch
        i += 1
    out.append(cur)
    return [c.strip() for c in out if c.strip()]


def tokens(cmd: str) -> list[str]:
    lex = shlex.shlex(cmd, posix=False, punctuation_chars=False)
    lex.whitespace_split, lex.commenters = True, ""
    try:
        toks = [t[1:-1] if len(t) > 1 and t[0] == t[-1] and t[0] in "'\"" else t for t in lex]
    except ValueError:
        toks = cmd.split()
    return [t.strip("[]") for t in toks if t.strip("[]")]


def check_command(where: str, cmd: str, rep: Report, inline: bool = False) -> bool:
    """Check one command line; returns False when no rule applies (only reported for blocks)."""
    toks = tokens(cmd)
    while toks and (toks[0] in ("sudo", "&", ".", "bash", "sh", "exec") or toks[0] == "pwsh"
                    or toks[0].startswith("-") and toks[0] in ("-File", "-NoProfile", "-NoLogo")):
        toks = toks[1:]
    while toks and re.match(r"^[A-Za-z_]\w*=", toks[0]):
        toks = toks[1:]
    if not toks:
        return True
    head = toks[0]
    base = re.split(r"[\\/]", head)[-1]
    positional = [t for t in toks[1:] if not t.startswith("-")]
    for t in toks:
        m = re.search(r"nornir-docker[\\/]([\w./\\-]+)", t)
        creates = base in ("New-Item", "ni", "mkdir", "touch") or (
            base in ("cp", "Copy-Item", "copy", "mv", "Move-Item", "ln") and positional and t == positional[-1])
        if m and not placeholder(t) and not creates:
            p = m[1].replace("\\", "/")
            (rep.ok(where, f"nornir-docker/{p}", "exists") if p in tree("nornir-docker")
             else rep.fail(where, f"nornir-docker/{p} does not exist"))
    if base in ("stack", "stack.ps1", "stack.sh"):
        check_stack(where, toks[1:], rep)
    elif re.match(r"^(?:TEM|CMP)[A-Z]\w*$", base):
        check_tem(where, base, toks[1:], rep)
    elif base == "nornir-build":
        check_nornir_build(where, toks[1:], rep)
    elif base.endswith((".ps1", ".sh")) and not placeholder(base):
        check_script(where, head, toks[1:], rep)
    elif base == "git" and len(toks) > 1 and toks[1] == "clone":
        check_git_clone(where, toks[2:], rep)
    elif base == "curl":
        for u in (t for t in toks if t.startswith("https://raw.githubusercontent.com/")):
            s, _ = http(u, "HEAD")
            (rep.ok(where, u, "exists") if s == 200 else rep.fail(where, f"{u}: HTTP {s}"))
    elif base == "pytest":
        check_pytest(where, toks[1:], rep)
    elif base == "python" and len(toks) > 1 and toks[1].endswith(".py"):
        check_media_python(where, toks[1:], rep)
    else:
        if not inline:
            rep.note(where, f"not checked: {cmd}")
        return False
    return True


def logical_lines(body: list[str]) -> list[str]:
    out, cur = [], ""
    for line in body:
        s = line.rstrip()
        if s.endswith(("\\", "`")) and not s.endswith("\\\\"):
            cur += s[:-1] + " "
            continue
        out.append(cur + s)
        cur = ""
    if cur:
        out.append(cur)
    return [re.sub(r"^\s*(\$|PS [^>]*>|>)\s+", "", l) for l in out if l.strip()]


INLINE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
INLINE_HEADS = re.compile(r"^(?:pwsh\s+(?:-File\s+)?)?(?:\S*[\\/])?(stack(?:\.ps1)?\s|(?:TEM|CMP)[A-Z]\w*\s|nornir-build\s+(?:[-A-Z<]|help\s)|[\w.-]+\.(?:ps1|sh)\b)")


def page_repos(text: str) -> list[str]:
    """Repo keys named by the page's front-matter ``sources:`` list, in order."""
    m = re.match(r"(?s)---\n(.*?)\n---", text)
    out: list[str] = []
    for src in re.findall(r'(?m)^\s+-\s+"?([\w.-]+):', m[1] if m else ""):
        repo = SOURCE_PREFIX_REPOS.get(src)
        if repo and repo not in out:
            out.append(repo)
    return out


def check_exists(blocks: dict[str, list[Block]], texts: dict[str, str], rep: Report):
    print("(c) commands against the code on GitHub")
    for page, bl in blocks.items():
        PAGE_REPOS[:] = page_repos(texts[page])
        check_anchors(page, texts[page], rep)
        for b in bl:
            if b.kind != "fence" or b.lang not in SHELL_LANGS or b.mark.startswith("skip"):
                continue
            for line in logical_lines(b.body):
                for cmd in split_commands(line):
                    if b.lang == "console" and cmd.startswith("python") and b.mark == "run":
                        continue  # run by (a)/(b)
                    check_command(f"{page}:{b.line}", cmd, rep)
        skipping = False
        for line in strip_fences(texts[page]).splitlines():
            mm = MARK.match(line)
            if mm and mm["mark"].startswith("skip-inline"):
                skipping = True  # until the end of the paragraph or table
            skipping = skipping and bool(line.strip())
            if skipping:
                continue
            for m in INLINE.finditer(line):
                code = m[1].strip()
                if INLINE_HEADS.match(code + " "):
                    check_command(f"{page} (inline)", code, rep, inline=True)


# --------------------------------------------------------------------------------------------------------- (b) RC1

URL = re.compile(r"https://websvc\.codepharm\.net/[^\s`<>\"'\]]*")


def clean_url(u: str) -> str:
    u = u.rstrip(".,;:")
    while u.endswith(")") and u.count(")") > u.count("("):
        u = u[:-1]
    return u


def safe_http(url: str, method: str = "GET", limit: int = PAGE_READ_LIMIT):
    """The HTTP status, or the error message when no answer came."""
    try:
        return http(url, method, limit)[0]
    except OSError as e:
        return str(e)


def check_rc1(blocks: dict[str, list[Block]], texts: dict[str, str], rep: Report):
    print("(b) RC1 OData and Export, read-only")
    try:
        s, _ = http(f"{RC1}/OData/", limit=PROBE_READ_LIMIT)
    except OSError as e:
        s = str(e)
    if s != 200:
        rep.rc1_down = True
        rep.warn("RC1", f"{RC1}/OData/ is unreachable ({s}); the RC1 URLs, records and the runs of pages that use "
                        "RC1 are not checked")
        return False
    urls: dict[str, str] = {}
    for page, text in texts.items():
        for m in URL.finditer(text):
            u = clean_url(m[0])
            if text[m.end():m.end() + 1] in ("<", "{"):
                continue  # a template such as .../Network/<format>?...; the URL pattern stops at the placeholder
            if "<" not in u and "{" not in u:
                urls.setdefault(u, page)
    for u, page in sorted(urls.items()):
        path = urllib.parse.urlsplit(u).path
        if "motif" in u.lower():
            rep.note(page, f"Motif export not fetched: {u}")
            continue
        if path.startswith("/RC1/OData/") or path.startswith("/RC1/Export/"):
            get = u
            if re.fullmatch(r"/RC1/OData/\w+", path) and "?" not in u:
                get = u + "?$top=1"
            fetch = urllib.parse.quote(get, safe=":/?&=$(),%")
            s = safe_http(fetch)
        elif re.search(r"\.(exe|zip|msi|nupkg)$", path):
            s = safe_http(u, "HEAD")
        else:
            s = safe_http(u, limit=PROBE_READ_LIMIT)
        if s == 200:
            rep.ok(page, u, "rc1")
        elif rc1_unavailable(s):
            rep.warn(page, f"{u}: {s} (server unavailable, not checked)")
        else:
            rep.fail(page, f"{u}: HTTP {s}")
    for page, bl in blocks.items():
        for b in bl:
            if b.lang == "json" and b.mark.startswith("odata "):
                compare_record(f"{page}:{b.line}", b, b.mark.split(None, 1)[1], rep)
    return True


def same_prefix(page: str, live: str) -> bool:
    """The page's shortened text starts the live one; numbers agree to the page's decimal places."""
    tok = re.compile(r"-?\d+(?:\.\d+)?|[A-Za-z]+|[^\s\w]")
    p, l = tok.findall(page), tok.findall(live)
    if len(l) < len(p):
        return False
    for a, b in zip(p, l):
        if re.fullmatch(r"-?\d+(?:\.\d+)?", a):
            places = len(a.split(".")[1]) if "." in a else 0
            if not re.fullmatch(r"-?\d+(?:\.\d+)?", b) or round(float(b), places) != float(a):
                return False
        elif a != b:
            return False
    return True


def compare_record(where: str, b: Block, path: str, rep: Report):
    text = "\n".join(b.body)
    page_rec = json.loads(text)
    try:
        s, body = http(urllib.parse.quote(f"{RC1}/OData/{path}", safe=":/?&=$(),%"), limit=RECORD_READ_LIMIT)  # whole record
    except OSError as e:
        s, body = str(e), b""
    if s != 200:
        (rep.warn(where, f"OData {path}: {s} (server unavailable, not checked)") if rc1_unavailable(s)
         else rep.fail(where, f"OData {path}: HTTP {s}"))
        return
    live = json.loads(body)
    for k, v in page_rec.items():
        lv = live.get(k, "<missing>")
        if isinstance(lv, dict) and "Geometry" in lv:
            lv = lv["Geometry"].get("WellKnownText")  # OData spatial value; the page shows its WKT
        if isinstance(v, str) and re.search(r"\.\.\.\)*$", v):  # shortened on the page
            good = isinstance(lv, str) and same_prefix(re.sub(r",?\s*\.\.\.\)*$", "", v), lv)
        elif isinstance(v, float):
            places = len(re.search(rf'"{k}":\s*-?\d+\.(\d+)', text)[1])
            good = isinstance(lv, (int, float)) and round(lv, places) == v
        else:
            good = lv == v
        (rep.ok(where, f"{path}.{k} = {v}", "rc1") if good
         else rep.fail(where, f"{path}.{k}: page {v!r}, RC1 {str(lv)[:80]!r}"))


# --------------------------------------------------------------------------------------------------------- (a) run

def snippet(b: Block) -> str:
    src = (SOURCE / b.page).parent / b.arg
    text = src.read_text(encoding="utf-8")
    o = b.options
    if "start-after" in o:
        text = text.split(o["start-after"], 1)[1].split("\n", 1)[1]
    if "end-before" in o:
        text = text.split(o["end-before"], 1)[0]
        text = text[:text.rfind("\n") + 1] if "\n" in text else text
    if "dedent" in o:
        n = int(o["dedent"])
        text = "\n".join(l[n:] if l[:n].isspace() else l.lstrip() for l in text.splitlines())
    return text


def check_run(blocks: dict[str, list[Block]], texts: dict[str, str], rep: Report, offline: bool):
    print("(a) runnable examples")
    for page, bl in blocks.items():
        for b in bl:
            runnable = (b.kind == "fence" and b.lang in RUN_LANGS) or (
                b.kind == "literalinclude" and b.lang == "python" and "start-after" in b.options)
            if runnable and not b.mark:
                rep.fail(f"{page}:{b.line}", f"{b.lang} example has no '% check: run' or '% check: skip <reason>' "
                                             "line above it")
            if b.lang == "json":
                try:
                    json.loads("\n".join(b.body))
                    rep.ok(f"{page}:{b.line}", "json parses", "run")
                except ValueError as e:
                    rep.fail(f"{page}:{b.line}", f"json does not parse: {e}")
        run = [b for b in bl if b.mark == "run"]
        if not run:
            continue
        if offline:
            rep.note(page, "runs skipped (--offline or --no-runs)")
            continue
        if rep.rc1_down and RC1 in texts[page]:
            rep.warn(page, "runs skipped: RC1 is unreachable")
            continue
        run_page(page, run, texts[page], rep)


#: A script line inside a page's Python session; a failure ends the session with the script's own exit code.
SCRIPT_STEP = """import subprocess, sys
sys.stdout.flush()
_code = subprocess.run([sys.executable, *{args!r}]).returncode
if _code:
    sys.exit(_code)"""


def run_page(page: str, run: list[Block], text: str, rep: Report):
    work = Path(tempfile.mkdtemp(prefix="docs-example-"))
    try:
        env_dir = work / ".venv"
        venv.EnvBuilder(with_pip=True).create(env_dir)
        py = env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        here = (SOURCE / page).parent
        offered = re.findall(r"\{download\}`[^`<]*<([^>]+)>`", text) + [b.arg for b in run if b.kind == "literalinclude"]
        offered += re.findall(r"```\{literalinclude\}\s+(\S+)", text)
        for f in set(offered):
            shutil.copy2(here / f, work / Path(f).name)
        # The files those scripts import; the built page offers them too (source/_ext/scriptdeps.py).
        needed = missing(Path(f).name for f in offered if (SCRIPTS / Path(f).name).is_file())
        for name in needed:
            shutil.copy2(SCRIPTS / name, work / name)
        if "corrected_positions.py" in needed or any(Path(f).name == "corrected_positions.py" for f in offered):
            # These scripts read the correction service.
            if not os.environ.get("VIKING_CORRECTIONS_URL"):
                rep.note(page, "runs skipped: VIKING_CORRECTIONS_URL is not set")
                return
        env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8", PIP_DISABLE_PIP_VERSION_CHECK="1")
        env.pop("GITHUB_TOKEN", None)  # page examples never need it
        session: list[str] = []
        for b in run:
            where = f"{page}:{b.line}"
            if b.kind == "literalinclude" or b.lang == "python":
                session.append(snippet(b) if b.kind == "literalinclude" else "\n".join(b.body))
                continue
            for line in logical_lines(b.body):
                toks = tokens(line)
                if toks == ["python"]:
                    continue  # starts the >>> session that the python blocks run in
                if toks[0] != "python":
                    rep.fail(where, f"run: only python commands can run here: {line}")
                    continue
                if toks[1:3] == ["-m", "pip"]:
                    toks = toks[:3] + ["-q"] + toks[3:]
                elif session:
                    # Below a Python block: it runs at this point of the session, as the reader does it.
                    session.append(SCRIPT_STEP.format(args=toks[1:]))
                    continue
                if not proc(where, [str(py)] + toks[1:], work, env, line, rep):
                    rep.warn(page, "later runs skipped: they need what RC1 did not send")
                    return
        if session:
            script = work / "_page_session.py"
            script.write_text("\n\n".join(session), encoding="utf-8")
            proc(page, [str(py), "-X", "faulthandler", script.name], work, env,
                 f"{len(session)} steps as one session", rep)
    finally:
        shutil.rmtree(work, ignore_errors=True)


# A run that failed because RC1 did not answer: a time-out, refused connection or HTTP 5xx from websvc.
RC1_OUTAGE = re.compile(r"(websvc\.codepharm\.net[^\n]*(timed out|Timeout|Connection(Error| refused| reset)|"
                        r"Max retries|HTTP Error 5\d\d|\b50[0234]\b))|((timed out|Connection(Error| refused| reset)|"
                        r"Max retries|HTTP Error 5\d\d|\b5\d\d Server Error)[^\n]*websvc\.codepharm\.net)|"
                        # urllib names no host when the TLS connection is dropped; the examples only call RC1.
                        r"UNEXPECTED_EOF_WHILE_READING|SSLEOFError")


def proc(where: str, cmd: list[str], cwd: Path, env: dict, label: str, rep: Report):
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=SUBPROCESS_TIMEOUT_S,
                           encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        rep.fail(where, f"timed out: {label}")
        return
    if r.returncode != 0:
        tail = "\n".join((r.stderr or r.stdout).strip().splitlines()[-15:])
        if RC1_OUTAGE.search(tail):
            rep.warn(where, f"exit {r.returncode}: {label}: RC1 did not answer (not checked)\n{tail}")
            return False
        if r.returncode == -signal.SIGILL:
            # A compiled package using an instruction this runner's processor lacks: runners differ.
            rep.warn(where, f"illegal instruction on this processor (not checked): {label}\n{tail}")
            return False
        rep.fail(where, f"exit {r.returncode}: {label}\n{tail}")
    else:
        rep.ok(where, label, "run")
    return True


# --------------------------------------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--offline", action="store_true", help="skip RC1 requests and every page's runs")
    ap.add_argument("--no-runs", action="store_true",
                    help="check commands and RC1 URLs and records, but run no page examples (CI on every push)")
    ap.add_argument("--only", choices=("run", "rc1", "exists"))
    ap.add_argument("--page", action="append", default=[], metavar="PATH",
                    help="check only this page (path relative to source/, or absolute); repeatable")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    rep = Report(a.verbose)
    blocks, texts = {}, {}
    wanted = select_pages(a.page) if a.page else None
    for p in pages():
        rel = p.relative_to(SOURCE).as_posix()
        if wanted is not None and rel not in wanted:
            continue
        if rel in HELD:
            print(f"  held {rel}: {HELD[rel]}")
            continue
        texts[rel] = p.read_text(encoding="utf-8")
        blocks[rel] = parse_blocks(p)
    try:
        if a.only in (None, "exists"):
            check_exists(blocks, texts, rep)
        if a.only in (None, "rc1") and not a.offline:
            check_rc1(blocks, texts, rep)
        if a.only in (None, "run"):
            check_run(blocks, texts, rep, a.offline or a.no_runs)
    except RuntimeError as e:
        rep.fail("source", str(e))
    print(f"checked: {dict(sorted(rep.counts.items()))}; failures: {len(rep.failures)}; "
          f"warnings: {len(rep.warnings)}")
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
