from __future__ import annotations

from pathlib import Path


APP_NAME = "VideoKnowledgeAssistant"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SESSIONS_DIR = PROJECT_ROOT / "Sessions"
BROWSER_HOST = "127.0.0.1"
BROWSER_PORT = 8765
DEFAULT_WHISPER_MODEL = "base"
TRANSCRIPT_CONTEXT_SECONDS = 30


def ensure_project_dirs() -> None:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

