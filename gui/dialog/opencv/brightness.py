from __future__ import annotations

from gui.dialog.factory import ControlType
from gui.dialog.opencv.dialog import OpenCVDialog
from gui.dialog.widget import SliderWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class OpenCVBrightness(OpenCVDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'brightness'

        self.setWindowTitle('OpenCV: Brightness')

        self.build()
        self.setup()

    def build(self) -> None:
        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Brightness',
                'current': 0
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 0,
                'maximum': 100,
                'current': 0,
                'callback': [self.push]
            }
        }

        self.brightness_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.brightness_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'amount': self.brightness_widget.slider.value()
            },
            'signal': 'opencv_brightness'
        }
