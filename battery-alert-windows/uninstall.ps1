$startupFolder = [Environment]::GetFolderPath("Startup")
$shortcutPath = Join-Path $startupFolder "BatteryAlert.lnk"

if (Test-Path $shortcutPath) {
    Remove-Item $shortcutPath -Force
    Write-Host "Removed startup shortcut: $shortcutPath"
} else {
    Write-Host "No startup shortcut found (already removed?)."
}

Write-Host "If Battery Alert is currently running, right-click its system tray icon and choose Quit to stop it."
Read-Host "Press Enter to close"
