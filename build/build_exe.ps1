$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\pyinstaller.exe" --noconfirm --windowed --name VideoKnowledgeAssistant --paths . app\main.py
Write-Host "Build output: $Root\dist\VideoKnowledgeAssistant"
