from __future__ import annotations

from pathlib import Path

from app.audio.wasapi_capture import save_test_wav


if __name__ == "__main__":
    path = save_test_wav(Path("test_capture.wav"), seconds=5)
    print(f"Saved audio test file: {path.resolve()}")

