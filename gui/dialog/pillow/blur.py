from __future__ import annotations

from gui.dialog.factory import ControlType
from gui.dialog.pillow.dialog import PILDialog
from gui.dialog.widget import FloatSliderWidget, KernelWidget, SliderWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class PILRadiusDialog(PILDialog):
    current = 2.0
    filter_name = ''
    label = 'Radius'
    maximum = 10.0
    parameter_name = 'radius'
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
                'minimum': 0.0,
                'maximum': self.maximum,
                'current': self.current,
                'callback': [self.push]
            }
        }

        self.radius_widget = FloatSliderWidget(metadata)

        self.content_layout.addWidget(self.radius_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                self.parameter_name: self.radius_widget.slider.value()
            },
            'signal': self.signal_name
        }


class PILKernelDialog(PILDialog):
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
        self.kernel_widget = KernelWidget([self.push])

        self.content_layout.addWidget(self.kernel_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'kernel_size': self.kernel_widget.slider.value()
            },
            'signal': self.signal_name
        }


class PILBoxBlur(PILRadiusDialog):
    filter_name = 'box_blur'
    signal_name = 'pil_box_blur'
    title = 'Box Blur'


class PILGaussian(PILRadiusDialog):
    filter_name = 'gaussian'
    signal_name = 'pil_gaussian'
    title = 'Gaussian Blur'


class PILMedian(PILKernelDialog):
    filter_name = 'median'
    signal_name = 'pil_median'
    title = 'Median'


class PILMode(PILKernelDialog):
    filter_name = 'mode'
    signal_name = 'pil_mode'
    title = 'Mode'


class PILRank(PILDialog):
    def __init__(self, identifier: str):
        super().__init__(identifier)

        self.identifier = identifier
        self.name = 'rank'

        self.setWindowTitle('PIL: Rank')

        self.build()
        self.setup()

    def build(self) -> None:
        self.kernel_widget = KernelWidget([self.push])

        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Rank (%)',
                'current': 50
            },
            'slider': {
                'control': ControlType.SLIDER,
                'minimum': 0,
                'maximum': 100,
                'current': 50,
                'callback': [self.push]
            }
        }

        self.rank_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.kernel_widget)
        self.content_layout.addWidget(self.rank_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'kernel_size': self.kernel_widget.slider.value(),
                'rank': self.rank_widget.slider.value()
            },
            'signal': 'pil_rank'
        }
