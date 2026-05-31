# Simple User Guide

## Start the App

1. Open PowerShell in `VideoKnowledgeAssistant`.
2. Run `.\run_app.ps1`, or double-click `Start_VideoKnowledgeAssistant.cmd`.
3. A small always-on-top toolbar will open.

## Add a Desktop Shortcut

Run this once from the `VideoKnowledgeAssistant` folder:

```powershell
.\create_desktop_shortcut.ps1
```

After that, use the `VideoKnowledgeAssistant` shortcut on your Desktop.

## Minimize the App

Use the normal Windows minimize button in the title bar. Reopen it from the Windows taskbar.

## Load the Browser Extension

1. Open Chrome or Brave.
2. Open `chrome://extensions`.
3. Turn on Developer mode.
4. Click Load unpacked.
5. Choose `VideoKnowledgeAssistant\extension`.

## Record a Video Session

1. Open a video in Chrome or Brave.
2. Click Enable Recording in the toolbar.
3. Watch the video normally. You should still hear audio.
4. Click Screenshot when you want to save the current screen.
5. Add an optional title and notes, then save.
6. Click Important to add a timestamped bookmark.
7. Click Stop Session when finished.

## Find Your Files

Open the newest folder in:

```text
VideoKnowledgeAssistant\Sessions
```

You will find `Transcript.md`, `Notes.md`, `Summary.md`, `Metadata.json`, and saved screenshots.

## Build an EXE

Run:

```powershell
.\build\build_exe.ps1
```

The packaged app will be created in `dist\VideoKnowledgeAssistant`.
