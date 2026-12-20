from __future__ import annotations

from gui.dialog.floating import Dialog


class PILDialog(Dialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)
        self.library = 'pil'
