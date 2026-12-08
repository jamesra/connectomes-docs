#!/usr/bin/env bash
# Run merge scripts one after another, after an earlier merge has committed.
# Usage (run_in_background): bash runq.sh "<commit subject to wait for, or ->" <merge script> [<merge script> ...]
# Waits (up to 3 hours) until the subject is one of the last 50 commit subjects on main, then runs each script and
# stops at the first one that does not commit. Never wait by grepping process lines: a waiter matches its own.
SITE=/d/src/git/connectomes-docs
SUBJ=$1; shift
cd "$SITE" || exit 1
if [ "$SUBJ" != "-" ]; then
  n=0
  until git log --format=%s -n 50 | grep -qxF -- "$SUBJ"; do
    n=$((n + 1)); [ $n -gt 540 ] && { echo "gave up waiting for: $SUBJ"; exit 1; }
    sleep 20
  done
fi
for m in "$@"; do
  echo "== $m"
  git diff --cached --quiet || { echo "index not clean before $m"; exit 1; }
  out=$(bash "$m" 2>&1); rc=$?
  printf '%s\n' "$out" | grep -v "^warning" | tail -n 4
  if [ $rc -ne 0 ] || printf '%s\n' "$out" | grep -q "NOT-COMMITTED\|index not clean"; then
    echo "queue stopped at $m"; exit 1
  fi
done
