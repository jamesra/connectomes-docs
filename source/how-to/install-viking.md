---
page-kind: how-to
sources:
  - Viking-Net4.8:Documentation/source/index.rst
  - Viking-Net4.8:Clients/Viking/Viking/VikingChannelIdentity.cs
  - Viking-Net4.8:Clients/Viking/Viking/Services/UpdateService.cs
  - Viking-Net4.8:.cursor/skills/deploy-viking-test/SKILL.md
  - "Viking-Net4.8:VikingChangelog.md (version headings, checked 2026-12-06)"
---

# Install Viking

Install the Viking client on a Windows PC, so you can view and trace a {term}`volume`.

```{raw} html
<p><a class="download-button" href="https://websvc.codepharm.net/Software/Viking/Viking-win-Setup.exe">Download Viking for Windows</a></p>
```

## What you need

- 64-bit Windows 10 (version 1903 or later) or Windows 11.
- A graphics card with DirectX 11 (a standard Windows graphics feature). Built-in Intel graphics work.
- A network connection that can reach the volume's servers over HTTPS (port 443): Viking reads images and
  {term}`annotations <annotation>` from them. A network that blocks them is a common cause of install and first-start errors.
- An internet connection: Viking streams the images from the server as you move.

## Install

1. Download [Viking-win-Setup.exe](https://websvc.codepharm.net/Software/Viking/Viking-win-Setup.exe) (about 150 MB).
2. Run it. It installs for your Windows account only, so you need no administrator rights, and it adds **Viking** to
   the Start menu.
3. Viking starts and shows the **Viking Login** window. Continue with
   [Connect to a volume and log in](connect-to-a-volume.md), or, without an account, with
   [Your first Viking session](../tutorials/first-viking-session.md).

The first time each version starts, a **Viking Change Log: what's new in** *version* window lists
that version's changes over the main window. Close it to go on; **Help → Change Log** shows it again, titled **Viking Change Log**.

Viking checks for a new version each time it starts, before the login window (a small **Checking for Updates**
window). When there is one, an **Update Available** dialog asks whether to install it now; **Yes** downloads it,
closes Viking and restarts it on the new version. **No** starts the version you have.

## Test version

Viking Test has fixes before they reach Viking. It installs beside Viking as **Viking Test** with its own Start menu
entry, updates from its own channel, and leaves Viking unchanged. Its installer is not signed, so Windows may warn
that the publisher is unknown. Use it when a Viking developer asks you to try a fix:
[download Viking Test](https://websvc.codepharm.net/Software/VikingTest/Viking-win-Setup.exe).

## Hamr, for 3D meshes

Hamr is a separate program that builds a 3D surface mesh of a traced cell. It is installed on its own: see
[Make a 3D mesh of a cell with Hamr](make-a-3d-mesh-of-a-cell-with-hamr.md).

(viking-versions)=
## Viking versions

The version you run is in the Viking window title.

A version's changes reach Viking Test first and the signed Viking at a later release. The latest version of each and what it changed are in
the [Viking change log](../reference/viking/client/changelog.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| **Windows protected your PC** (SmartScreen), when running the Viking Test installer | The Viking Test installer is not signed. | Click **More info**, then **Run anyway**. |
| **Graphics card not supported** dialog when Viking starts | The graphics card or its driver lacks DirectX 11. | See [Viking error messages](../reference/viking-error-messages.md). |
