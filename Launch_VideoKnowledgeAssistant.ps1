$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Pythonw = Join-Path $Root ".venv\Scripts\pythonw.exe"

if (-not (Test-Path $Pythonw)) {
    Start-Process powershell.exe -ArgumentList @(
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", "`"$Root\run_app.ps1`""
    ) -WorkingDirectory $Root
    exit
}

Start-Process $Pythonw -ArgumentList @("-m", "app.main") -WorkingDirectory $Root -WindowStyle Hidden
