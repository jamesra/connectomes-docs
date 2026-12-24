<#
Screenshots of Hamr for the how-to page: the sign-in window, the left panel after meshing the RC1 example cell, and the list shown
when a label fits several cells.

    powershell.exe -STA -File hamr_window_shots.ps1 -Out <folder>

Needs the installed Hamr Test build and the .NET SDK.  Run with Windows PowerShell 5.1.
Hamr runs on a desktop of its own, so it never takes the keyboard.  WPF draws nothing there with hardware rendering,
so a .NET startup hook, set for this copy only, switches it to software rendering.  The 3D view (Direct3D) stays blank;
hamr_mesh_figure.py draws the mesh instead.  Signing in anonymously rewrites Hamr's remembered sign-in, so the script
saves those settings first and puts them back.  It does the same for the failed-slice list that meshing the cell
writes in Documents\Morphology.
#>
param(
    [Parameter(Mandatory)][string]$Out,
    [string]$Exe = "$env:LOCALAPPDATA\HamrTest\current\Hamr.exe",
    [int]$Cell = 4568    # the example cell Hamr's first-step text names
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path $Exe)) { throw "Install Hamr first: $Exe was not found." }
New-Item -ItemType Directory -Force $Out | Out-Null
$work = New-Item -ItemType Directory -Force (Join-Path $Out 'work')

Set-Content "$work\Hook.csproj" '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0-windows</TargetFramework><UseWPF>true</UseWPF></PropertyGroup></Project>'
Set-Content "$work\StartupHook.cs" 'internal class StartupHook { public static void Initialize() => System.Windows.Media.RenderOptions.ProcessRenderMode = System.Windows.Interop.RenderMode.SoftwareOnly; }'
dotnet build "$work\Hook.csproj" -c Release -nologo -v q | Out-Null
if ($LASTEXITCODE) { throw 'The rendering hook did not build.' }

Add-Type -ReferencedAssemblies UIAutomationClient, UIAutomationTypes, WindowsBase, System.Drawing -TypeDefinition @'
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Imaging;
using System.Runtime.InteropServices; using System.Text; using System.Threading; using System.Windows.Automation;
public static class HiddenDesktop {
    [StructLayout(LayoutKind.Sequential)] struct RECT { public int L, T, R, B; }
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] struct STARTUPINFO { public int cb; public string reserved, desktop, title; public int x, y, w, h, xc, yc, fill, flags; public short show, cbr; public IntPtr r2, i, o, e; }
    [StructLayout(LayoutKind.Sequential)] struct PROCESSINFO { public IntPtr process, thread; public int pid, tid; }
    delegate bool EnumProc(IntPtr h, IntPtr l);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateDesktop(string n, IntPtr d, IntPtr m, int f, uint access, IntPtr sa);
    [DllImport("user32.dll")] static extern bool SetThreadDesktop(IntPtr h);
    [DllImport("user32.dll")] static extern bool SetProcessDpiAwarenessContext(IntPtr c);
    [DllImport("user32.dll")] static extern bool EnumDesktopWindows(IntPtr d, EnumProc cb, IntPtr l);
    [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern bool CreateProcess(string app, string cmd, IntPtr pa, IntPtr ta, bool inherit, uint flags, IntPtr env, string cwd, ref STARTUPINFO si, out PROCESSINFO pi);
    static IntPtr desk; static int pid;

    public static int Start(string exe, string folder) {
        SetProcessDpiAwarenessContext(new IntPtr(-4));  // per-monitor, so window sizes are in real pixels
        desk = CreateDesktop("DocsHamrShots", IntPtr.Zero, IntPtr.Zero, 0, 0x10000000, IntPtr.Zero);
        var si = new STARTUPINFO(); si.cb = Marshal.SizeOf(si); si.desktop = "DocsHamrShots"; PROCESSINFO pi;
        if (!CreateProcess(exe, "\"" + exe + "\"", IntPtr.Zero, IntPtr.Zero, false, 0, IntPtr.Zero, folder, ref si, out pi))
            throw new Exception("CreateProcess " + Marshal.GetLastWin32Error());
        return pid = pi.pid;
    }
    static void OnDesk(Action a) {
        Exception error = null;
        var t = new Thread(() => { try { SetThreadDesktop(desk); a(); } catch (Exception e) { error = e; } });
        t.SetApartmentState(ApartmentState.STA); t.Start(); t.Join();
        if (error != null) throw error;
    }
    static IntPtr Find(string title) {
        IntPtr found = IntPtr.Zero;
        EnumDesktopWindows(desk, (h, l) => { uint p; GetWindowThreadProcessId(h, out p); var s = new StringBuilder(256); GetWindowText(h, s, 256);
            if (p == pid && IsWindowVisible(h) && s.ToString().EndsWith(title)) found = h; return true; }, IntPtr.Zero);
        return found;
    }
    static AutomationElement Window(string title) {
        var h = Find(title); if (h == IntPtr.Zero) throw new Exception("No window " + title);
        return AutomationElement.FromHandle(h);
    }
    public static void WaitFor(string title, int seconds) {
        for (int i = 0; i < seconds; i++) { bool there = false; OnDesk(() => there = Find(title) != IntPtr.Zero); if (there) { Thread.Sleep(2000); return; } Thread.Sleep(1000); }
        throw new Exception("No window " + title);
    }
    public static void Press(string title, string name) {
        OnDesk(() => ((InvokePattern)Window(title).FindFirst(TreeScope.Descendants, new AndCondition(
            new PropertyCondition(AutomationElement.NameProperty, name),
            new PropertyCondition(AutomationElement.ControlTypeProperty, ControlType.Button))).GetCurrentPattern(InvokePattern.Pattern)).Invoke());
    }
    public static void Fill(string title, string id, string value) {
        OnDesk(() => ((ValuePattern)Window(title).FindFirst(TreeScope.Descendants,
            new PropertyCondition(AutomationElement.AutomationIdProperty, id)).GetCurrentPattern(ValuePattern.Pattern)).SetValue(value));
    }
    // The structure box has no automation id: it is the second edit box of the main window (the first is the volume).
    public static void FillEdit(string title, int index, string value) {
        OnDesk(() => ((ValuePattern)Window(title).FindAll(TreeScope.Descendants,
            new PropertyCondition(AutomationElement.ControlTypeProperty, ControlType.Edit))[index].GetCurrentPattern(ValuePattern.Pattern)).SetValue(value));
    }
    public static void WaitForText(string title, string start, int seconds) {
        for (int i = 0; i < seconds; i++) {
            bool there = false;
            OnDesk(() => { foreach (AutomationElement x in Window(title).FindAll(TreeScope.Descendants, new PropertyCondition(AutomationElement.ControlTypeProperty, ControlType.Text)))
                if (x.Current.Name.StartsWith(start)) there = true; });
            if (there) { Thread.Sleep(3000); return; }
            Thread.Sleep(1000);
        }
        throw new Exception("Did not see: " + start);
    }
    public static Bitmap Capture(string title) {
        Bitmap image = null;
        OnDesk(() => { var h = Find(title); RECT r; GetWindowRect(h, out r); image = new Bitmap(r.R - r.L, r.B - r.T);
            using (var g = Graphics.FromImage(image)) { var dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); } });
        return image;
    }
}
'@

function Save-Crop($image, [int]$x, [int]$y, [int]$width, [int]$height, $name) {
    $part = $image.Clone([Drawing.Rectangle]::new($x, $y, $width, $height), $image.PixelFormat)
    $part.Save((Join-Path $Out $name), [Drawing.Imaging.ImageFormat]::Png)
    $part.Dispose(); $image.Dispose()
}
# PrintWindow leaves a black frame where the desktop would draw the window border.
function Save-Window($title, $name) {
    $image = [HiddenDesktop]::Capture($title)
    $frame = 0; while ($image.GetPixel($frame, [int]($image.Height / 2)).R -eq 0) { $frame++ }
    Save-Crop $image $frame 0 ($image.Width - 2 * $frame) ($image.Height - $frame) $name
}

$settings = Join-Path $env:LOCALAPPDATA 'Hamr'
$saved = @(Get-ChildItem $settings -Recurse -Filter user.config -ErrorAction SilentlyContinue |
    ForEach-Object { [pscustomobject]@{ Path = $_.FullName; Bytes = [IO.File]::ReadAllBytes($_.FullName) } })
$report = Join-Path ([Environment]::GetFolderPath('MyDocuments')) "Morphology\RC1_${Cell}_failed_slices.txt"
$oldReport = if (Test-Path $report) { [IO.File]::ReadAllBytes($report) }
$main = 'Viking Mesh'; $signIn = 'sign in'; $choose = 'choose structures'
$process = $null
try {
    $env:DOTNET_STARTUP_HOOKS = "$work\bin\Release\net10.0-windows\Hook.dll"
    $process = Get-Process -Id ([HiddenDesktop]::Start($Exe, $work.FullName))
    [HiddenDesktop]::WaitFor($signIn, 60)
    # Blank any remembered name and password before the picture is taken.
    [HiddenDesktop]::Fill($signIn, 'txtUsername', '')
    [HiddenDesktop]::Fill($signIn, 'txtPassword', '')
    Start-Sleep -Seconds 1
    Save-Window $signIn 'hamr_sign_in.png'
    [HiddenDesktop]::Press($signIn, 'Anonymous')
    [HiddenDesktop]::WaitForText($main, '5 volume', 60)
    [HiddenDesktop]::FillEdit($main, 1, "$Cell")
    [HiddenDesktop]::Press($main, 'Mesh')
    [HiddenDesktop]::WaitForText($main, 'Meshed ', 600)
    # The panel down to Reset Camera only: the status bar names a folder under the user's profile.  Sizes in units of
    # the window's 1600-wide layout, chosen by eye.
    $scale = ([HiddenDesktop]::Capture($main).Width) / 1600
    Save-Crop ([HiddenDesktop]::Capture($main)) ([int](7 * $scale)) ([int](48 * $scale)) ([int](257 * $scale)) ([int](350 * $scale)) 'hamr_panel.png'
    [HiddenDesktop]::FillEdit($main, 1, 'CBb3')
    [HiddenDesktop]::Press($main, 'Mesh')
    [HiddenDesktop]::WaitFor($choose, 60)
    Save-Window $choose 'hamr_choose.png'
}
finally {
    if ($process -and -not $process.HasExited) { $process.Kill() }
    $env:DOTNET_STARTUP_HOOKS = $null
    foreach ($file in $saved) { [IO.File]::WriteAllBytes($file.Path, $file.Bytes) }
    if ($oldReport) { [IO.File]::WriteAllBytes($report, $oldReport) } elseif (Test-Path $report) { Remove-Item $report }
}
Get-ChildItem $Out -Filter *.png | Select-Object Name, Length
