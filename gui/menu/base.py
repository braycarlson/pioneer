from __future__ import annotations

from functools import partial
from gui.menu.protocol import MenuParent
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMenu, QWidget


class FilterMenu(QMenu):
    label: str

    def __init__(self, parent: QWidget):
        if not isinstance(parent, MenuParent):
            message = f'{type(parent).__name__} must have an on_preview method'
            raise TypeError(message)

        super().__init__(self.label, parent)

        self.menu = parent

        self.build()

    def add_actions(self, menu: QMenu, actions: list[tuple[str, str]]) -> None:
        assert isinstance(menu, QMenu)
        assert len(actions) > 0

        for label, signal in actions:
            action = QAction(label, menu)
            action.triggered.connect(partial(self.menu.on_preview, signal))
            menu.addAction(action)

    def add_submenu(self, label: str, actions: list[tuple[str, str]]) -> None:
        assert len(label) > 0
        assert len(actions) > 0

        submenu = QMenu(label, self)
        self.add_actions(submenu, actions)
        self.addMenu(submenu)

    def build(self) -> None:
        raise NotImplementedError
