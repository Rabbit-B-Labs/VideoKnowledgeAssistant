from __future__ import annotations

from pathlib import Path

from app.audio.wasapi_capture import WasapiCapture
from app.browser.browser_bridge import BrowserBridge
from app.config import TRANSCRIPT_CONTEXT_SECONDS
from app.notes.notes_manager import NotesManager
from app.screenshots.screenshot_manager import ScreenshotManager
from app.sessions.session_manager import SessionManager
from app.summary.ollama_summary import generate_summary
from app.transcription.whisper_worker import WhisperWorker

try:
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

    from app.ui.screenshot_dialog import ScreenshotDialog
except Exception:
    QWidget = object  # type: ignore


if QWidget is not object:

    class Toolbar(QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("VideoKnowledgeAssistant")
            self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.Tool)
            self.setFixedWidth(230)
            self.session = SessionManager()
            self.notes = NotesManager(self.session)
            self.screenshots = ScreenshotManager()
            self.bridge = BrowserBridge()
            self.capture = WasapiCapture()
            self.whisper = WhisperWorker(self.session.add_transcript_chunk)
            self.capture.on_audio_chunk = self.whisper.push_audio
            self.capture.on_audio_format = self.whisper.configure_audio

            self.status = QLabel("Recording: OFF")
            self.enable_btn = QPushButton("Enable Recording")
            self.disable_btn = QPushButton("Disable Recording")
            self.screenshot_btn = QPushButton("Screenshot")
            self.bookmark_btn = QPushButton("Important")
            self.stop_btn = QPushButton("Stop Session")
            self.minimize_btn = QPushButton("Minimize")

            layout = QVBoxLayout(self)
            layout.addWidget(self.status)
            for button in [
                self.enable_btn,
                self.disable_btn,
                self.screenshot_btn,
                self.bookmark_btn,
                self.stop_btn,
                self.minimize_btn,
            ]:
                layout.addWidget(button)

            self.enable_btn.clicked.connect(self.enable_recording)
            self.disable_btn.clicked.connect(self.disable_recording)
            self.screenshot_btn.clicked.connect(self.capture_screenshot)
            self.bookmark_btn.clicked.connect(self.add_bookmark)
            self.stop_btn.clicked.connect(self.stop_session)
            self.minimize_btn.clicked.connect(self.showMinimized)

        def enable_recording(self) -> None:
            folder = self.session.start()
            self.bridge.start()
            self.capture.start()
            self.whisper.start()
            self.status.setText(f"Recording: ON\n{folder.name}")
            errors = self.capture.errors + self.whisper.errors
            if errors:
                self.status.setText("Recording: LIMITED\n" + errors[-1])

        def disable_recording(self) -> None:
            self.capture.stop()
            self.whisper.stop()
            self.bridge.stop()
            self.status.setText("Recording: OFF")

        def capture_screenshot(self) -> None:
            self.session.start()
            self.bridge.pause_video()
            dialog = ScreenshotDialog(self)
            if dialog.exec():
                image_path = self.screenshots.capture(self.session.screenshots_dir, dialog.title)
                context = self.session.transcript_context(None, TRANSCRIPT_CONTEXT_SECONDS)
                self.notes.add_screenshot(dialog.title, dialog.notes, image_path, context)
                self.session.add_event({
                    "type": "screenshot",
                    "title": dialog.title.strip() or image_path.stem,
                    "file": str(Path("Screenshots") / image_path.name),
                })
            self.bridge.resume_video()

        def add_bookmark(self) -> None:
            self.session.start()
            context = self.session.transcript_context(None, TRANSCRIPT_CONTEXT_SECONDS)
            self.notes.add_bookmark(context)
            self.session.add_event({"type": "bookmark"})
            self.status.setText("Bookmark saved")

        def stop_session(self) -> None:
            self.disable_recording()
            if not self.session.is_active:
                QMessageBox.information(self, "VideoKnowledgeAssistant", "No active session to stop.")
                return
            transcript = self.session.transcript_path.read_text(encoding="utf-8")
            ok, summary = generate_summary(transcript)
            prefix = "# Summary\n\n" if ok else "# Summary\n\n"
            self.session.summary_path.write_text(prefix + summary + "\n", encoding="utf-8")
            folder = self.session.finalize()
            self.status.setText("Session finalized")
            QMessageBox.information(self, "Session finalized", f"Saved to:\n{folder}")

else:

    class Toolbar:  # type: ignore
        pass
