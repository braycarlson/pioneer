from __future__ import annotations

from gui.dialog.pillow.dialog import PILDialog
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class PILTransformDialog(PILDialog):
    filter_name = ''
    signal_name = ''
    title = ''

    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = self.filter_name

        self.setWindowTitle(f'PIL: {self.title}')

        self.setup()

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {},
            'signal': self.signal_name
        }
