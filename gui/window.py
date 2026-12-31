from __future__ import annotations

from pathlib import Path

from gui.document import Document, DocumentComponentFactory
from gui.menu.main import Menu
from gui.preferences import Preferences
from gui.tab import TabWidget
from PIL import Image
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMainWindow,
    QMessageBox
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class Window(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('pioneer')
        self.move(100, 100)
        self.resize(1920, 1080)

        # Tab widget
        self.factory = DocumentComponentFactory()
        self.tab = TabWidget()
        self.setCentralWidget(self.tab)

        # Menu
        self.menu = Menu()
        self.setMenuBar(self.menu)

        # Connection(s)
        self.menu.browse.connect(self.on_click_load)
        self.menu.save.connect(self.on_click_save)
        self.menu.settings.connect(self.on_click_settings)
        self.menu.exit.connect(QApplication.quit)
        self.menu.filter_requested.connect(self.on_filter_requested)

        self.preferences: Preferences | None = None
        self.settings = QSettings('pioneer', 'pioneer')

    def on_click_load(self) -> None:
        directory = self.settings.value('dataset', '', str)

        path, _ = QFileDialog.getOpenFileName(
            self,
            'Open file',
            filter='Image (*.jpg *.jpeg *.png)',
            directory=directory
        )

        if not path:
            return

        document = Document(self.factory, path)

        try:
            document.build()
        except (OSError, ValueError) as error:
            QMessageBox.warning(
                self,
                'Could not open image',
                str(error)
            )

            return

        self.tab.build(document)

    def on_click_save(self) -> None:
        document = self.tab.document

        if document is None:
            return

        directory = self.settings.value('dataset', '', str)

        path, _ = QFileDialog.getSaveFileName(
            self,
            'Save file',
            filter='Image (*.png *.jpg *.jpeg)',
            directory=directory
        )

        if not path:
            return

        path = Path(path)

        if not path.suffix:
            path = path.with_suffix('.png')

        image = Image.fromarray(document.image)
        is_jpeg = path.suffix.lower() in {'.jpg', '.jpeg'}
        must_drop_alpha = is_jpeg and image.mode == 'RGBA'

        if must_drop_alpha:
            image = image.convert('RGB')

        try:
            image.save(path)
        except (OSError, ValueError) as error:
            QMessageBox.warning(
                self,
                'Warning',
                f'Could not save image: {error}'
            )

    def on_click_settings(self) -> None:
        if self.preferences is not None:
            self.preferences.activateWindow()
            return

        dataset = self.settings.value('dataset', '', str)
        settings = self.settings.value('settings', '', str)

        self.preferences = Preferences(dataset, settings)
        self.preferences.saved.connect(self.on_save_preferences)
        self.preferences.destroyed.connect(self.on_destroy_preferences)
        self.preferences.center()
        self.preferences.show()

    def on_destroy_preferences(self) -> None:
        self.preferences = None

    def on_filter_requested(self, signal: str) -> None:
        assert len(signal) > 0

        document = self.tab.document

        if document is not None:
            document.open_filter(signal)

    def on_save_preferences(self, data: dict[str, Any]) -> None:
        assert 'dataset' in data
        assert 'settings' in data

        self.settings.setValue('dataset', data.get('dataset', ''))
        self.settings.setValue('settings', data.get('settings', ''))
        self.settings.sync()
