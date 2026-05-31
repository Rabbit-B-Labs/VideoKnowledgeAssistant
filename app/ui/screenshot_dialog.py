from __future__ import annotations

try:
    from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QPlainTextEdit, QVBoxLayout
except Exception:
    QDialog = object  # type: ignore


if QDialog is not object:

    class ScreenshotDialog(QDialog):
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setWindowTitle("Screenshot")
            self.title_input = QLineEdit(self)
            self.notes_input = QPlainTextEdit(self)
            self.notes_input.setMinimumHeight(100)
            buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel, self)
            buttons.accepted.connect(self.accept)
            buttons.rejected.connect(self.reject)

            form = QFormLayout()
            form.addRow("Title", self.title_input)
            form.addRow("Notes", self.notes_input)
            layout = QVBoxLayout(self)
            layout.addLayout(form)
            layout.addWidget(buttons)

        @property
        def title(self) -> str:
            return self.title_input.text()

        @property
        def notes(self) -> str:
            return self.notes_input.toPlainText()

else:

    class ScreenshotDialog:  # type: ignore
        pass

