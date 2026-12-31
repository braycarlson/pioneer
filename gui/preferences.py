from __future__ import annotations

from gui.dialog.floating import Floating
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout
)


class Preferences(Floating):
    saved = pyqtSignal(dict)

    def __init__(self, dataset: str = '', settings: str = ''):
        assert isinstance(dataset, str)
        assert isinstance(settings, str)

        super().__init__()

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle('Preferences')
        self.setFixedSize(400, 200)

        self.content_layout = QVBoxLayout(self)

        dlayout = QHBoxLayout()
        slayout = QHBoxLayout()
        group = QHBoxLayout()

        dlabel = QLabel('Dataset:')
        slabel = QLabel('Settings:')

        self.dataset = QLineEdit(dataset)
        self.settings = QLineEdit(settings)

        self.dataset.setReadOnly(True)
        self.settings.setReadOnly(True)

        dbrowse = QPushButton('Browse')
        sbrowse = QPushButton('Browse')

        dbrowse.clicked.connect(self.on_dbrowse)
        sbrowse.clicked.connect(self.on_sbrowse)

        dlayout.addWidget(dlabel)
        slayout.addWidget(slabel)

        dlayout.addWidget(self.dataset)
        slayout.addWidget(self.settings)

        dlayout.addWidget(dbrowse)
        slayout.addWidget(sbrowse)

        self.save = QPushButton('Save')
        self.cancel = QPushButton('Cancel')

        self.save.clicked.connect(self.on_save)
        self.cancel.clicked.connect(self.on_cancel)

        self.save.setObjectName('Save')

        group.addWidget(self.save)
        group.addWidget(self.cancel)

        self.content_layout.addLayout(dlayout)
        self.content_layout.addLayout(slayout)
        self.content_layout.addLayout(group)

    def on_cancel(self) -> None:
        self.close()

    def on_dbrowse(self) -> None:
        directory = QFileDialog.getExistingDirectory(
            self,
            'Dataset',
            self.dataset.text()
        )

        if directory:
            self.dataset.setText(directory)

    def on_save(self) -> None:
        data = {
            'dataset': self.dataset.text(),
            'settings': self.settings.text()
        }

        self.saved.emit(data)
        self.close()

    def on_sbrowse(self) -> None:
        directory = QFileDialog.getExistingDirectory(
            self,
            'Settings',
            self.settings.text()
        )

        if directory:
            self.settings.setText(directory)
