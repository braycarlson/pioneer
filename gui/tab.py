from __future__ import annotations

from PyQt6.QtWidgets import QTabWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gui.document import Document


class TabWidget(QTabWidget):
    def __init__(self):
        super().__init__()

        self.previous: Document | None = None
        self.stack: list[Document] = []

        self.setTabsClosable(True)
        self.currentChanged.connect(self.on_change_tab)
        self.tabCloseRequested.connect(self.on_close_tab)

    def _reset_previous(self) -> None:
        if self.previous is None:
            return

        if self.previous is self.document:
            return

        self.previous.reset()

    @property
    def document(self) -> Document | None:
        index = self.currentIndex()

        if not 0 <= index < len(self.stack):
            return None

        return self.stack[index]

    def build(self, document: Document) -> None:
        assert document not in self.stack

        self.stack.append(document)
        self.addTab(document, document.path)
        self.setCurrentIndex(self.count() - 1)

    def on_change_tab(self) -> None:
        self._reset_previous()

        document = self.document
        self.previous = document

        if document is not None:
            document.refresh()

    def on_close_tab(self, index: int) -> None:
        assert 0 <= index < len(self.stack)

        document = self.stack[index]

        document.reset()

        if self.previous is document:
            self.previous = None

        del self.stack[index]
        self.removeTab(index)
