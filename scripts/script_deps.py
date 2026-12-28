"""Which other files of ``media/scripts`` a script needs beside it.

A page offers a script for download, and the script imports other scripts of the folder. The reader needs all of
them. The site build (``source/_ext/scriptdeps.py``) and the example runs (``check_examples.py``) both read the list
from the imports here, so no page keeps it by hand.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "media" / "scripts"


def imported(name: str) -> set[str]:
    """File names of ``media/scripts`` that the script ``name`` imports, anywhere in the file."""
    found: set[str] = set()
    for node in ast.walk(ast.parse((SCRIPTS / name).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            modules = [node.module]
        else:
            continue
        found |= {f"{m}.py" for m in modules if (SCRIPTS / f"{m}.py").is_file()}
    return found


def missing(offered: Iterable[str]) -> list[str]:
    """Files that the offered scripts import, directly or through each other, and that are not among them."""
    have = set(offered)
    seen: set[str] = set()
    todo = list(have)
    while todo:
        for name in imported(todo.pop()):
            if name not in seen:
                seen.add(name)
                todo.append(name)
    return sorted(seen - have)
