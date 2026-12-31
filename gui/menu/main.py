from __future__ import annotations

from gui.about import About
from gui.menu.composite import CompositeMenu
from gui.menu.opencv import OpenCVMenu
from gui.menu.pillow import PILMenu
from gui.menu.scikit import ScikitMenu
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QMenu,
    QMenuBar
)


class Menu(QMenuBar):
    # File
    browse = pyqtSignal()
    save = pyqtSignal()
    exit = pyqtSignal()

    # Options
    settings = pyqtSignal()
    preferences = pyqtSignal()

    # Filter
    filter_requested = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        # File
        file = self.add_menu('&File')

        browse = QAction('Browse', parent=self)
        browse.triggered.connect(self.on_click_browse)

        exit_action = QAction('Exit', parent=self)
        exit_action.triggered.connect(self.on_click_exit)

        save = QAction('Save', parent=self)
        save.triggered.connect(self.on_click_save)

        file.addAction(browse)
        file.addAction(save)
        file.addAction(exit_action)

        # Composite
        self.composite = CompositeMenu(self)
        self.addMenu(self.composite)

        # OpenCV
        self.opencv = OpenCVMenu(self)
        self.addMenu(self.opencv)

        # PIL
        self.pil = PILMenu(self)
        self.addMenu(self.pil)

        # Scikit-Image
        self.scikit = ScikitMenu(self)
        self.addMenu(self.scikit)

        # Options
        options = self.add_menu('&Options')

        settings = QAction('Settings', parent=self)
        settings.triggered.connect(self.on_click_settings)

        options.addAction(settings)

        # Help
        help_menu = self.add_menu('&Help')

        self.about: About | None = None

        about = QAction('About', parent=self)
        about.triggered.connect(self.on_click_about)

        help_menu.addAction(about)

    def add_menu(self, title: str) -> QMenu:
        assert len(title) > 0

        menu = self.addMenu(title)

        if menu is None:
            message = f'Could not create menu: {title}'
            raise RuntimeError(message)

        return menu

    def on_click_about(self) -> None:
        if self.about is None:
            self.about = About()
            self.about.terminate.connect(self.on_exit_about)

            self.about.center()
            self.about.show()
        else:
            self.about.activateWindow()

    def on_click_browse(self) -> None:
        self.browse.emit()

    def on_click_exit(self) -> None:
        self.exit.emit()

    def on_click_save(self) -> None:
        self.save.emit()

    def on_click_settings(self) -> None:
        self.settings.emit()

    def on_exit_about(self) -> None:
        if self.about is not None:
            self.about.deleteLater()

        self.about = None

    def on_preview(self, signal: str) -> None:
        assert len(signal) > 0

        self.filter_requested.emit(signal)
