$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Launcher = Join-Path $Root "Start_VideoKnowledgeAssistant.cmd"
$ShortcutPath = Join-Path ([Environment]::GetFolderPath("Desktop")) "VideoKnowledgeAssistant.lnk"

if (-not (Test-Path $Launcher)) {
    throw "Launcher not found: $Launcher"
}

$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $Launcher
$Shortcut.WorkingDirectory = $Root
$Shortcut.IconLocation = "$env:SystemRoot\System32\shell32.dll,220"
$Shortcut.Description = "Start VideoKnowledgeAssistant"
$Shortcut.Save()

Write-Host "Desktop shortcut created: $ShortcutPath"
