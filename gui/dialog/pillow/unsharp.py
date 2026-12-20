from __future__ import annotations

from gui.dialog.factory import ControlType
from gui.dialog.pillow.dialog import PILDialog
from gui.dialog.widget import FloatSliderWidget, SliderWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class PILUnsharpMask(PILDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'unsharp_mask'

        self.setWindowTitle('PIL: Unsharp Mask')

        self.build()
        self.setup()

    def build(self) -> None:
        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Radius',
                'current': 2.0
            },
            'slider': {
                'control': ControlType.FLOAT_SLIDER,
                'minimum': 0.0,
                'maximum': 10.0,
                'current': 2.0,
                'callback': [self.push]
            }
        }

        self.radius_widget = FloatSliderWidget(metadata)

        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Percent',
                'current': 150
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 0,
                'maximum': 500,
                'current': 150,
                'callback': [self.push]
            }
        }

        self.percent_widget = SliderWidget(metadata)

        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Threshold',
                'current': 3
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 0,
                'maximum': 255,
                'current': 3,
                'callback': [self.push]
            }
        }

        self.threshold_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.radius_widget)
        self.content_layout.addWidget(self.percent_widget)
        self.content_layout.addWidget(self.threshold_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'radius': self.radius_widget.slider.value(),
                'percent': self.percent_widget.slider.value(),
                'threshold': self.threshold_widget.slider.value()
            },
            'signal': 'pil_unsharp_mask'
        }
