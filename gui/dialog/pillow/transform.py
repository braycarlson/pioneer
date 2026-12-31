from __future__ import annotations

from gui.dialog.pillow.dialog import PILDialog
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class PILTransformDialog(PILDialog):
    filter_name = ''
    signal_name = ''
    title = ''

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {},
            'signal': self.signal_name
        }
