from __future__ import annotations

from gui.dialog.floating import Floating
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QVBoxLayout, QLabel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PyQt6.QtGui import QCloseEvent


class About(Floating):
    terminate = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle('About')
        self.setFixedSize(250, 100)

        self.content_layout = QVBoxLayout(self)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        author = QLabel('Brayden Carlson')
        license_label = QLabel('GPL v3')
        copyright_label = QLabel('Copyright © 2024')

        self.content_layout.addWidget(author)
        self.content_layout.addWidget(license_label)
        self.content_layout.addWidget(copyright_label)

    def closeEvent(self, a0: QCloseEvent | None) -> None:
        if a0 is None:
            message = 'Close event is unavailable'
            raise RuntimeError(message)

        self.terminate.emit()

        super().closeEvent(a0)
