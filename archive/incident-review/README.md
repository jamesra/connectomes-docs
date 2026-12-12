# Archived: post-incident review material

Not published: this folder is outside `source/`, so Sphinx does not build it and the site does not serve it.
Kept so a review process can be restored if one is adopted.

| File | What it is |
|---|---|
| `write-a-post-incident-review.md` | The how-to that was at `how-to/write-a-post-incident-review.html`: a template and where to keep it. |
| `references.md` | The three places that linked to it, as they read when removed. |

Restore:

1. Copy `write-a-post-incident-review.md` to `source/how-to/`.
2. Put back the links in `references.md` (the `what-lives-where.md` row, the `operator-servers.md` bullet, the
   sentence in step 8 of `run-an-incident-from-first-report-to-all-clear.md`).
3. Build with `-W` and check the links.

Step 8 of the incident page (what to record in `notes.txt`) and step 8 of the save-logs page (keep and delete) stay
published: they record the incident, not a review.
