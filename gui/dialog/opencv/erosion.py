from __future__ import annotations

from gui.dialog.opencv.dialog import OpenCVDialog
from gui.dialog.widget import IterationWidget, KernelWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class OpenCVErosion(OpenCVDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'erosion'

        self.setWindowTitle('OpenCV: Erosion')

        self.build()
        self.setup()

    def build(self) -> None:
        callback = [self.push]
        self.erosion_widget = KernelWidget(callback)
        self.iteration_widget = IterationWidget(callback)

        self.content_layout.addWidget(self.erosion_widget)
        self.content_layout.addWidget(self.iteration_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'kernel_size': self.erosion_widget.slider.value(),
                'iterations': self.iteration_widget.slider.value()
            },
            'signal': 'opencv_erosion'
        }
