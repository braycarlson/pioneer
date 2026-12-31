from __future__ import annotations

from gui.dialog.opencv.dialog import OpenCVDialog
from gui.dialog.widget import KernelWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class OpenCVMedian(OpenCVDialog):
    filter_name = 'median'
    title = 'Median Blur'

    def build(self) -> None:
        callback = [self.push]
        self.median_widget = KernelWidget(callback)

        self.content_layout.addWidget(self.median_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'kernel_size': self.median_widget.slider.value()
            },
            'signal': 'opencv_median'
        }
