---
page-kind: how-to
sources:
  - Viking-Net4.8:global.json
  - Viking-Net4.8:.gitignore (Properties/launchSettings.json is ignored)
  - Viking-Net4.8:Clients/Viking.sln (VikingCore is the first project)
  - Viking-Net4.8:Clients/Viking/Viking/Viking.csproj (x64, modules copied to Modules\, debug_output.txt, Microsoft.Diagnostics.Runtime in Debug only)
  - "Viking-Net4.8:Clients/Viking/Viking/Program.cs (CommandLineOptions -v/-u/-p, TryBypassSplash, ShowLoginWindowFromDialog, CreateDebugListener, PruneSessionLogs, WriteStartupMarker, --version)"
  - Viking-Net4.8:Clients/Viking/Viking/UiHangWatchdog.cs (Debug builds, skipped under a debugger)
  - Viking-Net4.8:Clients/Viking/Viking/VikingProtocolRegistration.cs (RegisterIfNeeded on every start)
  - Viking-Net4.8:Clients/Viking/Viking/VikingSingleInstance.cs (deep links forwarded to a running Viking)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/GpuExceptionHandling.cs (UnhandledExceptionMode.CatchException, "Viking error" dialog)
  - Viking-Net4.8:Clients/Viking/NGVV/ProcessTermination.cs (Trace.Flush at exit)
  - Viking-Net4.8:Clients/Viking/NGVV/ExitStallDump.cs
  - Viking-Net4.8:Directory.Build.props
  - "Checked against Net4.8 682ddb8b0 and the session logs of Debug, Release and installed (1.2.152) builds on a dev box, Visual Studio 2026 (18.7), 2026-12-06"
---

# Debug the Viking client

Run the Viking client under a debugger, read its trace output and session log, and attach to a Viking that is
already running.

This page is for the client annotators install, built from the `Net4.8` branch. Build it once first
([Build and test the tools from source](build-and-test-from-source.md#viking-client-net48)); if you have never changed
Viking, [Your first change to Viking](../tutorials/your-first-change-to-viking.md) walks you through a clone. The
servers have their own pages: [Run the WCF annotation server locally](run-the-wcf-annotation-server-locally.md),
[Debug the IIS services](debug-the-iis-services.md) and
[Debug the Identity server locally](debug-the-identity-server-locally.md).

You need Visual Studio with the **.NET desktop development** workload, new enough for the .NET 10 SDK that
`global.json` asks for (checked with Visual Studio 2026).

## 1. Start Viking under the debugger

1. Close any Viking you started from the same build folder; it locks the output (`MSB3027`).
2. Open `Clients\Viking.sln` in Visual Studio.
3. In **Solution Explorer**, right-click **Viking** and choose **Set as Startup Project**. The solution's first
   project is the `VikingCore` library, which cannot be started.
4. Choose the **Debug** configuration and press **F5**.

   Visual Studio builds Viking and the three modules it loads at run time (WebAnnotation, Measurement,
   LocalBookmarks) and copies the modules into `Clients\Viking\Viking\bin\Debug\net48\Modules\`.

5. Sign in and open a volume as an annotator does ([Connect to a volume](connect-to-a-volume.md)). RC1 needs no
   account: choose **Anonymous**.

Every start of a Viking build points `viking://` links on your Windows account at that build's `Viking.exe`
(`HKCU\Software\Classes\viking`). After a debugging session, links open your Debug build until the installed Viking
starts once again.

### Skip the login window (image display only)

To reach the viewer faster while you debug tile loading or drawing, give Viking a volume on the command line. In
Visual Studio: right-click **Viking** > **Properties** > **Debug** > **Open debug launch profiles UI**, and set
**Command line arguments** to:

```text
-v https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML
```

Visual Studio saves this in `Clients\Viking\Viking\Properties\launchSettings.json`, which git ignores.

This route skips the Identity server: Viking passes the `-u` and `-p` user (by default the anonymous account) to the
annotation server but gets no sign-in token, so section corrections and segmentation are off. Debug anything that
needs them through the login window.

## 2. Stop at the line that failed

Viking catches exceptions on the UI thread and shows them in a **Viking error** dialog with a **Copy** button, then
carries on. Under the debugger that means an exception does not stop the program.

1. Open **Debug > Windows > Exception Settings**.
2. Tick **Common Language Runtime Exceptions** to stop where any exception is thrown, or search for one type (for
   example `System.NullReferenceException`) and tick only that.
3. Repeat what the annotator did.

From Viking 1.2.157 ([versions](install-viking.md#viking-versions)) the dialog's exception is also written to the
session log as `Unhandled UI exception: <exception>`. With an older Viking it is not, so when an annotator reports
one, ask for the copied text.

To stop in startup code before you can set a breakpoint, add `System.Diagnostics.Debugger.Launch();` at the top of
`Main` in `Clients\Viking\Viking\Program.cs`, start `Viking.exe` from File Explorer and pick your Visual Studio
in the dialog. Remove the line before you commit.

## 3. Read the trace output

Viking writes its trace messages (`Trace.WriteLine`) to two places at once:

| Where | When to use it |
|---|---|
| Visual Studio's **Output** window (**Show output from: Debug**) | While you debug. Lines appear as they are written. |
| The session log, `%LOCALAPPDATA%\Viking\Logs\<MM.dd.yyyy HH.mm.ss>.log` | After the fact, and for builds you did not start from Visual Studio |

Each line starts with its category, for example `Viking: Loading: <volume URL>` or `Geometry: Native MKL library
loaded`, so you can search a log by category. The first line names the log file
(`[Viking] Startup log: <path>`). The same line is added to `debug_output.txt` next to `Viking.exe`, which each
build resets, so you can find the newest log of a build without opening the folder.

Debug builds also write `Debug.WriteLine` messages; Release builds and the installed Viking do not.

The log is buffered. When Viking closes normally it writes everything, but **Stop Debugging** (Shift+F5) ends the
process at once and the last lines never reach the file: from 1.2.157 at most about the last 2 seconds (the log is
flushed every 2 s), before that everything since the last flush. Close Viking from its window when you need the full
log, or read the **Output** window.

Viking keeps the newest 50 session logs. The other files in the folder (hang captures, exit-stall dumps, GPU reset
logs) and what each is for: [Viking's local files](../reference/vikings-local-files.md), section Logs.

### See trace output without a debugger

The trace messages also go to the Windows debug output stream. To watch them from an installed Viking or a build
started outside Visual Studio, run Sysinternals [DebugView](https://learn.microsoft.com/sysinternals/downloads/debugview)
before you start Viking.

## 4. Attach to a Viking that is already running

Use this when the problem shows up only after a long session, or in a build started from File Explorer.

1. In Visual Studio, choose **Debug > Attach to Process**.
2. Set **Connection type** to **Local** and, under **Code type**, choose **Managed (.NET Framework 4.x)**.
3. Pick `Viking.exe` and choose **Attach**.

Breakpoints work only in your own build, where the `.pdb` files sit next to the program. The installed Viking ships
without them: attached to it you see exceptions, threads and the module names on each stack, not source lines. To
debug what an annotator sees, build the same commit and run that. The commit is the part after `+` in the
**Product version** of `Viking.exe` (right-click > **Properties** > **Details**).

### When the window freezes

- **Under the debugger:** choose **Debug > Break All**, then **Debug > Windows > Parallel Stacks**. The UI thread is
  the one in `Application.Run`.
- **A Debug build started outside the debugger** writes every thread's stack to
  `%LOCALAPPDATA%\Viking\Logs\hang-<date>.txt` when the window stops answering for a second. It does nothing under
  a debugger, and Release builds don't have it.
- **Viking hangs while closing:** it saves a memory dump, `exit-stall-<date>-<process>.dmp`, in the same folder.
  Open the `.dmp` in Visual Studio (**File > Open > File**) and choose **Debug with Managed Only**.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `A project with an Output Type of Class Library cannot be started directly` | The startup project is `VikingCore`. | Step 1.3: set **Viking** as the startup project. |
| Build fails with `MSB3027` or `MSB3021` (file locked) | A `Viking.exe` from this build folder is still running. | Close it and build again. |
| A breakpoint in WebAnnotation or Measurement stays hollow | The module in `bin\Debug\net48\Modules\` is from an older build, or its symbols were not found. | Build the **Viking** project again (it copies the modules), and check **Debug > Windows > Modules** for the module's symbol status. |
| Viking closes at once when started with a `viking://` link | A Viking with that volume open was already running, and the link was handed to it. | Close the other Viking, or start yours without a link. |
| A `viking://` link opens your Debug build instead of the installed Viking | Each start points the link at the build that started. | Start the installed Viking once. |
| The session log stops before the failure | The debugger ended Viking before the log was written out. | Close Viking from its window, or read the **Output** window. |
| The login window opens although you set `-v` | Viking could not parse the arguments. It reads only `-v`, `-u`, `-p` and `viking://` links, and its parse error goes to a console that a Windows program does not have. | Check the **Command line arguments** in the launch profile. |
