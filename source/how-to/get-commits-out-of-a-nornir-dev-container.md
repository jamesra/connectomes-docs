---
page-kind: how-to
sources:
  - nornir:nornir-docker/compose.cursor-dev.yaml (cursor-dev binds the checkout at /workspace; cursor-dev-clone uses the cursor-dev-work volume; NORNIR_TESTOUTPUT_HOST bound at /tmp/nornir-test-output; optional env_file)
  - nornir:nornir-docker/run-cursor-dev.ps1 (compose run --rm; -Clone picks cursor-dev-clone)
  - nornir:nornir-docker/cursor-dev-entry.sh (ensure_clone_strategy: fetch, checkout, pull --ff-only, NORNIR_CLONE_REFRESH wipes /workspace)
  - nornir:nornir-docker/submodule-sync.sh (GITHUB_TOKEN rewrites github.com URLs only when set; full submodule update in clone mode)
  - nornir:nornir-docker/dev/example.cursor-dev.run.env (no GITHUB_TOKEN)
  - nornir:nornir-docker/dev/Dockerfile (git installed; CMD bash; no git identity, no core.autocrlf)
  - nornir:.cursor/skills/nornir-commit-push/SKILL.md (the dev container has no GitHub credentials; push from the host)
  - nornir:.cursor/skills/nornir-docker-devcontainer/SKILL.md (cursor-dev and cursor-dev-clone; volumes)
  - "Checked 2026-12-07 on the dev box, in a throwaway nornir:dev-cursor-base container on a scratch clone: push error text, the CRLF status, commits visible on the host, bundle create from a read-only mount, fetch and fast-forward on the host"
---

# Get commits out of a Nornir dev container

Move commits you made in the Nornir programmer shell to GitHub: the container has no GitHub credentials, so the push
runs on the host.

The [programmer shell](nornir-programmer-shell.md) does not get a GitHub token unless one is added to its settings
file, and the shipped example has none. A push from inside fails; run by an agent (no terminal) it says:

```text
fatal: could not read Username for 'https://github.com': No such device or address
```

In an interactive shell git asks for a username instead; GitHub does not accept a password there.

Keep it that way: commit wherever is convenient, push from Windows, where your GitHub login is. How the commits reach
Windows depends on the mode the shell runs in:

| You started the shell with | `/workspace` is | Your commits are |
|---|---|---|
| `D:\Docker\stack.ps1 nornir-dev shell` or `run-cursor-dev.ps1` (service `cursor-dev`) | Your Windows checkout, bind-mounted | Already in the Windows checkout. Go to [Mounted checkout](#mounted-checkout). |
| `run-cursor-dev.ps1 -Clone` (service `cursor-dev-clone`) | The `cursor-dev-work` Docker volume | Only in that volume. Go to [Clone in a volume](#clone-in-a-volume). |

Work only in a shell you started. Don't `docker exec` into, or reuse, a dev container someone else (or another agent
session) started: ask its owner to get their commits out.

(mounted-checkout)=
## Mounted checkout

1. **Commit on Windows if you can.** Edit and test in the container, then commit from a Windows shell; Git for
   Windows converts line endings the way the repositories expect.

2. **If you commit inside the container, set line endings and your name first.** The host's `core.autocrlf=true`
   comes from Git for Windows' system config, which the container does not have. Without it, Linux git sees every
   CRLF file in a package without a `.gitattributes` as changed, and `git add` would commit whole-file rewrites. In
   the shell, once per start (`--rm` discards the settings on exit):

   ```bash
   git config --global core.autocrlf true
   git config --global user.name "<your name>"
   git config --global user.email "<your GitHub email>"
   ```

   Then commit inside each package as on Windows, by path, e.g.
   `git -C /workspace/nornir-imageregistration commit -m "<what and why>" -- <paths you changed>`.

3. **Check the commits on Windows.** From the Nornir checkout in PowerShell, for each package you changed:

   ```powershell
   git -C nornir-imageregistration log --oneline origin/dev..HEAD
   git -C nornir-imageregistration show --stat HEAD
   ```

   A commit that changes far more lines than you edited is a line-ending rewrite: undo it with
   `git -C <package> reset --soft HEAD~1`, then stage it again on Windows.

4. **Push from Windows**, packages first, then the umbrella pointer:
   [Ship a Nornir change across submodules](ship-a-nornir-change-across-submodules.md), from step 3.

(clone-in-a-volume)=
## Clone in a volume

The `cursor-dev-work` volume outlives the container, but the next `-Clone` start is not a safe way back to it: the
start script checks out `NORNIR_CLONE_BRANCH` and pulls, then checks out the commits the umbrella records in every
package, which leaves commits on a package's detached `HEAD` unreferenced. `NORNIR_CLONE_REFRESH=1` deletes the
volume's contents. Copy your commits out first, as git bundles.

1. **Write a bundle per repository** into `/tmp/nornir-test-output`, which is `D:\nornir-test-output` on Windows
   (`NORNIR_TESTOUTPUT_HOST`). In the shell, for each package with commits and for the umbrella:

   ```bash
   git -C /workspace/nornir-imageregistration log --oneline origin/dev..HEAD
   git -C /workspace/nornir-imageregistration bundle create /tmp/nornir-test-output/nornir-imageregistration.bundle origin/dev..HEAD
   ```

   Use each package's branch from `.gitmodules` in place of `dev`
   (table "Branches and CI per repository" in
   [Ship a Nornir change across submodules](ship-a-nornir-change-across-submodules.md)).

   If the shell has already exited, read the volume from a throwaway container instead of starting another `-Clone`
   shell. It mounts the volume read-only and changes nothing (PowerShell):

   ```powershell
   docker run --rm --entrypoint git -v nornir-docker_cursor-dev-work:/workspace:ro -v D:/nornir-test-output:/out nornir:dev-cursor-base -C /workspace/nornir-imageregistration bundle create /out/nornir-imageregistration.bundle origin/dev..HEAD
   ```

   The volume is named after the compose project; `docker volume ls` lists it.

2. **Bring the commits into your Windows checkout**, on the package's branch, as a fast-forward:

   ```powershell
   git -C nornir-imageregistration switch dev
   git -C nornir-imageregistration fetch D:\nornir-test-output\nornir-imageregistration.bundle HEAD
   git -C nornir-imageregistration merge --ff-only FETCH_HEAD
   ```

   `fatal: Not possible to fast-forward, aborting.` means the Windows branch has commits the bundle lacks: compare
   `git -C <package> log --oneline HEAD...FETCH_HEAD` and rebase or merge as for any diverged branch.

3. **Check and push** as in steps 3 and 4 of [Mounted checkout](#mounted-checkout).

4. **Delete the bundles** you made in `D:\nornir-test-output`, by name.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `fatal: could not read Username for 'https://github.com': No such device or address`, or a `Username for 'https://github.com':` prompt | A push from the container, which has no credentials. | Push from Windows (this page). |
| Every file shows ` M` in `git status` inside the container; `git diff --ignore-cr-at-eol --stat` shows nothing | No `core.autocrlf` in the container. | Mounted checkout, step 2. |
| `Author identity unknown` | No `user.name` or `user.email` in the container. | Mounted checkout, step 2. |
| `fatal: cannot change to '/workspace/<package>': No such file or directory` or `fatal: Need a repository to create a bundle.` | The path after `-C` is not a repository folder in `/workspace`. | `ls /workspace` and use the package's folder. |
| `cursor-dev-entry: git pull --ff-only failed; set NORNIR_CLONE_REFRESH=1 to re-clone.` | A `-Clone` start found local commits that diverge from the remote branch. | Don't set `NORNIR_CLONE_REFRESH=1` until the commits are out: make bundles with the throwaway container (step 1). |
