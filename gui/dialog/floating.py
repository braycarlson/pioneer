from __future__ import annotations

from constant import ICON
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QCloseEvent, QGuiApplication, QIcon, QShowEvent
from PyQt6.QtWidgets import (
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QWidget
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class Floating(QWidget):
    def __init__(self):
        super().__init__()

        self.icon = QIcon(ICON.as_posix())
        self.setWindowIcon(self.icon)

    def center(self) -> None:
        screen = QGuiApplication.primaryScreen()

        if screen is None:
            return

        geometry = screen.availableGeometry()

        screen_width = geometry.width()
        screen_height = geometry.height()

        window_width = self.width()
        window_height = self.height()

        wt = (screen_width - window_width) / 2
        ht = (screen_height - window_height) / 2

        self.setGeometry(
            int(wt),
            int(ht),
            int(window_width),
            int(window_height)
        )


class Dialog(Floating):
    filter_name: str
    library: str
    library_title: str
    title: str

    apply = pyqtSignal(dict)
    cancel = pyqtSignal(dict)
    preview = pyqtSignal(dict)
    terminate = pyqtSignal(dict)

    def __init__(self, identifier: str):
        assert len(identifier) > 0

        super().__init__()

        self.identifier = identifier
        self.name = self.filter_name
        self.setFixedWidth(350)
        self.content_layout = QVBoxLayout(self)
        self.closed = False

        self.setWindowTitle(f'{self.library_title}: {self.title}')

        self.build()
        self.setup()

    def build(self) -> None:
        pass

    def setup(self) -> None:
        group = QHBoxLayout()

        self.apply_button = QPushButton('Apply', self)
        self.apply_button.clicked.connect(self.on_apply)

        self.cancel_button = QPushButton('Cancel', self)
        self.cancel_button.clicked.connect(self.on_cancel)

        group.addWidget(self.apply_button)
        group.addWidget(self.cancel_button)

        self.content_layout.addStretch(1)
        self.adjustSize()
        self.content_layout.addSpacing(40)
        self.content_layout.addLayout(group)

    def _close(self) -> None:
        self.closed = True
        self.close()

    def closeEvent(self, a0: QCloseEvent | None) -> None:
        if a0 is None:
            message = 'Close event is unavailable'
            raise RuntimeError(message)

        if not self.closed:
            data = self.send()

            self.closed = True

            self.terminate.emit(data)

        a0.accept()

    def on_apply(self) -> None:
        data = self.send()

        self._close()

        self.apply.emit(data)

    def on_cancel(self) -> None:
        data = self.send()

        self._close()

        self.cancel.emit(data)

    def push(self) -> None:
        data = self.send()
        self.preview.emit(data)

    def send(self) -> dict[str, Any]:
        raise NotImplementedError

    def showEvent(self, a0: QShowEvent | None) -> None:
        if a0 is None:
            message = 'Show event is unavailable'
            raise RuntimeError(message)

        self.closed = False

        super().showEvent(a0)
