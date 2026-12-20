from __future__ import annotations

from gui.dialog.opencv.dialog import OpenCVDialog
from gui.dialog.widget import KernelWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class OpenCVMorphologicalGradient(OpenCVDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'morphological_gradient'

        self.setWindowTitle('OpenCV: Morphological Gradient')

        self.build()
        self.setup()

    def build(self) -> None:
        callback = [self.push]
        self.kernel_size_widget = KernelWidget(callback)

        self.content_layout.addWidget(self.kernel_size_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'kernel_size': self.kernel_size_widget.slider.value()
            },
            'signal': 'opencv_morphological_gradient'
        }
