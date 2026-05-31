# VideoKnowledgeAssistant

VideoKnowledgeAssistant is a local-first Windows desktop assistant for taking notes while watching browser videos. It creates a small always-on-top toolbar, records system audio through WASAPI loopback when dependencies are installed, transcribes locally with Faster-Whisper, saves manual screenshots and bookmarks, and finalizes session files.

## What It Creates

Each session is saved under:

```text
Sessions/YYYY-MM-DD_HHMMSS/
```

Files:

- `Transcript.md`
- `Notes.md`
- `Summary.md`
- `Metadata.json`
- `Screenshots/`

## Setup

1. Open PowerShell in this folder.
2. Run:

```powershell
.\run_app.ps1
```

The script creates `.venv`, installs requirements, and starts the desktop toolbar with `python -m app.main`.

You can also double-click:

```text
Start_VideoKnowledgeAssistant.cmd
```

After the first setup completes, this launcher starts the app in the background, so PowerShell does not need to stay open.

To create a Desktop shortcut, run:

```powershell
.\create_desktop_shortcut.ps1
```

## Browser Extension

1. Open Chrome or Brave.
2. Go to `chrome://extensions`.
3. Enable Developer mode.
4. Click Load unpacked.
5. Select this folder:

```text
extension
```

Keep the desktop app running and click Enable Recording before using screenshot pause/resume.

## Local-First Notes

No transcript, screenshot, audio, metadata, or note data is uploaded by this app. Optional summary generation uses local Ollama at `127.0.0.1:11434` only. If Ollama is unavailable, `Summary.md` explains that summary generation was skipped.

## Limitations

The application requires Windows audio and transcription dependencies for full recording/transcription. If PyAudioWPatch or Faster-Whisper is missing or unsupported on the machine, the toolbar still runs and records screenshots/bookmarks, but audio/transcription status is shown as limited.
