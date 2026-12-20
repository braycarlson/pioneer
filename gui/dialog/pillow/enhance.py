from __future__ import annotations

from gui.dialog.factory import ControlType
from gui.dialog.pillow.dialog import PILDialog
from gui.dialog.widget import FloatSliderWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class PILFactorDialog(PILDialog):
    current = 1.0
    filter_name = ''
    label = ''
    maximum = 3.0
    minimum = 0.0
    parameter_name = 'factor'
    signal_name = ''
    title = ''

    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = self.filter_name

        self.setWindowTitle(f'PIL: {self.title}')

        self.build()
        self.setup()

    def build(self) -> None:
        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': self.label,
                'current': self.current
            },
            'slider': {
                'control': ControlType.FLOAT_SLIDER,
                'minimum': self.minimum,
                'maximum': self.maximum,
                'current': self.current,
                'callback': [self.push]
            }
        }

        self.factor_widget = FloatSliderWidget(metadata)

        self.content_layout.addWidget(self.factor_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                self.parameter_name: self.factor_widget.slider.value()
            },
            'signal': self.signal_name
        }


class PILBrightness(PILFactorDialog):
    filter_name = 'brightness'
    label = 'Brightness'
    signal_name = 'pil_brightness'
    title = 'Brightness'


class PILContrast(PILFactorDialog):
    filter_name = 'contrast'
    label = 'Contrast'
    signal_name = 'pil_contrast'
    title = 'Contrast'


class PILSharpness(PILFactorDialog):
    filter_name = 'sharpness'
    label = 'Sharpness'
    signal_name = 'pil_sharpness'
    title = 'Sharpness'
