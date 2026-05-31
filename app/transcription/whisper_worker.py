from __future__ import annotations

import queue
import tempfile
import threading
import time
import wave
from pathlib import Path
from typing import Callable

from app.config import DEFAULT_WHISPER_MODEL


class WhisperWorker:
    def __init__(self, on_text: Callable[[str, float | None, float | None], None], model_name: str = DEFAULT_WHISPER_MODEL):
        self.on_text = on_text
        self.model_name = model_name
        self.audio_queue: queue.Queue[bytes] = queue.Queue()
        self.errors: list[str] = []
        self._running = threading.Event()
        self._thread: threading.Thread | None = None
        self._model = None
        self._started_at = time.monotonic()
        self._sample_rate = 48000
        self._channels = 2
        self._sample_width = 2
        self._window_seconds = 15

    def configure_audio(self, sample_rate: int, channels: int) -> None:
        self._sample_rate = sample_rate
        self._channels = channels

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._running.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running.clear()
        if self._thread:
            self._thread.join(timeout=3)

    def push_audio(self, data: bytes) -> None:
        if self._running.is_set():
            self.audio_queue.put(data)

    def _loop(self) -> None:
        try:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(self.model_name, device="cpu", compute_type="int8")
        except Exception as exc:
            self.errors.append(f"Faster-Whisper unavailable: {exc}")
            self._running.clear()
            return

        batch: list[bytes] = []
        batch_bytes = self._bytes_per_window()
        batch_started_at = time.monotonic()
        while self._running.is_set():
            try:
                batch.append(self.audio_queue.get(timeout=0.5))
            except queue.Empty:
                continue
            if sum(len(item) for item in batch) >= batch_bytes:
                self._transcribe_batch(batch, batch_started_at)
                batch = []
                batch_started_at = time.monotonic()
        if batch:
            self._transcribe_batch(batch, batch_started_at)

    def inject_text_for_test(self, text: str) -> None:
        elapsed = time.monotonic() - self._started_at
        self.on_text(text, elapsed, elapsed)

    def _bytes_per_window(self) -> int:
        return self._sample_rate * self._channels * self._sample_width * self._window_seconds

    def _transcribe_batch(self, batch: list[bytes], batch_started_at: float) -> None:
        if not self._model or not batch:
            return
        start_seconds = batch_started_at - self._started_at
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            temp_path = Path(tmp.name)
        try:
            with wave.open(str(temp_path), "wb") as handle:
                handle.setnchannels(self._channels)
                handle.setsampwidth(self._sample_width)
                handle.setframerate(self._sample_rate)
                for chunk in batch:
                    handle.writeframes(chunk)
            segments, _info = self._model.transcribe(str(temp_path), vad_filter=True)
            text_parts = []
            last_end = start_seconds
            for segment in segments:
                text_parts.append(segment.text.strip())
                last_end = start_seconds + float(segment.end)
            text = " ".join(part for part in text_parts if part)
            if text:
                self.on_text(text, start_seconds, last_end)
        except Exception as exc:
            self.errors.append(f"Transcription batch failed: {exc}")
        finally:
            try:
                temp_path.unlink(missing_ok=True)
            except Exception:
                pass
