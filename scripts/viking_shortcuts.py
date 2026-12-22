"""Generate the Viking client's keyboard shortcut page from the client code (branch ``Net4.8``).

Two sources hold every key the client binds:

- ``KeyBinding`` tables in the C# code (``Clients/**/*.cs``): each row is ``KeyBinding.Do(...)``, ``new KeyBinding(...)``
  or the annotation overlay's ``Unhandled(...)``, with a ``HelpEntry.For(HelpInput.X, "what it does", modifiers)`` or
  ``new HelpEntry("what it does", modifiers, [inputs])``. A table followed by ``HelpSection.AlwaysActive`` works
  whatever command runs; any other table works only inside its class (a command or a dialog).
- The default annotation hotkeys, ``Clients/Viking/WebAnnotation/UserSettings.xml`` (``<Hotkey KeyName=... />``). They
  work while no command runs.

Rows inside ``#if DEBUG`` are left out (release builds do not have them). Run on its own to print the page:
``python viking_shortcuts.py D:\\src\\git\\Viking-Net4.8``.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

#: Files a sparse clone must check out for this generator.
SPARSE_PATTERNS: tuple[str, ...] = ("/Clients/**/*.cs", "/Clients/Viking/WebAnnotation/UserSettings.xml")
USER_SETTINGS = "Clients/Viking/WebAnnotation/UserSettings.xml"
GITHUB_BLOB = "https://github.com/jamesra/Viking/blob"

#: HelpInput members that are keys, in the order the help sorts them (Common/UI/HelpEntry.cs).
LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
ALWAYS_ACTIVE_WINDOW_CHARS = 80  # characters after a key table searched for AlwaysActive (provisional: check against the largest table tail)
DIGITS =[f"D{d}" for d in range(10)]
FKEYS = [f"F{n}" for n in range(1, 13)]
KEY_ORDER = LETTERS + DIGITS + ["Plus", "Minus", "NumStar"] + FKEYS + [
    "Arrows", "Backspace", "Delete", "End", "Enter", "Escape", "Home", "Insert", "PageDown", "PageUp", "Space", "Tab",
    "Other"]
KEY_LABELS = {**{f"D{d}": str(d) for d in range(10)}, "Plus": "=", "Minus": "Minus", "NumStar": "Num*",
              "Arrows": "Arrows", "Delete": "Del", "Escape": "Esc", "Insert": "Ins", "PageDown": "PgDn",
              "PageUp": "PgUp"}
#: Modifier combinations a free key is looked for under. Alt is left out: Alt+letter opens the window's menus.
FREE_MODIFIERS: tuple[frozenset[str], ...] = (frozenset(), frozenset({"Shift"}), frozenset({"Ctrl"}),
                                              frozenset({"Ctrl", "Shift"}))
#: Keys Windows keeps for itself in a window with a menu bar (F10 opens the menus, Shift+F10 the context menu).
SYSTEM_KEYS = frozenset({"F10"})
BINDING_CALL = re.compile(r"\b(?P<call>KeyBinding\.Do|new\s+KeyBinding|Unhandled)\s*\(\s*(?=HelpEntry\.For\(|new\s+HelpEntry\()")


@dataclass(frozen=True)
class Binding:
    """One key a table or the hotkey file binds."""

    key: str  # a KEY_ORDER member
    label: str | None  # the key's name for "Other"
    modifiers: frozenset[str]
    any_modifiers: bool
    description: str
    context: str
    always: bool  # works whatever command runs (or, for hotkeys, while no command runs)
    conditional: bool  # the row has a When condition
    source: str  # repo path

    def chord(self) -> str:
        """The keys as written on the page, e.g. ``Ctrl+Shift+I``."""
        key = self.label if self.key == "Other" and self.label else KEY_LABELS.get(self.key, self.key)
        mods = [m for m in ("Ctrl", "Shift", "Alt") if m in self.modifiers]
        return "+".join([*mods, key])

    def takes(self, key: str, modifiers: frozenset[str]) -> bool:
        """True when this binding claims ``key`` with ``modifiers`` held."""
        return self.key == key and (self.any_modifiers or self.modifiers == modifiers)


def mask(text: str) -> str:
    """The text with comments and string literals blanked (same length), so brackets can be matched."""
    out = list(text)
    i, n = 0, len(text)
    while i < n:
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
        elif text[i] == '"' or text.startswith('@"', i) or text.startswith('$"', i):
            verbatim = text.startswith('@"', i)
            j = text.index('"', i) + 1
            while j < n:
                if not verbatim and text[j] == "\\":
                    j += 2
                    continue
                if text[j] == '"':
                    if verbatim and text.startswith('""', j):
                        j += 2
                        continue
                    j += 1
                    break
                j += 1
            # Keep the quotes so a blanked literal still reads as a literal.
            for k in range(i + 1, j - 1):
                out[k] = " " if text[k] != "\n" else "\n"
            i = j
            continue
        elif text[i] == "'" and i + 2 < n and (text[i + 2] == "'" or text[i + 1] == "\\"):
            j = text.index("'", i + 2) + 1
        else:
            i += 1
            continue
        for k in range(i, j):
            out[k] = " " if text[k] != "\n" else "\n"
        i = j
    return "".join(out)


def match_close(masked: str, start: int) -> int:
    """Index of the bracket closing the one at ``start``."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack = [pairs[masked[start]]]
    for i in range(start + 1, len(masked)):
        c = masked[i]
        if c in pairs:
            stack.append(pairs[c])
        elif c in ")]}":
            stack.pop()
            if not stack:
                return i
    raise ValueError("unbalanced brackets")


def enclosing_open(masked: str, pos: int) -> int:
    """Index of the innermost unclosed ``[`` or ``{`` before ``pos`` (the table a row is in)."""
    depth = 0
    for i in range(pos - 1, -1, -1):
        c = masked[i]
        if c in ")]}":
            depth += 1
        elif c in "([{":
            if depth:
                depth -= 1
            elif c in "[{":
                return i
            # An unclosed "(" is a call the row sits in (InSection(...)); keep looking for the table.
    return -1


def split_args(text: str, masked: str) -> list[str]:
    """Top-level comma-separated arguments of a call body."""
    args, depth, start = [], 0, 0
    for i, c in enumerate(masked):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            args.append(text[start:i].strip())
            start = i + 1
    tail = text[start:].strip()
    if tail:
        args.append(tail)
    return args


def string_value(expr: str) -> str:
    """The text of a C# string literal expression (concatenated literals are joined)."""
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', expr)
    return "".join(re.sub(r"\\(.)", lambda m: {"n": " ", "t": " "}.get(m.group(1), m.group(1)), p) for p in parts)


def modifiers_of(expr: str) -> frozenset[str]:
    """The modifiers named in a ``HelpModifiers.X | HelpModifiers.Y`` expression."""
    return frozenset(m for m in re.findall(r"HelpModifiers\.(\w+)", expr) if m != "None")


def strip_debug(text: str) -> str:
    """Blank ``#if DEBUG`` ... ``#endif`` blocks (keeping line count)."""
    lines, out, skipping = text.split("\n"), [], 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#if") and "DEBUG" in stripped:
            skipping += 1
        elif skipping and stripped.startswith("#endif"):
            skipping -= 1
            out.append("")
            continue
        out.append("" if skipping else line)
    return "\n".join(out)


def humanize(class_name: str) -> str:
    """``SegmentationPaintCommand`` as ``Segmentation paint command``."""
    words = re.findall(r"[A-Z][a-z0-9]*|[a-z0-9]+", class_name)
    return " ".join([words[0], *(w.lower() for w in words[1:])]) if words else class_name


def code_bindings(root: Path) -> list[Binding]:
    """Every row of every ``KeyBinding`` table under ``Clients/``."""
    bindings: list[Binding] = []
    for path in sorted((root / "Clients").rglob("*.cs")):
        rel = path.relative_to(root).as_posix()
        if re.search(r"Tests?/|/(bin|obj)/", rel) or not path.is_file():
            continue
        try:
            raw = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:  # a link or locked file in a local checkout; git clones have neither
            continue
        if "KeyBinding" not in raw:
            continue
        text = strip_debug(raw)
        masked = mask(text)
        for m in BINDING_CALL.finditer(masked):
            open_paren = m.end() - 1
            while masked[open_paren] != "(":
                open_paren -= 1
            close = match_close(masked, open_paren)
            args = split_args(text[open_paren + 1:close], masked[open_paren + 1:close])
            entry_expr, rest = args[0], args[1:]
            bindings += parse_entry(entry_expr, rest, m.group("call"), text, masked, m.start(), rel)
    return bindings


def parse_entry(entry: str, rest: list[str], call: str, text: str, masked: str, pos: int, rel: str) -> list[Binding]:
    """The bindings one row makes (one per input)."""
    inner_masked = mask(entry)
    head = re.match(r"(HelpEntry\.For|new\s+HelpEntry)\s*\(", entry)
    if not head:
        return []
    body_close = match_close(inner_masked, head.end() - 1)
    body = entry[head.end():body_close]
    args = split_args(body, mask(body))
    if head.group(1) == "HelpEntry.For":
        inputs = re.findall(r"HelpInput\.(\w+)", args[0])
        description = string_value(args[1])
        modifiers = modifiers_of(args[2]) if len(args) > 2 and "HelpModifiers" in args[2] else frozenset()
        label = None
    else:
        description = string_value(args[0])
        modifiers = modifiers_of(args[1]) if len(args) > 1 else frozenset()
        inputs = re.findall(r"HelpInput\.(\w+)", args[2]) if len(args) > 2 else []
        label_args = [a for a in args[3:] if a.startswith("Label:")] or (args[4:5] if len(args) > 4 else [])
        label = string_value(label_args[0]) if label_args else None
    named = {a.split(":", 1)[0].strip(): a.split(":", 1)[1].strip() for a in rest if re.match(r"^\w+\s*:", a)}
    any_flag = named.get("anyModifiers", named.get("AnyModifiers"))
    # The overlay's Unhandled helper defaults anyModifiers to true (AnnotationOverlay.OverlayKeyTable.Unhandled).
    any_modifiers = any_flag == "true" if any_flag is not None else call == "Unhandled"
    conditional = any(k in named for k in ("when", "When"))

    table_open = enclosing_open(masked, pos)
    always = False
    if table_open >= 0:
        after = masked[match_close(masked, table_open) + 1:][:ALWAYS_ACTIVE_WINDOW_CHARS]
        always = "AlwaysActive" in after
    classes = [c for c in re.finditer(r"\b(?:class|record)\s+(\w+)", masked[:pos])]
    owner = classes[-1].group(1) if classes else Path(rel).stem
    context = "Always" if always else f"In {humanize(owner)}"
    return [Binding(key, label, modifiers, any_modifiers, description, context, always, conditional, rel)
            for key in inputs if key in KEY_ORDER]


def hotkey_bindings(root: Path) -> list[Binding]:
    """The default annotation hotkeys from ``UserSettings.xml``."""
    path = root / USER_SETTINGS
    if not path.is_file():
        return []
    tree = ET.parse(path)
    bindings = []
    for el in tree.iter():
        if not el.tag.endswith("}Hotkey") and el.tag != "Hotkey":
            continue
        name = el.get("KeyName", "")
        modifiers = frozenset(m for m in ("Shift", "Ctrl", "Alt") if el.get(m) in ("1", "true"))
        if re.fullmatch(r"[A-Za-z]", name):
            key, label = name.upper(), None
        elif re.fullmatch(r"[0-9]", name):
            key, label = f"D{name}", None
        elif re.fullmatch(r"D[0-9]|F(?:[1-9]|1[0-2])", name):
            key, label = name, None
        elif name in KEY_ORDER:
            key, label = name, None
        else:
            key, label = "Other", name
        bindings.append(Binding(key, label, modifiers, False, el.get("Action", ""),
                                "Hotkey", True, False, USER_SETTINGS))
    return bindings


def sort_key(b: Binding) -> tuple[int, str, int, str]:
    """Help order: key, then modifiers (none, Shift, Ctrl, Ctrl+Shift, Alt ...), then context."""
    weight = sum({"Shift": 1, "Ctrl": 2, "Alt": 4}[m] for m in b.modifiers)
    return KEY_ORDER.index(b.key), b.label or "", weight, b.context


def md_cell(text: str) -> str:
    """Text safe inside a Markdown table cell."""
    return text.replace("|", "\\|").replace("\n", " ")


def generate(root: Path, branch: str = "Net4.8") -> str:
    """The shortcuts page (MyST Markdown) for the client checkout at ``root``."""
    bindings = sorted(code_bindings(root) + hotkey_bindings(root), key=sort_key)
    lines = [
        "---",
        "page-kind: reference",
        "---",
        "",
        "# Keyboard shortcuts",
        "",
        "Every key the Viking client binds by default, so you can see what a key does and which keys are free for a new",
        "hotkey. This page is generated from the client code when the site is built. **=** is the main keyboard's =/+ key,",
        "unshifted (a typed **+** is Shift+=, which steps ten). The number pad's **+** and **-** do the same as **=** and **Minus**.",
        "",
        "- **Always**: works whatever command is running.",
        "- **Hotkey**: an annotation hotkey from the default `UserSettings.xml`; works while no command runs. A volume",
        "  can supply its own settings file, so its hotkeys may differ.",
        "- **In ...**: works only while that command or dialog is active.",
        "",
        "Press F1 in Viking for the help window, which lists the keys of the command that is running.",
        "",
        "## Bound keys",
        "",
        "| Keys | What it does | When |",
        "|---|---|---|",
    ]
    conflicts: list[str] = []
    for b in bindings:
        when = b.context + (", sometimes" if b.conditional else "")
        anyway = " (any modifier)" if b.any_modifiers else ""
        lines.append(f"| {{kbd}}`{md_cell(b.chord())}`{anyway} | {md_cell(b.description)} | {md_cell(when)} |")
        if b.source == USER_SETTINGS:
            for other in bindings:
                if other.always and other.source != USER_SETTINGS and other.takes(b.key, b.modifiers):
                    conflicts.append(f"- {{kbd}}`{md_cell(b.chord())}` ({md_cell(b.description)}) never runs: "
                                     f"{md_cell(other.description)} takes it first.")
    lines += ["", "## Where Enter and F3 continue from", "",
              "Enter, F3 and a left click on empty tissue start a new location linked to the last location you placed, but",
              "only while no command runs (and, for the click, Pen Mode is off) and that location is on another section. Only placing a location (a new",
              "structure or a linked location) sets it; moving, reshaping, retyping and undoing never do. A jump clears it:",
              "F11, F12, Ctrl+G and **Open Last Modified Location**. Backspace jumps back to it and keeps it, so Enter",
              "still continues from it; with none placed in this session, Backspace goes to the last location you modified",
              "on the server (and then Enter continues from nothing)."]
    lines += ["", "## Free keys", "",
              "Letters, digits and F1 to F12 that nothing binds while no command runs, so a new hotkey can use them.",
              "Keys used only inside a command are counted as free. Alt combinations and F10 are left out: Windows uses",
              "them to open the menus.", ""]
    taken_by = [b for b in bindings if b.always]
    for mods in FREE_MODIFIERS:
        free = [k for k in LETTERS + DIGITS + FKEYS
                if k not in SYSTEM_KEYS and not any(b.takes(k, mods) for b in taken_by)]
        name = "+".join(m for m in ("Ctrl", "Shift") if m in mods) or "No modifier"
        shown = ", ".join(("+".join([*[m for m in ("Ctrl", "Shift") if m in mods], KEY_LABELS.get(k, k)]))
                          for k in free)
        lines.append(f"- **{name}**: {shown or 'none'}")
    if conflicts:
        lines += ["", "## Hotkeys that never run", ""] + conflicts
    sources = sorted({b.source for b in bindings})
    lines += ["", "## Sources", "", f"Generated from branch `{branch}`:", ""]
    lines += [f"- [{s}]({GITHUB_BLOB}/{branch}/{s})" for s in sources]
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(generate(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\src\git\Viking-Net4.8")))
