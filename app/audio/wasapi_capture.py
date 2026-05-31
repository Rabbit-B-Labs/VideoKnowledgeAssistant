from __future__ import annotations

import threading
import wave
from pathlib import Path
from typing import Callable


class WasapiCapture:
    def __init__(
        self,
        on_audio_chunk: Callable[[bytes], None] | None = None,
        on_audio_format: Callable[[int, int], None] | None = None,
    ):
        self.on_audio_chunk = on_audio_chunk
        self.on_audio_format = on_audio_format
        self._running = threading.Event()
        self._thread: threading.Thread | None = None
        self.errors: list[str] = []

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._running.set()
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running.clear()
        if self._thread:
            self._thread.join(timeout=2)

    def _capture_loop(self) -> None:
        try:
            import pyaudiowpatch as pyaudio
        except Exception as exc:
            self.errors.append(f"PyAudioWPatch is not installed or unavailable: {exc}")
            self._running.clear()
            return

        audio = pyaudio.PyAudio()
        try:
            device = audio.get_default_wasapi_loopback()
            channels = int(device.get("maxInputChannels") or 2)
            rate = int(device.get("defaultSampleRate") or 48000)
            if self.on_audio_format:
                self.on_audio_format(rate, channels)
            stream = audio.open(
                format=pyaudio.paInt16,
                channels=channels,
                rate=rate,
                input=True,
                frames_per_buffer=4096,
                input_device_index=device["index"],
            )
            while self._running.is_set():
                data = stream.read(4096, exception_on_overflow=False)
                if self.on_audio_chunk:
                    self.on_audio_chunk(data)
            stream.stop_stream()
            stream.close()
        except Exception as exc:
            self.errors.append(f"WASAPI capture failed: {exc}")
        finally:
            audio.terminate()
            self._running.clear()


def save_test_wav(path: Path, seconds: int = 5) -> Path:
    samples: list[bytes] = []
    audio_format = {"rate": 48000, "channels": 2}
    capture = WasapiCapture(samples.append, lambda rate, channels: audio_format.update(rate=rate, channels=channels))
    capture.start()
    threading.Event().wait(seconds)
    capture.stop()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(audio_format["channels"])
        handle.setsampwidth(2)
        handle.setframerate(audio_format["rate"])
        for sample in samples:
            handle.writeframes(sample)
    return path
