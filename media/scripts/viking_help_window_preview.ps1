param([string]$Mode = 'window', [string]$Bin = 'D:\src\git\Viking-Net4.8\Clients\Viking.UI.WPF\bin\Release\net48')
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase, System.Windows.Forms
$bin = $Bin
Get-ChildItem $bin -Filter *.dll | ForEach-Object { try { [Reflection.Assembly]::LoadFrom($_.FullName) | Out-Null } catch {} }

$HI = [Viking.Common.HelpInput]
$HM = [Viking.Common.HelpModifiers]
$HE = [Viking.Common.HelpEntry]
$AA = [Viking.Common.HelpSection]::AlwaysActive

# MeasureCommand.MeasureHelp (Clients/Viking/MeasurementExtension/MeasureCommand.cs)
$measure = @(
    $HE::For($HI::LeftClick, 'Start measuring from this point', $HM::None, $null),
    $HE::For($HI::RightClick, 'Finish measuring', $HM::None, $null),
    [Viking.Common.HelpEntry]::new('Hold to measure a horizontal line', $HM::Shift, $null, $null, $null),
    [Viking.Common.HelpEntry]::new('Hold to measure a vertical line', $HM::Ctrl, $null, $null, $null)
)
# Command.DefaultKeyTable help (Clients/Viking/NGVV/UI/Command/Command.cs)
$defaults = @(
    $HE::For($HI::Escape, 'Cancel command', $HM::None, $null).In($AA),
    $HE::For($HI::Plus, 'Step up a section', $HM::None, $null).In($AA),
    $HE::For($HI::Minus, 'Step down a section', $HM::None, $null).In($AA),
    $HE::For($HI::Plus, 'Step up ten sections', $HM::Shift, $null).In($AA),
    $HE::For($HI::Minus, 'Step down ten sections', $HM::Shift, $null).In($AA),
    $HE::For($HI::PageUp, 'Zoom in', $HM::None, $null).In($AA),
    $HE::For($HI::PageDown, 'Zoom out', $HM::None, $null).In($AA),
    $HE::For($HI::Arrows, 'Move view', $HM::None, $null).In($AA),
    $HE::For($HI::Home, 'Round magnification to nearest power of 2', $HM::None, $null).In($AA)
)

$all = [System.Collections.ObjectModel.ObservableCollection[Viking.Common.HelpEntry]]::new()
foreach ($e in $measure + $defaults) { $all.Add($e) }
$cmdOnly = [System.Collections.ObjectModel.ObservableCollection[Viking.Common.HelpEntry]]::new()
foreach ($e in $measure) { $cmdOnly.Add($e) }

if ($Mode -eq 'bar') {
    $c = [Viking.UI.WPF.HelpBar]::new()
    $c.Entries = $all
    $width = 1200
} else {
    $w = [Viking.UI.WPF.HelpWindow]::new([IntPtr]::Zero)
    $w.CommandPurpose = 'Measure'
    $list = [System.Collections.Generic.List[Viking.Common.HelpEntry]]::new()
    foreach ($e in $defaults) { $list.Add($e) }
    $w.AlwaysActive = $list
    $w.Entries = $cmdOnly
    $c = $w.Content
    $w.Content = $null
    $width = 900
}
$border = [Windows.Controls.Border]::new()
$border.Background = [Windows.Media.Brushes]::White
$border.Child = $c
$border.Measure([Windows.Size]::new($width, [double]::PositiveInfinity))
$border.Arrange([Windows.Rect]::new([Windows.Size]::new($width, $border.DesiredSize.Height)))
$border.UpdateLayout()
[Windows.Threading.Dispatcher]::CurrentDispatcher.Invoke([Action]{}, [Windows.Threading.DispatcherPriority]::Background)
$border.UpdateLayout()

$scale = 2
$bmp = [Windows.Media.Imaging.RenderTargetBitmap]::new([int]($border.ActualWidth * $scale), [int]($border.ActualHeight * $scale), 96 * $scale, 96 * $scale, [Windows.Media.PixelFormats]::Pbgra32)
$bmp.Render($border)
$enc = [Windows.Media.Imaging.PngBitmapEncoder]::new()
$enc.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($bmp))
$f = [IO.File]::Create("$PSScriptRoot\preview-$Mode.png"); $enc.Save($f); $f.Close()
"$($border.ActualWidth) x $($border.ActualHeight)"
