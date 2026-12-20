from __future__ import annotations

from PyQt6.QtWidgets import (
    QTabWidget,
    QWidget
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gui.document import Document


class TabWidget(QTabWidget):
    def __init__(
        self,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)

        self.previous: Document | None = None
        self.stack: list[Document] = []

        self.setTabsClosable(True)
        self.currentChanged.connect(self.on_change_tab)
        self.tabCloseRequested.connect(self.on_close_tab)

    @property
    def document(self) -> Document | None:
        index = self.currentIndex()

        if index < 0 or index >= len(self.stack):
            return None

        return self.stack[index]

    def build(self, document: Document) -> None:
        self.stack.append(document)
        self.addTab(document, document.path)
        self.setCurrentIndex(self.count() - 1)

    def on_change_tab(self, _: int = -1) -> None:
        document = self.document

        if self.previous is not None and self.previous is not document:
            self.previous.reset()

        self.previous = document

        if document is not None:
            document.refresh()

    def on_close_tab(self, index: int) -> None:
        document = self.stack[index]

        document.reset()

        if self.previous is document:
            self.previous = None

        del self.stack[index]
        self.removeTab(index)
