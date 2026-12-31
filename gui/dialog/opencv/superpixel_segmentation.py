from __future__ import annotations

from gui.dialog.factory import ControlType
from gui.dialog.opencv.dialog import OpenCVDialog
from gui.dialog.widget import SliderWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class OpenCVSuperpixelSegmentation(OpenCVDialog):
    filter_name = 'superpixel_segmentation'
    title = 'Superpixel Segmentation'

    def build(self) -> None:
        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Region Size',
                'current': 20
            },
            'region_size_slider': {
                'control': ControlType.SLIDER,
                'minimum': 1,
                'maximum': 100,
                'current': 20,
                'callback': [self.push]
            }
        }

        self.region_size_widget = SliderWidget(metadata)

        metadata = {
            'label': {
                'control': ControlType.LABEL,
                'text': 'Compactness',
                'current': 10
            },
            'compactness_slider': {
                'control': ControlType.SLIDER,
                'minimum': 1,
                'maximum': 100,
                'current': 10,
                'callback': [self.push]
            }
        }

        self.compactness_widget = SliderWidget(metadata)

        self.content_layout.addWidget(self.region_size_widget)
        self.content_layout.addWidget(self.compactness_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'region_size': self.region_size_widget.slider.value(),
                'compactness': self.compactness_widget.slider.value()
            },
            'signal': 'opencv_superpixel_segmentation'
        }
