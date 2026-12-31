from __future__ import annotations

from gui.dialog.opencv.dialog import OpenCVDialog
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class OpenCVSkeletonize(OpenCVDialog):
    filter_name = 'skeletonize'
    title = 'Skeletonization'

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {},
            'signal': 'opencv_skeletonize'
        }
