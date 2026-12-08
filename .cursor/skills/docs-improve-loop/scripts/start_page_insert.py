"""Insert a list entry into a start page right after an existing entry.

Usage: python start_page_insert.py <page> <key> <line>

<key> is text that occurs exactly once in <page> (usually the link text of the entry to follow, e.g.
"[Read the mosaic report]"). <line> is inserted after the end of that entry: before the next "- " list item, the
next "## " heading or the next blank line, whichever comes first. A multi-line entry is passed with real newlines,
e.g. from bash: $'- [Title](../how-to/page.md):\n  one-line summary.'
The file's encoding (UTF-8) and line endings are kept.
"""
import sys


def after(p, key, line):
    t = open(p, encoding="utf-8", newline="").read()
    assert t.count(key) == 1, key
    i = t.index(key)
    ends = [x for x in (t.find("\n- ", i + 3), t.find("\n## ", i), t.find("\n\n", i)) if x != -1]
    j = min(ends) if ends else len(t.rstrip("\n"))
    open(p, "w", encoding="utf-8", newline="").write(t[:j] + "\n" + line + t[j:])


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    after(*sys.argv[1:])
    print("inserted after", sys.argv[2])
