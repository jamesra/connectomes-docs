#!/usr/bin/env bash
# Merge one writer's reviewed files into connectomes-docs main (SKILL.md "Review and merge").
# Copy to the session scratchpad as merge<N>.sh, fill every FILL line, then queue it with runq.sh.
# commit_checked.sh does the staged build, commit and push.
set -e
SITE=/d/src/git/connectomes-docs
TOOLS=$SITE/.cursor/skills/docs-improve-loop/scripts
export DOCS_PY="${DOCS_PY:-D:/src/git/Docs Automatic Improvement Reports/.venv/Scripts/python.exe}"
PY="$DOCS_PY"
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

# FILL: subject (unique: the next queued merge waits for it), body, Docs-Loop trailer, then your session's attribution lines.
MSG=$(mktemp)
cat > "$MSG" <<'EOF'
<Readers>: <what changed>

<what was checked; commands that could not run here>

Docs-Loop: <content|freshness|media>
EOF
bash "$TOOLS/commit_checked.sh" "$MSG" "${PATHS[@]}"
rm -f "$MSG"
