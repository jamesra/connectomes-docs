"""Copy Viking's reference pages into ``source/reference/viking/`` before the site is built.

The pages stay in the Viking repository, next to the code, so the agents that change the code edit them in the same
commit; this site publishes them at https://connectomes.pitt.edu/reference/viking/ (James Anderson, 2026-12-05).

- ``client/``: branch ``Net4.8``, ``Documentation/source/Client/`` and the user change log ``VikingChangelog.md``
  (as ``client/changelog.md``), plus ``client/shortcuts.md`` generated from the client code (``viking_shortcuts.py``).
- ``server/``: branch ``dev``, ``Documentation/source/{server,deployment,developerdocs,export,decisions}/``.

Locally the script reads the checkouts ``D:\\src\\git\\Viking-Net4.8`` and ``D:\\src\\git\\Viking`` (override with the
``VIKING_NET48_DIR`` and ``VIKING_DEV_DIR`` environment variables). When a checkout is missing (CI), or with
``--clone``, it makes a shallow, blob-less, sparse clone of https://github.com/jamesra/Viking.git and checks out only
the pages and the files they reference.

The output folder is generated: it is deleted and rewritten on every run, and git ignores it. Pulled pages are never
edited by hand here. What the script must change so a page builds on this site (a link to a page that is not pulled,
a page in no toctree, a "moved" stub) is a fix-up: it is printed at the end so the Viking owners can fix the source.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import posixpath
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import viking_shortcuts

REPO_URL = "https://github.com/jamesra/Viking.git"
GITHUB_BLOB = "https://github.com/jamesra/Viking/blob"
SITE_ROOT = Path(__file__).resolve().parent.parent
OUT = SITE_ROOT / "source" / "reference" / "viking"
DOCNAME_PREFIX = "reference/viking"
CLONE_CACHE = SITE_ROOT / "_build" / "viking-src"
DOCS_ROOT = "Documentation/source"
PAGE_SUFFIXES = (".rst", ".md")

#: A page that only points at its new home on this site. It is copied so old links still resolve, marked orphan and
#: left out of every toctree.
MOVED_STUB = re.compile(r"This page (?:has )?moved.{0,200}?https://connectomes\.pitt\.edu/", re.IGNORECASE | re.DOTALL)

#: A line that gives a password value (e.g. ``"admin" with password "administrator"``). The site is public, so such
#: lines are left out of the pulled pages and reported to the page's owner as a fixup.
CREDENTIAL_LINE = re.compile(r"password\s*(?:is|=|:|of)?\s*[\"'`][^\"'`\s]+[\"'`]", re.IGNORECASE)
#: An RFC 1918 address (10/8, 172.16/12, 192.168/16): internal, so it is replaced on the public site.
PRIVATE_IP = re.compile(r"\b(?:10(?:\.\d{1,3}){3}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2}|192\.168(?:\.\d{1,3}){2})\b")

#: Pages not published here: developer pages are read on GitHub; pages about the lab's installation are private.
NOT_PUBLISHED = frozenset(f"{DOCS_ROOT}/{p}" for p in (
    "Client/architecture.rst",
    "Client/versionhistory.rst",
    "decisions/0001-gate-segmentation-diagnostics-log-on-a-debug-flag.md",
    "decisions/0002-leave-the-texture-request-worker-cap-at-32.md",
    "decisions/0003-delete-stale-root-summary-and-plan-files.md",
    "decisions/0004-enforce-permitted-structure-links.md",
    "decisions/0005-network-edge-areas-are-totals-per-cell.md",
    "decisions/0006-every-project-reference-resolves.md",
    "decisions/0007-production-projects-never-reference-test-projects.md",
    "decisions/0008-delete-the-unused-uiobjectsshared-project.md",
    "decisions/0009-the-annotation-service-checks-its-own-database-for-deploys.md",
    "decisions/0010-dataexport-correction-cache-expires.md",
    "decisions/0011-unreadable-structure-tags-read-as-none.md",
    "decisions/0012-enforce-permitted-links-before-the-client-flip-fix.md",
    "decisions/0013-structure-delete-names-its-child-structures.md",
    "decisions/index.md",
    "deployment/annotation_grpc.rst",
    "deployment/corrections.rst",
    "deployment/hardware.rst",
    "deployment/identity.rst",
    "deployment/iis_legacy_services.rst",
    "deployment/index.rst",
    "deployment/proxy.rst",
    "deployment/segmentation.rst",
    "deployment/sql.rst",
    "deployment/tls.rst",
    "developerdocs/grpc/annotate-locations.rst",
    "developerdocs/grpc/annotate-metadata.rst",
    "developerdocs/grpc/annotate-section-corrections.rst",
    "developerdocs/grpc/annotate-structure-types.rst",
    "developerdocs/grpc/annotate-structures.rst",
    "developerdocs/grpc/geometry.rst",
    "developerdocs/grpc/permitted-structure-links.rst",
    "developerdocs/grpc/segmentation.rst",
    "developerdocs/grpc/shared-types.rst",
    "developerdocs/grpc/toctree.rst",
    "developerdocs/mesh/overview.rst",
    "developerdocs/toctree.rst",
    "server/IIS/webservices.rst",
    "server/Identity/identity.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-10-followups.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-10-permissions-api.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-10-returnurl.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-10-sub-claim.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-10.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-18-smooth-handoff.rst",
    "server/Identity/sbfsem-tools-reply-2026-09-19-open-in-viking.rst",
    "server/Identity/sbfsem-tools.rst",
    "server/architecture.rst",
    "server/troubleshooting.rst",
))

#: rst ``.. image::``/``.. figure::`` (also ``.. figure ::``, substitutions and grid-table cells) and MyST
#: ``{image}``/``{figure}`` targets.
IMAGE_DIRECTIVE = re.compile(
    r"(?P<lead>(?:\.\.\s+(?:\|[^|\n]+\|\s+)?(?:image|figure)\s*::|```+\{(?:image|figure)\})[ \t]+)(?P<target>[^\s|]+)")
#: rst ``:download:`` and ``:doc:``, MyST ``{download}`` and ``{doc}`` roles.
ROLE = re.compile(r"(?P<role>:(?:doc|download):|\{(?:doc|download)\})`(?P<body>[^`]+)`")
#: Markdown images ``![alt](target)``.
MD_IMAGE = re.compile(r"!\[[^\]]*\]\((?P<target>[^)\s]+)\)")


@dataclass(frozen=True)
class Pull:
    """One set of Viking pages: the branch they come from and where they go under ``OUT``."""

    name: str
    branch: str
    env_var: str
    default_dir: str
    #: (folder in the Viking repo, folder under OUT/<name>), copied with every page below it.
    sections: tuple[tuple[str, str], ...]
    #: (file in the Viking repo, file under OUT/<name>), copied as is.
    files: tuple[tuple[str, str], ...] = ()
    #: (title, docname under OUT/<name>) listed in the generated index, in order.
    roots: tuple[tuple[str, str], ...] = ()
    #: Extra sparse-checkout patterns a clone needs (code read by generators).
    sparse: tuple[str, ...] = ()


CLIENT = Pull(
    name="client",
    branch="Net4.8",
    env_var="VIKING_NET48_DIR",
    default_dir=r"D:\src\git\Viking-Net4.8",
    sections=((f"{DOCS_ROOT}/Client", ""),),
    files=(("VikingChangelog.md", "changelog.md"),),
    roots=(("Using the Viking client", "toctree"), ("Keyboard shortcuts", "shortcuts"), ("Change log", "changelog")),
    sparse=viking_shortcuts.SPARSE_PATTERNS,
)
SERVER = Pull(
    name="server",
    branch="dev",
    env_var="VIKING_DEV_DIR",
    default_dir=r"D:\src\git\Viking",
    sections=tuple((f"{DOCS_ROOT}/{d}", d) for d in ("server", "deployment", "developerdocs", "export", "decisions")),
    roots=(
        ("Servers", "server/toctree"),
        ("Deployment", "deployment/toctree"),
        ("Developer documentation", "developerdocs/toctree"),
        ("Export", "export/toctree"),
        ("Decision records", "decisions/index"),
    ),
)
PULLS: tuple[Pull, ...] = (CLIENT, SERVER)


@dataclass
class FixUps:
    """The changes the script made to pulled pages, reported for the Viking owners."""

    items: list[tuple[str, str]] = field(default_factory=list)

    def add(self, where: str, what: str) -> None:
        """Record one fix-up and echo it."""
        self.items.append((where, what))
        print(f"fix-up: {where}: {what}")

    def report(self) -> str:
        """All fix-ups, one line each, for the end of the run."""
        if not self.items:
            return "No fix-ups."
        return "\n".join(f"- {where}: {what}" for where, what in self.items)


@dataclass
class Checkout:
    """A Viking working tree: the local checkout, or a sparse clone that fetches files on demand."""

    root: Path
    branch: str
    is_clone: bool

    def need(self, repo_paths: set[str]) -> None:
        """Make sure ``repo_paths`` are in the working tree (a sparse clone checks them out; a checkout has them)."""
        missing = sorted(p for p in repo_paths if not (self.root / p).exists())
        if self.is_clone and missing:
            run_git(self.root, "sparse-checkout", "add", *[f"/{p}" for p in missing])

    def url(self, repo_path: str) -> str:
        """The GitHub URL of a file in this branch."""
        return f"{GITHUB_BLOB}/{self.branch}/{repo_path}"


def run_git(cwd: Path | None, *args: str) -> None:
    """Run git, failing the script when git fails."""
    subprocess.run(["git", *args], cwd=cwd, check=True)


def open_checkout(pull: Pull, force_clone: bool) -> Checkout:
    """The local checkout named by the pull's environment variable or default, or a fresh sparse clone."""
    local = Path(os.environ.get(pull.env_var, pull.default_dir))
    if not force_clone and (local / DOCS_ROOT).is_dir():
        print(f"{pull.name}: reading the checkout {local}")
        return Checkout(local, pull.branch, is_clone=False)

    target = CLONE_CACHE / pull.branch
    if target.exists():
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    print(f"{pull.name}: cloning {REPO_URL} branch {pull.branch}")
    run_git(None, "clone", "--quiet", "--depth", "1", "--filter=blob:none", "--no-checkout", "--branch", pull.branch,
            REPO_URL, str(target))
    patterns = [f"/{DOCS_ROOT}/**/*{suffix}" for suffix in PAGE_SUFFIXES]
    patterns += [f"/{src}" for src, _ in pull.files] + list(pull.sparse)
    run_git(target, "sparse-checkout", "set", "--no-cone", *patterns)
    run_git(target, "checkout", "--quiet", pull.branch)
    return Checkout(target, pull.branch, is_clone=True)


def dest_for(pull: Pull, repo_path: str) -> str | None:
    """Where a Viking repo file lands under OUT/<pull> (a POSIX path), or None when it is not pulled."""
    for src, dest in pull.files:
        if repo_path == src:
            return dest
    for src, dest in pull.sections:
        # Viking's git index has both Client and client; Windows checkouts mix them, so compare without case.
        if repo_path.lower().startswith(src.lower() + "/"):
            return posixpath.join(dest, repo_path[len(src) + 1:]) if dest else repo_path[len(src) + 1:]
    return None


def docname(path: str) -> str:
    """A path without its page suffix."""
    for suffix in PAGE_SUFFIXES:
        if path.endswith(suffix):
            return path[: -len(suffix)]
    return path


def resolve(page_repo_path: str, target: str) -> str:
    """A link target from a page, as a path from the Viking repo root (absolute targets start at the docs root)."""
    if target.startswith("/"):
        return posixpath.normpath(posixpath.join(DOCS_ROOT, target.lstrip("/")))
    return posixpath.normpath(posixpath.join(posixpath.dirname(page_repo_path), target))


def find_page(checkout: Checkout, repo_doc: str) -> str | None:
    """The page file for a docname in the Viking repo, trying each page suffix and the target as written."""
    for candidate in (repo_doc, *(repo_doc + s for s in PAGE_SUFFIXES)):
        if candidate.endswith(PAGE_SUFFIXES) and (checkout.root / candidate).is_file():
            return candidate
    return None


def split_role_body(body: str) -> tuple[str | None, str]:
    """``Title <target>`` into (title, target); a bare target has no title."""
    m = re.fullmatch(r"(?s)(.*?)\s*<([^<>]+)>", body.strip())
    return (m.group(1), m.group(2)) if m else (None, body.strip())


@dataclass
class Page:
    """One pulled page: where it came from, where it goes, and its text as it will be written."""

    repo_path: str
    dest: str
    text: str
    stub: bool = False

    @property
    def is_md(self) -> bool:
        """True for MyST Markdown."""
        return self.dest.endswith(".md")

    @property
    def doc(self) -> str:
        """The page's docname under OUT/<pull>."""
        return docname(self.dest)


class PullRun:
    """Copies one pull's pages and the files they reference, applying and recording fix-ups."""

    def __init__(self, pull: Pull, checkout: Checkout, fixups: FixUps) -> None:
        self.pull = pull
        self.checkout = checkout
        self.fixups = fixups
        self.out = OUT / pull.name
        self.pages: dict[str, Page] = {}
        self.assets: dict[str, str] = {}  # repo path -> dest under OUT/<pull>

    def where(self, page: Page) -> str:
        """A page named as the owners know it: branch and repo path."""
        return f"{self.pull.branch}:{page.repo_path}"

    def collect(self) -> None:
        """Read every page in the pull's sections and files."""
        for src, _ in self.pull.sections:
            folder = self.checkout.root / src
            if not folder.is_dir():
                # Windows checkouts may hold the folder under the other case; git's index is case-sensitive.
                matches = [p for p in folder.parent.iterdir() if p.name.lower() == folder.name.lower()] \
                    if folder.parent.is_dir() else []
                if not matches:
                    self.fixups.add(f"{self.pull.branch}:{src}", "folder missing; nothing pulled from it")
                    continue
                folder = matches[0]
            for path in sorted(folder.rglob("*")):
                if path.suffix in PAGE_SUFFIXES and path.is_file():
                    rel = f"{src}/{path.relative_to(folder).as_posix()}"
                    self.add_page(rel)
        for src, _ in self.pull.files:
            if (self.checkout.root / src).is_file():
                self.add_page(src)
            else:
                self.fixups.add(f"{self.pull.branch}:{src}", "file missing; not pulled")

    def add_page(self, repo_path: str) -> None:
        """Read one page, dropping a byte-order mark (this site reads plain UTF-8)."""
        if repo_path in NOT_PUBLISHED:
            return
        raw = (self.checkout.root / repo_path).read_bytes()
        dest = dest_for(self.pull, repo_path)
        assert dest is not None
        page = Page(repo_path, dest, "")
        if raw.startswith(b"\xef\xbb\xbf"):
            raw = raw[3:]
            self.fixups.add(self.where(page), "removed the UTF-8 byte-order mark")
        page.text = raw.decode("utf-8").replace("\r\n", "\n")
        page.stub = bool(MOVED_STUB.search(page.text))
        self.pages[page.doc] = page

    def rewrite_links(self) -> None:
        """Point ``:doc:`` and ``:download:`` roles and images at their pulled copies, or at GitHub."""
        for page in self.pages.values():
            page.text = ROLE.sub(lambda m, p=page: self.rewrite_role(p, m), page.text)
            page.text = IMAGE_DIRECTIVE.sub(lambda m, p=page: m.group("lead") + self.asset(p, m.group("target")),
                                            page.text)
            if page.is_md:
                page.text = MD_IMAGE.sub(
                    lambda m, p=page: m.group(0).replace(m.group("target"), self.asset(p, m.group("target"))),
                    page.text)

    def rewrite_role(self, page: Page, m: re.Match[str]) -> str:
        """One role, rewritten when its target moved or is not pulled."""
        role, (title, target) = m.group("role"), split_role_body(m.group("body"))
        if "doc" not in role:
            new_target = self.asset(page, target)
            return m.group(0) if new_target == target else f"{role}`{title or new_target} <{new_target}>`"

        repo_doc = resolve(page.repo_path, target)
        found = find_page(self.checkout, repo_doc)
        if found in NOT_PUBLISHED:
            self.fixups.add(self.where(page), f"{role}`{m.group('body')}` is not published; left as plain text")
            return title or posixpath.basename(docname(found))
        dest = dest_for(self.pull, found) if found else None
        if dest is not None:
            relative = posixpath.relpath(docname(dest), posixpath.dirname(page.dest) or ".")
            if not target.startswith("/") and docname(target) == relative:
                return m.group(0)
            new = f"/{DOCNAME_PREFIX}/{self.pull.name}/{docname(dest)}"
            self.fixups.add(self.where(page), f"{role}`{m.group('body')}` points at {new}")
            return f"{role}`{title} <{new}>`" if title else f"{role}`{new}`"
        if found is None:
            self.fixups.add(self.where(page), f"{role}`{m.group('body')}`: no such page in the Viking repo")
            return m.group(0)
        url = self.checkout.url(found)
        self.fixups.add(self.where(page), f"{role}`{m.group('body')}` is not pulled; linked to {url}")
        text = title or posixpath.basename(docname(found))
        return f"[{text}]({url})" if page.is_md else f"`{text} <{url}>`__"

    def asset(self, page: Page, target: str) -> str:
        """Copy a referenced image or download and return the target to write in the page."""
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            return target
        repo_path = resolve(page.repo_path, target)
        self.checkout.need({repo_path})
        if not (self.checkout.root / repo_path).is_file():
            self.fixups.add(self.where(page), f"{target}: file not in the Viking repo (the build will warn)")
            return target
        dest = dest_for(self.pull, repo_path)
        if dest is None:
            dest = posixpath.join("_assets", posixpath.relpath(repo_path, DOCS_ROOT))
        self.assets[repo_path] = dest
        relative = posixpath.relpath(dest, posixpath.dirname(page.dest) or ".")
        if relative != posixpath.normpath(target):
            self.fixups.add(self.where(page), f"{target} copied to {dest}")
            return relative
        return target

    def toctree_targets(self, page: Page) -> list[tuple[int, str, bool]]:
        """(line index, target as written, glob) for each toctree entry in a page."""
        lines = page.text.split("\n")
        found: list[tuple[int, str, bool]] = []
        i = 0
        while i < len(lines):
            rst = re.match(r"^(\s*)\.\. toctree::\s*$", lines[i])
            md = re.match(r"^(`{3,})\{toctree\}", lines[i])
            if not (rst or md):
                i += 1
                continue
            entries: list[tuple[int, str]] = []
            glob = False
            i += 1
            while i < len(lines):
                line = lines[i]
                if md and line.startswith(md.group(1)):
                    break
                if rst and line.strip() and len(line) - len(line.lstrip()) <= len(rst.group(1)):
                    break
                stripped = line.strip()
                if stripped.startswith(":"):
                    glob = glob or stripped.startswith(":glob:")
                elif stripped and stripped != "---":
                    entries.append((i, split_role_body(stripped)[1]))
                i += 1
            found += [(index, target, glob) for index, target in entries]
        return found

    def toctree_children(self, page: Page) -> set[str]:
        """Docnames (under OUT/<pull>) a page's toctrees include, globs expanded."""
        children: set[str] = set()
        base = posixpath.dirname(page.doc)
        for _, target, glob in self.toctree_targets(page):
            target = docname(target)
            if target == "self" or re.match(r"^[a-z]+:", target):
                continue
            path = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join(base, target))
            if glob and any(c in target for c in "*?["):
                # Sphinx's toctree globs do not cross "/".
                pattern = re.compile(fnmatch.translate(path).replace(".*", "[^/]*"))
                children |= {doc for doc in self.pages if pattern.match(doc)}
            else:
                children.add(path)
        return children

    def drop_stubs_from_toctrees(self) -> None:
        """Remove "moved" stubs from toctrees and mark them orphan, so they resolve but are not listed."""
        stubs = {doc for doc, page in self.pages.items() if page.stub}
        private = {docname(dest_for(self.pull, p)) for p in NOT_PUBLISHED if dest_for(self.pull, p)}
        for page in self.pages.values():
            if page.stub:
                self.fixups.add(self.where(page), "moved stub: marked orphan, left out of the toctrees")
                page.text = mark_orphan(page.text, page.is_md)
            lines = page.text.split("\n")
            drop: list[int] = []
            base = posixpath.dirname(page.doc)
            for index, target, glob in self.toctree_targets(page):
                path = posixpath.normpath(posixpath.join(base, docname(target)))
                if (path in stubs or path in private) and not glob:
                    drop.append(index)
                    self.fixups.add(self.where(page), f"toctree entry {target!r} is a moved stub or not published; removed")
            for index in reversed(drop):
                del lines[index]
            page.text = "\n".join(lines)

    def unlisted(self) -> list[str]:
        """Pages no toctree reaches from the pull's roots (stubs excluded), sorted."""
        reached: set[str] = set()
        todo = [doc for _, doc in self.pull.roots if doc in self.pages]
        while todo:
            doc = todo.pop()
            if doc in reached:
                continue
            reached.add(doc)
            todo += [child for child in self.toctree_children(self.pages[doc]) if child in self.pages]
        missing = sorted(doc for doc, page in self.pages.items() if doc not in reached and not page.stub)
        for doc in missing:
            self.fixups.add(self.where(self.pages[doc]), "in no toctree; listed under Other pages in the index")
        return missing

    def drop_credentials(self, page) -> str:
        """The page text without lines that state a password (the site is public); each dropped line is a fixup."""
        kept = []
        for number, line in enumerate(page.text.splitlines(keepends=True), 1):
            if CREDENTIAL_LINE.search(line):
                self.fixups.add(f"{self.where(page)}:{number}", "states a password; line left out of the site")
                continue
            if PRIVATE_IP.search(line):
                self.fixups.add(f"{self.where(page)}:{number}", "names an internal IP address; replaced on the site")
                line = PRIVATE_IP.sub("<internal address>", line)
            kept.append(line)
        return "".join(kept)

    def write(self) -> None:
        """Write the pages and copy the assets."""
        for page in self.pages.values():
            path = self.out / page.dest
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.drop_credentials(page), encoding="utf-8", newline="\n")
        for repo_path, dest in self.assets.items():
            path = self.out / dest
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.checkout.root / repo_path, path)


def mark_orphan(text: str, is_md: bool) -> str:
    """Add Sphinx's orphan marker so a page outside every toctree builds without a warning."""
    if not is_md:
        return ":orphan:\n\n" + text
    if text.startswith("---\n"):
        return "---\norphan: true\n" + text[4:]
    return "---\norphan: true\n---\n\n" + text


def write_index(runs: list[PullRun], others: dict[str, list[str]]) -> None:
    """Write OUT/index.md: one toctree per pull, its roots first, then pages no toctree reaches."""
    parts = [
        "---",
        "page-kind: landing",
        "---",
        "",
        "# Viking reference",
        "",
        "Reference pages for the Viking client and servers. They are written in the Viking repository, next to the code,",
        "and copied here each time the site is built, which is at least every three hours.",
        "",
    ]
    for run in runs:
        pull = run.pull
        sources = ", ".join(f"`{src}/`" for src, _ in pull.sections)
        sources += "".join(f", `{src}`" for src, _ in pull.files)
        heading = "Client" if pull is CLIENT else "Servers"
        parts += [
            f"## {heading}",
            "",
            f"From branch `{pull.branch}` of [Viking](https://github.com/jamesra/Viking/tree/{pull.branch}): {sources}.",
            "",
            "```{toctree}",
            ":maxdepth: 1",
            "",
        ]
        parts += [f"{title} <{pull.name}/{doc}>" for title, doc in pull.roots if doc in run.pages]
        parts += ["```", ""]
        if others[pull.name]:
            parts += ["Other pages:", "", "```{toctree}", ":maxdepth: 1", ""]
            parts += [f"{pull.name}/{doc}" for doc in others[pull.name]]
            parts += ["```", ""]
    (OUT / "index.md").write_text("\n".join(parts), encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    """Pull every set of pages, generate the shortcuts page and the index, and print the fix-ups."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--clone", action="store_true", help="clone from GitHub even when a local checkout exists")
    args = parser.parse_args(argv)

    # Write into a folder under _build (which Sphinx skips) and swap it in only when the pull succeeded, so a build
    # running in the same checkout never sees the pages half deleted. Links are relative within OUT, so they hold.
    global OUT
    final = OUT
    OUT = SITE_ROOT / "_build" / f"pull-reference-{os.getpid()}"
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    try:
        code = pull_all(args)
    except BaseException:
        shutil.rmtree(OUT, ignore_errors=True)
        raise
    finally:
        built, OUT = OUT, final
    swap_in(built, final)
    return code


def swap_in(built: Path, final: Path) -> None:
    """Replace ``final`` with ``built``: two renames, with a delete-and-copy fallback when Windows holds a file open."""
    old = built.with_name(f"{built.name}-old")
    try:
        if final.exists():
            final.rename(old)
        built.rename(final)
    except OSError:
        if final.exists():
            shutil.rmtree(final, ignore_errors=True)
        shutil.copytree(built, final, dirs_exist_ok=True)
        shutil.rmtree(built, ignore_errors=True)
    shutil.rmtree(old, ignore_errors=True)


def pull_all(args: argparse.Namespace) -> int:
    """Pull into ``OUT`` (the sibling folder main set up)."""
    fixups = FixUps()
    runs: list[PullRun] = []
    others: dict[str, list[str]] = {}
    for pull in PULLS:
        checkout = open_checkout(pull, args.clone)
        run = PullRun(pull, checkout, fixups)
        run.collect()
        if pull is CLIENT:
            shortcuts = viking_shortcuts.generate(checkout.root, checkout.branch)
            run.pages["shortcuts"] = Page("(generated by scripts/viking_shortcuts.py)", "shortcuts.md", shortcuts)
        run.drop_stubs_from_toctrees()
        run.rewrite_links()
        others[pull.name] = run.unlisted()
        run.write()
        runs.append(run)
        print(f"{pull.name}: {len(run.pages)} pages, {len(run.assets)} files")
    write_index(runs, others)
    print("\nFix-ups made to pulled pages (fix them in the Viking repos):")
    print(fixups.report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
