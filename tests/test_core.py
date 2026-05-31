from __future__ import annotations

import tempfile
from pathlib import Path

from app.screenshots.screenshot_manager import safe_filename
from app.sessions.session_manager import SessionManager


def test_safe_filename():
    assert safe_filename(" My Lesson: Part 1! ") == "My_Lesson_Part_1"
    assert safe_filename("???", "fallback") == "fallback"


def test_session_files_created():
    with tempfile.TemporaryDirectory() as tmp:
        session = SessionManager(root=Path(tmp))
        folder = session.start()
        assert folder.exists()
        assert session.transcript_path.exists()
        assert session.notes_path.exists()
        assert session.metadata_path.exists()
        session.add_transcript_chunk("hello world", 0, 1)
        assert "hello world" in session.transcript_path.read_text(encoding="utf-8")

