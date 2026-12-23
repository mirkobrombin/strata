# Starts a game folder on Windows, drives with W held down and keeps a picture of the screen.
# usage: windows-run.ps1 -Folder play -Picture picture.png
param([string]$Folder, [string]$Picture, [int]$Frames = 90)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -Namespace Native -Name Input -MemberDefinition @'
[DllImport("user32.dll")] public static extern void keybd_event(byte key, byte scan, uint flags, UIntPtr extra);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window, out Box box);
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
public struct Box { public int Left, Top, Right, Bottom; }
'@
[void][Native.Input]::SetProcessDPIAware()
$env:STRATA_SOFTWARE = "1"
$env:STRATA_FRAMES = "$Frames"
$env:STRATA_SCALE = "0.375"
$env:STRATA_WIDTH = "960"
$env:STRATA_HEIGHT = "540"
$env:SDL_AUDIODRIVER = "dummy"
$root = (Resolve-Path $Folder).Path
$game = Start-Process "$root\play.exe" -WorkingDirectory $root -PassThru -NoNewWindow -RedirectStandardOutput out.txt -RedirectStandardError err.txt
$handle = $game.Handle
$clock = [Diagnostics.Stopwatch]::StartNew()
$best = 0
while (-not $game.HasExited) {
    if ($clock.Elapsed.TotalMinutes -gt 12) { $game.Kill(); throw "the game did not finish" }
    Start-Sleep -Seconds 2
    $game.Refresh()
    if ($game.HasExited -or $game.MainWindowHandle -eq [IntPtr]::Zero) { continue }
    [void][Native.Input]::SetForegroundWindow($game.MainWindowHandle)
    [Native.Input]::keybd_event(0x57, 0x11, 0, [UIntPtr]::Zero)
    $box = New-Object Native.Input+Box
    if (-not [Native.Input]::GetWindowRect($game.MainWindowHandle, [ref]$box)) { continue }
    $wide = $box.Right - $box.Left
    $high = $box.Bottom - $box.Top
    if ($wide -lt 100 -or $high -lt 100) { continue }
    $image = New-Object Drawing.Bitmap $wide, $high
    $paper = [Drawing.Graphics]::FromImage($image)
    $paper.CopyFromScreen($box.Left, $box.Top, 0, 0, $image.Size)
    $colors = @{}
    for ($y = 40; $y -lt $high; $y += 12) { for ($x = 8; $x -lt $wide; $x += 12) { $colors[$image.GetPixel($x, $y).ToArgb()] = 1 } }
    if ($colors.Count -ge 400) { $best = $colors.Count; $image.Save((Join-Path $PWD $Picture)) }
    $paper.Dispose(); $image.Dispose()
}
[Native.Input]::keybd_event(0x57, 0x11, 2, [UIntPtr]::Zero)
$game.WaitForExit()
Get-Content out.txt, err.txt
"exit $($game.ExitCode), $best colors in the picture, $([int]$clock.Elapsed.TotalSeconds) seconds"
if ($game.ExitCode -ne 0) { throw "the game failed" }
if ($best -lt 400) { throw "the game drew no picture" }
