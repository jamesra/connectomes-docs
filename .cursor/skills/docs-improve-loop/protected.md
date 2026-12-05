# Protected: the loop never edits

- Code, tests, configs, compose files, Dockerfiles, CI in any repo (`.github/` in `$SITE` only after asking the user).
- The `site` branch of connectomes-docs (CI writes it) and any `gh-pages` branch; never delete a branch.
- Reference pages in a code repo (API, settings, CLI options, deploy steps): their owners update them; the loop
  reports mismatches (categories.md Freshness). Exception: removing a page the loop has moved to the umbrella.
- Decision records written by other loops (records are never rewritten; a superseding record is theirs to write).
- Files another agent changed today, until its owner answers.
- `STEERING.md`, the user's memory files, agent definitions and rules.
- Anything on the web host (HypV1): ask the `HypV1:` session.
