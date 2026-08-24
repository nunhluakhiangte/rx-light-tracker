$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Installing Python dependencies..."
pip install -r (Join-Path $scriptDir "requirements.txt")

$pythonw = (Get-Command pythonw -ErrorAction SilentlyContinue).Source
if (-not $pythonw) {
    Write-Host "ERROR: 'pythonw' was not found on PATH." -ForegroundColor Red
    Write-Host "Install Python from https://python.org and check 'Add python.exe to PATH' during setup, then re-run this script." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

$startupFolder = [Environment]::GetFolderPath("Startup")
$shortcutPath = Join-Path $startupFolder "BatteryAlert.lnk"

$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($shortcutPath)
$Shortcut.TargetPath = $pythonw
$Shortcut.Arguments = "`"$scriptDir\battery_alert.py`""
$Shortcut.WorkingDirectory = $scriptDir
$Shortcut.WindowStyle = 7
$Shortcut.Description = "Battery Alert - plays a sound on full/low battery"
$Shortcut.Save()

Write-Host "Startup shortcut created at: $shortcutPath"
Write-Host "Starting Battery Alert now..."
Start-Process -FilePath $pythonw -ArgumentList "`"$scriptDir\battery_alert.py`"" -WorkingDirectory $scriptDir

Write-Host ""
Write-Host "Done! Battery Alert is running now and will start automatically every time you log in to Windows."
Read-Host "Press Enter to close"
