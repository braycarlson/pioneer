from __future__ import annotations

from gui.dialog.floating import Dialog


class ScikitDialog(Dialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)
        self.library = 'scikit'
