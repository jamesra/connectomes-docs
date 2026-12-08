#!/usr/bin/env bash
# Merge one writer's reviewed files into connectomes-docs main (SKILL.md "Review and merge").
# Copy to the session scratchpad as merge<N>.sh, fill every FILL line, then queue it with runq.sh.
# Commits and pushes only when the staged build and check_examples are both clean; else prints NOT-COMMITTED.
set -e
SITE=/d/src/git/connectomes-docs
TOOLS=$SITE/.cursor/skills/docs-improve-loop/scripts
PY="${DOCS_PY:-D:/src/git/Docs Automatic Improvement Reports/.venv/Scripts/python.exe}"
S=/d/nornir-test-output/staged
cd "$SITE"
export GITHUB_TOKEN=$(gh auth token)
git diff --cached --quiet || { echo "index not clean"; exit 1; }

# FILL: every path this merge commits (pages, start pages, media scripts, media/manifest.json when media is merged).
PATHS=(source/how-to/example.md source/start/annotator.md)

# FILL (or leave TAG empty): media. TAG is the release the main session assigned (media-<YYYY-MM-DD><letter>).
TAG=
OUT=            # the writer's output folder, e.g. /d/nornir-test-output/<topic>/out
DIR=            # folder under $MEDIA, e.g. viking-clips
NOTE=""         # one-line release note
ENTRIES=()      # the writer's manifest-entry JSON files
if [ -n "$TAG" ]; then
  M=/d/Docker/Data/connectomes-docs/media/$DIR; mkdir -p "$M"; cp "$OUT"/* "$M"/
  gh release view "$TAG" -R jamesra/connectomes-docs >/dev/null 2>&1 ||
    gh release create "$TAG" "$OUT"/* -R jamesra/connectomes-docs -t "$TAG" -n "$NOTE" | tail -1
  "$PY" "$TOOLS/merge_manifest.py" "${ENTRIES[@]}" | tail -1
fi

# FILL: start-page entries from the writer's report (one call each; key = text found once on the page).
# "$PY" "$TOOLS/start_page_insert.py" source/start/annotator.md "[Existing entry]" $'- [New page](../how-to/example.md):\n  one-line summary.'

git add -- "${PATHS[@]}"
echo "staged $(git diff --cached --name-only | wc -l)"

rm -rf -- "${S:?}"; git checkout-index -a --prefix="$S/"; cd "$S"
"$PY" scripts/pull_reference.py >/dev/null 2>&1
for i in 1 2 3; do "$PY" scripts/fetch_media.py > f.log 2>&1 && break; done
"$PY" -m sphinx -W --keep-going -q -b html source "$S/_build" > b.log 2>&1 || true
grep -v "^$" b.log | head -8 | cut -c1-250
"$PY" scripts/check_examples.py --offline > c.log 2>&1 || true
tail -n 1 c.log; grep FAIL c.log | head -n 5
cd "$SITE"

if [ ! -s "$S/b.log" ] && ! grep -q FAIL "$S/c.log"; then
# FILL: subject (unique: the next queued merge waits for it), body, Docs-Loop trailer, then your session's attribution lines.
git commit -q -F - <<'MSG'
<Readers>: <what changed>

<what was checked; commands that could not run here>

Docs-Loop: <content|freshness|media>
MSG
git push -q origin main && git log --oneline -1 | cut -c1-70
else
  echo "NOT-COMMITTED; unstage with: git restore --staged -- ${PATHS[*]}"
fi
