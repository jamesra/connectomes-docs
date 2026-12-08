---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/Viking/PublishVelopack.ps1
  - Viking-Net4.8:Clients/Viking/Viking/DeployVelopack.ps1
  - Viking-Net4.8:Clients/Viking/Viking/Viking.csproj
  - Viking-Net4.8:Clients/Viking/Viking/VikingChannelIdentity.cs
  - Viking-Net4.8:Clients/Viking/VikingCoreTests/ChangelogTests.cs
  - Viking-Net4.8:VikingChangelog.md
  - Viking-Net4.8:.cursor/rules/user-changelog.mdc
  - Viking-Net4.8:.cursor/skills/deploy-viking-test/SKILL.md
---

# Release a Viking client build

Pack the Viking client from the `Net4.8` branch and put it on an update feed: first the unsigned **Viking Test**
channel, then, once testers are happy, the signed production channel that every annotator's Viking updates from.

Annotators trace from whatever build their Viking last updated to. A bad release can place annotations wrong on every
workstation at once, so a change goes to Viking Test first, and testers check it on real volumes before the signed
release. How a client release fits with the other deploy routes:
[From a commit to a running service](../explanation/from-a-commit-to-a-running-service.md). How users install either
channel: [Install Viking](install-viking.md).

```{important}
These steps were read from the scripts and the `deploy-viking-test` skill, not run for this page. Both scripts write
to a live update feed; installed clients pick up what you deploy. Only the maintainer, who holds the code-signing
key, makes a signed production release.
```

## The two channels

| | Viking Test | Viking (production) |
|---|---|---|
| Pack id | `VikingTest` | `Viking` |
| Start menu name | Viking Test | Viking |
| Links it registers | `viking-test://` | `viking://` |
| Feed | `https://websvc.codepharm.net/Software/VikingTest` | `https://websvc.codepharm.net/Software/Viking` |
| Signed | No (Windows warns on install) | Yes, with the maintainer's hardware key |
| Local output folder | `Clients/Viking/Viking/releases-test` | `Clients/Viking/Viking/releases` |
| Who may deploy | Developers and agents | The maintainer only |

Both are the same code. The build switch `/p:VikingTestChannel=true` (set by `-TestChannel`) changes only the name,
icon, link protocol and feed (`VikingChannelIdentity.cs`). The two install side by side.

Both scripts print their full help with `-Help`. Each does one half of the job:
`PublishVelopack.ps1` builds and packs, `DeployVelopack.ps1` copies the pack to a feed.

## Before either release

1. Work in the Viking `Net4.8` checkout and bring it up to date (`git pull --ff-only`). If the pull cannot be merged
   cleanly, abort it and release from your last good commit; say so in the announcement.
2. Commit everything. A build from uncommitted changes carries `.dirty` in its version, and the product version names
   the commit it was built from.
3. Set the version. The pack takes `ApplicationVersion` from `Clients/Viking/Viking/Viking.csproj` (the fourth part is
   dropped). A Viking Test deploy does not raise it, so when it equals the last Test build (the "Last Viking Test
   build" line at the top of `VikingChangelog.md`), raise the patch number of `ApplicationVersion`, `FileVersion` and
   `AssemblyVersion` by hand before packing; installed clients update only to a higher version.
4. Update `VikingChangelog.md` so its newest heading is the version in `Viking.csproj` and its bullets cover the
   changes ([The Viking user changelog](../reference/the-viking-user-changelog.md) has the rules and the tests).
5. Run the client tests ([Build and test the tools from source: Viking client](build-and-test-from-source.md#viking-client-net48)),
   then commit the version and changelog together.

To see what each feed serves now, read its `releases.win.json` (sort the versions numerically):

```powershell
curl.exe -s https://websvc.codepharm.net/Software/VikingTest/releases.win.json
```

## Release to Viking Test

The maintained procedure is the `deploy-viking-test` skill in Viking `Net4.8`
(`.cursor/skills/deploy-viking-test/SKILL.md`); this is a summary of it.

1. Name the changelog's newest heading `## <version> — <today> (Viking Test, unsigned)` and mark fixes for test-only
   bugs ([Test-only bugs and folding](../reference/the-viking-user-changelog.md#viking-changelog-folding)).
   Commit.
2. From `Clients/Viking/Viking`, build and pack:

   ```powershell
   .\PublishVelopack.ps1 -TestChannel
   ```

   It builds with `/p:VikingTestChannel=true`, skips all signing, and writes `releases-test\` with the
   `VikingTest-<version>-full.nupkg`, `RELEASES` and the installer. It names the installer
   `Viking-win-Setup.exe` (the same name as production; the folder tells the two apart).
3. Copy the pack to the Test feed's folder on the web host (ask the maintainer for the share path):

   ```powershell
   .\DeployVelopack.ps1 -TestChannel -ServerPath <feed share>\Software\VikingTest
   ```

   It copies `releases-test\*`, checks that the installer and `RELEASES` arrived, and does not change `Viking.csproj`.
4. Check the installer downloads:
   `https://websvc.codepharm.net/Software/VikingTest/Viking-win-Setup.exe`.
5. Once the feed is live, set the "Last Viking Test build" line in the changelog's top comment to this version and
   date, and commit.
6. Announce it in the `#betatest` Slack channel: the version, the install link, and the user-visible changes since the
   last Test build, written for annotators (hotkeys, menus, dialogs, fixes they could notice). The skill has the
   message shape.

## Release to production (maintainer)

This needs the .NET SDK, the Windows SDK (`signtool.exe`) and the hardware key that holds the code-signing
certificate, plugged in for the whole run.

1. Fold the changelog sections since the last signed release into one `## <version> — <today> (release)` section
   ([Test-only bugs and folding](../reference/the-viking-user-changelog.md#viking-changelog-folding)).
   Commit.
2. From `Clients/Viking/Viking`, build, sign and pack:

   ```powershell
   .\PublishVelopack.ps1
   ```

   It builds Release, signs every `.exe` and `.dll` it built that has no valid signature (other vendors' files keep
   theirs; the key asks for its PIN once per batch), packs into `releases\`, then signs the installer. A previous
   full package in `releases\`, or one downloaded from the feed, lets it make a smaller delta package as well.
3. Copy the pack to the production feed's folder:

   ```powershell
   .\DeployVelopack.ps1 -ServerPath <feed share>\Software\Viking
   ```

   After it has checked the copy, it raises the patch number of `ApplicationVersion`, `FileVersion` and
   `AssemblyVersion` in `Viking.csproj`, so the next build is newer. If the check fails it leaves the version alone.
4. Rename the changelog's top heading to the new version with "not yet released", and commit it with the raised
   version.
5. Check the feed's `releases.win.json` lists the new version.

An aborted publish needs no clean-up: a re-run signs only files that are still unsigned, and `releases\` keeps the
previous full package.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Error: signtool.exe not found.` | The Windows SDK is not installed (production only). | Install the Windows SDK. |
| `Error: Failed to sign <n> file(s) after <m> batch attempts:` | The signing key is unplugged, or the PIN was wrong. | Plug the key in and run `PublishVelopack.ps1` again. |
| `Error: Failed to sign Setup.exe (exit code <n>)` | As above, at the installer step. | As above. |
| `Warning: Failed to download previous release (exit code <n>)` | No earlier full package locally or on the feed. | Not an error: this release has no delta package. |
| `Error: Version format '<v>' is not SemVer compliant` | `-Version` or `ApplicationVersion` is not `X.Y.Z`. | Fix the version in `Viking.csproj`, or pass `-Version X.Y.Z`. |
| `Error: version <v> is already deployed to <feed>. Raise ApplicationVersion in Viking.csproj (or pass -Version).` | The pack folder already holds this version and the feed serves it. | Raise the patch number ("Before either release", step 3) and pack again. |
| `Error: Releases directory not found at <path>` | `DeployVelopack.ps1` ran before `PublishVelopack.ps1`, or without `-TestChannel` after a Test pack. | Run the publish first; use the same `-TestChannel` setting for both. |
| `Error: Required files not found:` | `RELEASES` or the installer is missing from the pack folder. | Run `PublishVelopack.ps1` again and read its errors. |
| `Error: ServerPath parameter is required when using Copy deployment method` | No `-ServerPath`. | Pass the feed folder. |
| `Warning: Could not verify all required files were deployed` | The copy did not land; the version was not raised. | Check the share, then run `DeployVelopack.ps1` again. |
| `ChangelogTests` fails | The changelog breaks one of its rules. | See [its failure messages](../reference/the-viking-user-changelog.md#viking-changelog-failures). |

## Related pages

- [Install Viking](install-viking.md): what users do with each channel.
- [Make a change that spans repositories](make-a-cross-repo-change.md): deploy servers before the client that needs
  them.
