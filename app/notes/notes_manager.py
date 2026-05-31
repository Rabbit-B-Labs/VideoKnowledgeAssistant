from __future__ import annotations

from pathlib import Path

from app.sessions.session_manager import SessionManager, display_time


class NotesManager:
    def __init__(self, session: SessionManager):
        self.session = session

    def add_screenshot(self, title: str, notes: str, image_path: Path, transcript_context: str = "") -> None:
        self.session.start()
        clean_title = title.strip() or image_path.stem
        with self.session.notes_path.open("a", encoding="utf-8") as handle:
            handle.write(f"## Screenshot: {clean_title}\n\n")
            handle.write(f"- Time: {display_time()}\n")
            handle.write(f"- File: Screenshots/{image_path.name}\n\n")
            if notes.strip():
                handle.write(f"### User Notes\n\n{notes.strip()}\n\n")
            if transcript_context.strip():
                handle.write(f"### Transcript Context\n\n{transcript_context.strip()}\n\n")

    def add_bookmark(self, transcript_context: str = "") -> None:
        self.session.start()
        with self.session.notes_path.open("a", encoding="utf-8") as handle:
            handle.write("## Important Bookmark\n\n")
            handle.write(f"- Time: {display_time()}\n\n")
            if transcript_context.strip():
                handle.write(f"### Transcript Context\n\n{transcript_context.strip()}\n\n")

