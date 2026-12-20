from __future__ import annotations

from gui.dialog.factory import ControlType
from gui.dialog.pillow.dialog import PILDialog
from gui.dialog.pillow.transform import PILTransformDialog
from gui.dialog.widget import SliderWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class PILAutocontrast(PILDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'autocontrast'

        self.setWindowTitle('PIL: Autocontrast')

        self.build()
        self.setup()

    def build(self) -> None:
        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Cutoff (%)',
                'current': 0
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 0,
                'maximum': 50,
                'current': 0,
                'callback': [self.push]
            }
        }

        self.cutoff_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.cutoff_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'cutoff': self.cutoff_widget.slider.value()
            },
            'signal': 'pil_autocontrast'
        }


class PILEqualize(PILTransformDialog):
    filter_name = 'equalize'
    signal_name = 'pil_equalize'
    title = 'Equalize'


class PILInvert(PILTransformDialog):
    filter_name = 'invert'
    signal_name = 'pil_invert'
    title = 'Invert'


class PILPosterize(PILDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'posterize'

        self.setWindowTitle('PIL: Posterize')

        self.build()
        self.setup()

    def build(self) -> None:
        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Bits',
                'current': 4
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 1,
                'maximum': 8,
                'current': 4,
                'callback': [self.push]
            }
        }

        self.bits_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.bits_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'bits': self.bits_widget.slider.value()
            },
            'signal': 'pil_posterize'
        }


class PILThresholdDialog(PILDialog):
    filter_name = ''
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
                'text': 'Threshold',
                'current': 128
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 0,
                'maximum': 255,
                'current': 128,
                'callback': [self.push]
            }
        }

        self.threshold_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.threshold_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'threshold': self.threshold_widget.slider.value()
            },
            'signal': self.signal_name
        }


class PILSolarize(PILThresholdDialog):
    filter_name = 'solarize'
    signal_name = 'pil_solarize'
    title = 'Solarize'


class PILThreshold(PILThresholdDialog):
    filter_name = 'threshold'
    signal_name = 'pil_threshold'
    title = 'Threshold'
