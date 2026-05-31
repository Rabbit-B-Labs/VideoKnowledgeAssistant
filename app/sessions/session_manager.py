from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from app.config import SESSIONS_DIR


def now_stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H%M%S")


def display_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class SessionManager:
    root: Path = SESSIONS_DIR
    folder: Path | None = None
    started_at: str | None = None
    transcript_chunks: list[dict[str, Any]] = field(default_factory=list)
    events: list[dict[str, Any]] = field(default_factory=list)

    @property
    def is_active(self) -> bool:
        return self.folder is not None

    @property
    def transcript_path(self) -> Path:
        return self._require_folder() / "Transcript.md"

    @property
    def notes_path(self) -> Path:
        return self._require_folder() / "Notes.md"

    @property
    def summary_path(self) -> Path:
        return self._require_folder() / "Summary.md"

    @property
    def metadata_path(self) -> Path:
        return self._require_folder() / "Metadata.json"

    @property
    def screenshots_dir(self) -> Path:
        return self._require_folder() / "Screenshots"

    def start(self) -> Path:
        if self.folder:
            return self.folder
        self.root.mkdir(parents=True, exist_ok=True)
        self.started_at = display_time()
        self.folder = self.root / now_stamp()
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.transcript_path.write_text("# Full Transcript\n\n", encoding="utf-8")
        self.notes_path.write_text("# Notes\n\n", encoding="utf-8")
        self.summary_path.write_text("# Summary\n\nSummary is generated when the session stops.\n", encoding="utf-8")
        self._write_metadata(finalized=False)
        return self.folder

    def add_transcript_chunk(self, text: str, start_seconds: float | None = None, end_seconds: float | None = None) -> None:
        if not text.strip():
            return
        self.start()
        chunk = {
            "time": display_time(),
            "start_seconds": start_seconds,
            "end_seconds": end_seconds,
            "text": text.strip(),
        }
        self.transcript_chunks.append(chunk)
        label = self._format_seconds(start_seconds) if start_seconds is not None else chunk["time"]
        with self.transcript_path.open("a", encoding="utf-8") as handle:
            handle.write(f"## {label}\n\n{chunk['text']}\n\n")
        self._write_metadata(finalized=False)

    def add_event(self, event: dict[str, Any]) -> None:
        self.start()
        event.setdefault("time", display_time())
        self.events.append(event)
        self._write_metadata(finalized=False)

    def transcript_context(self, center_seconds: float | None, window_seconds: int = 30) -> str:
        if center_seconds is None:
            return "\n".join(chunk["text"] for chunk in self.transcript_chunks[-3:])
        lower = center_seconds - window_seconds
        upper = center_seconds + window_seconds
        selected = [
            chunk["text"]
            for chunk in self.transcript_chunks
            if chunk.get("start_seconds") is None
            or lower <= float(chunk.get("start_seconds") or 0) <= upper
        ]
        return "\n".join(selected[-8:])

    def finalize(self) -> Path | None:
        if not self.folder:
            return None
        self._write_metadata(finalized=True)
        finalized = self.folder
        self.folder = None
        self.started_at = None
        self.transcript_chunks = []
        self.events = []
        return finalized

    def _write_metadata(self, finalized: bool) -> None:
        data = {
            "app": "VideoKnowledgeAssistant",
            "started_at": self.started_at,
            "updated_at": display_time(),
            "finalized": finalized,
            "transcript_chunks": self.transcript_chunks,
            "events": self.events,
        }
        self.metadata_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _require_folder(self) -> Path:
        if not self.folder:
            raise RuntimeError("No active session")
        return self.folder

    @staticmethod
    def _format_seconds(seconds: float | None) -> str:
        if seconds is None:
            return "unknown"
        minutes, sec = divmod(int(seconds), 60)
        hour, minutes = divmod(minutes, 60)
        return f"{hour:02d}:{minutes:02d}:{sec:02d}"

