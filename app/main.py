from __future__ import annotations

import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import ensure_project_dirs


def main() -> int:
    ensure_project_dirs()
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox

        from app.ui.toolbar import Toolbar
    except Exception as exc:
        print("PySide6 is required to run the desktop toolbar.")
        print(f"Import error: {exc}")
        print("Install dependencies with: pip install -r requirements.txt")
        return 1

    app = QApplication(sys.argv)
    toolbar = Toolbar()
    toolbar.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
