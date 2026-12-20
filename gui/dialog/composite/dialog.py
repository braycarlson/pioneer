from __future__ import annotations

from gui.dialog.floating import Dialog


class CompositeDialog(Dialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)
        self.library = 'composite'
