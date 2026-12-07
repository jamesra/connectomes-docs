---
page-kind: how-to
sources:
  - Viking-Net4.8:Documentation/source/index.rst
  - Viking-Net4.8:Clients/Viking/Viking/VikingChannelIdentity.cs
  - Viking-Net4.8:Clients/Viking/Viking/Services/UpdateService.cs
  - Viking-Net4.8:.claude/skills/deploy-viking-test/SKILL.md
  - "Viking-Net4.8:VikingChangelog.md (version headings, checked 2026-12-06)"
---

# Install Viking

Install the Viking client on a Windows PC, so you can view and trace a volume.

```{raw} html
<p><a class="download-button" href="https://websvc.codepharm.net/Software/Viking/Viking-win-Setup.exe">Download Viking for Windows</a></p>
```

## What you need

- 64-bit Windows 10 (version 1903 or later) or Windows 11.
- A graphics card with DirectX 11. Built-in Intel graphics work.
- A network connection that can reach the volume's servers over HTTPS (port 443): Viking reads images and
  annotations from them. A network that blocks them is a common cause of install and first-start errors.
- An internet connection: Viking streams the images from the server as you move.

## Install

1. Download [Viking-win-Setup.exe](https://websvc.codepharm.net/Software/Viking/Viking-win-Setup.exe) (about 150 MB).
2. Run it. It installs for your Windows account only, so you need no administrator rights, and it adds **Viking** to
   the Start menu.
3. Viking starts and shows the **Viking Login** window. Continue with
   [Connect to a volume and log in](connect-to-a-volume.md).

Viking checks for a new version each time it starts. When there is one, an **Update Available** dialog asks whether
to install it now; **Yes** downloads it, closes Viking and restarts it on the new version.

## Test version

Viking Test has fixes before they reach Viking. It installs beside Viking as **Viking Test** with its own Start menu
entry, updates from its own channel, and leaves Viking unchanged. Its installer is not signed, so Windows may warn
that the publisher is unknown. Use it when a Viking developer asks you to try a fix:
[download Viking Test](https://websvc.codepharm.net/Software/VikingTest/Viking-win-Setup.exe).

(viking-versions)=
## Viking versions

Pages on this site say "from Viking 1.2.157" for changes in a version that may not have reached you yet. The version
you run is in the Viking window title.

| Channel | Version | Date |
|---|---|---|
| Viking (signed release) | 1.2.152 | 2026-11-19 |
| Viking Test (unsigned) | 1.2.156 | 2026-12-04 |
| Next version (not yet released) | 1.2.157 | |

A version's changes reach Viking Test first and the signed Viking at a later release. What each version changed is in
the [Viking change log](../reference/viking/client/changelog.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| **Windows protected your PC** (SmartScreen), when running the Viking Test installer | The Viking Test installer is not signed. | Click **More info**, then **Run anyway**. |
| **Graphics card not supported** dialog when Viking starts (before Viking 1.2.157: a box `Default graphics adapter does not support XNA`) | The graphics card or its driver lacks DirectX 11. | See [Viking error messages](../reference/viking-error-messages.md). |
