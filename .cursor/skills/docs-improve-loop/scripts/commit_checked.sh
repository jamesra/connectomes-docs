#!/usr/bin/env bash
# Stage the given connectomes-docs paths, build the staged tree, and commit and push only when the Sphinx build and
# check_examples are both clean; else print NOT-COMMITTED.
# Usage: bash commit_checked.sh <message file> <path>...
# The message file holds the subject, body, Docs-Loop trailer and your session's attribution lines.
set -e
SITE=/d/src/git/connectomes-docs
PY="${DOCS_PY:-D:/src/git/Docs Automatic Improvement Reports/.venv/Scripts/python.exe}"
S=/d/nornir-test-output/staged
MSG=$(realpath "$1"); shift
cd "$SITE"
export GITHUB_TOKEN=$(gh auth token)
git diff --cached --quiet || { echo "index not clean"; exit 1; }
git add -- "$@"
echo "staged $(git diff --cached --name-only | wc -l)"

rm -rf -- "${S:?}"; git checkout-index -a --prefix="$S/"; cd "$S"
"$PY" scripts/pull_reference.py >/dev/null 2>&1
for i in 1 2 3; do "$PY" scripts/fetch_media.py > f.log 2>&1 && break; done
"$PY" -m sphinx -W --keep-going -q -b html source "$S/_build" > b.log 2>&1 || true
grep -v "^$" b.log | head -n 8 | cut -c1-250
"$PY" scripts/check_examples.py --offline > c.log 2>&1 || true
tail -n 1 c.log; grep FAIL c.log | head -n 5
clean=; if [ ! -s b.log ] && ! grep -q FAIL c.log; then clean=1; fi
cd "$SITE"
rm -rf -- "${S:?}"

if [ -n "$clean" ]; then
  git commit -q -F "$MSG"
  git push -q origin main && git log --oneline -1 | cut -c1-70
else
  echo "NOT-COMMITTED; unstage with: git restore --staged -- $*"
fi
