"""List pages with no row in reference/what-lives-where.md, and rows that link to missing pages.

Usage: python scripts/wlw_gaps.py   (exit 1 when either list is non-empty)
"""

import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "source"
sys.path.insert(0, str(SOURCE / "_ext"))
from wlwcheck import is_missing, linked_pages, pages_needing_rows  # noqa: E402


def main() -> int:
    wlw = SOURCE / "reference" / "what-lives-where.md"
    linked = linked_pages(wlw.read_text(encoding="utf-8"), SOURCE)
    without_rows = sorted(pages_needing_rows(SOURCE) - linked)
    dead = sorted(p for p in linked if is_missing(SOURCE, p))
    print(f"pages without rows: {len(without_rows)}")
    for page in without_rows:
        print("  ", page)
    print(f"dead rows: {len(dead)}")
    for page in dead:
        print("  ", page)
    return 1 if without_rows or dead else 0


if __name__ == "__main__":
    sys.exit(main())
