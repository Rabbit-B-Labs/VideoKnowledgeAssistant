from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path


def safe_filename(value: str, fallback: str = "screenshot") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._ -]+", "", value.strip()).strip(" .")
    cleaned = re.sub(r"\s+", "_", cleaned)
    return cleaned or fallback


class ScreenshotManager:
    def capture(self, output_dir: Path, title: str = "") -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        base = safe_filename(title, f"screenshot_{datetime.now().strftime('%H%M%S')}")
        target = self._unique_path(output_dir / f"{base}.png")

        try:
            import mss
            from PIL import Image

            with mss.mss() as screen:
                monitor = screen.monitors[1]
                shot = screen.grab(monitor)
                Image.frombytes("RGB", shot.size, shot.rgb).save(target)
        except Exception:
            try:
                from PIL import ImageGrab

                ImageGrab.grab().save(target)
            except Exception:
                self._write_placeholder(target)
        return target

    def _write_placeholder(self, target: Path) -> None:
        source = Path(__file__).resolve().parents[2] / "placeholder_screenshot.png"
        if source.exists():
            shutil.copyfile(source, target)
            return
        target.write_bytes(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc```\x00"
            b"\x00\x00\x04\x00\x01\xf6\x178U\x00\x00\x00\x00IEND\xaeB`\x82"
        )

    @staticmethod
    def _unique_path(path: Path) -> Path:
        if not path.exists():
            return path
        stem = path.stem
        suffix = path.suffix
        for index in range(2, 1000):
            candidate = path.with_name(f"{stem}_{index}{suffix}")
            if not candidate.exists():
                return candidate
        raise RuntimeError("Could not create unique screenshot filename")

