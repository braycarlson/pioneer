from __future__ import annotations

from functools import partial
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMenu, QWidget
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from gui.menu.protocol import MenuParent


class PILMenu(QMenu):
    def __init__(self, parent: QWidget):
        super().__init__('&PIL', parent)

        self.menu = cast('MenuParent', parent)

        self.build()

    def add_actions(self, menu: QMenu, actions: list[tuple[str, str]]) -> None:
        for label, signal in actions:
            action = QAction(label, menu)
            action.triggered.connect(partial(self.menu.on_preview, signal))
            menu.addAction(action)

    def build(self) -> None:
        enhance = QMenu('Enhance', self)
        self.add_actions(
            enhance,
            [
                ('Brightness', 'pil_brightness'),
                ('Contrast', 'pil_contrast'),
                ('Sharpness', 'pil_sharpness')
            ]
        )

        self.addMenu(enhance)

        blur = QMenu('Blur', self)
        self.add_actions(
            blur,
            [
                ('Box Blur', 'pil_box_blur'),
                ('Gaussian Blur', 'pil_gaussian'),
                ('Median', 'pil_median'),
                ('Mode', 'pil_mode'),
                ('Rank', 'pil_rank')
            ]
        )

        self.addMenu(blur)

        morphological = QMenu('Morphological', self)
        self.add_actions(
            morphological,
            [
                ('Black Hat', 'pil_black_hat'),
                ('Closing', 'pil_closing'),
                ('Dilation', 'pil_dilation'),
                ('Erosion', 'pil_erosion'),
                ('Morphological Gradient', 'pil_morphological_gradient'),
                ('Opening', 'pil_opening'),
                ('Top Hat', 'pil_top_hat')
            ]
        )

        self.addMenu(morphological)

        point = QMenu('Point', self)
        self.add_actions(
            point,
            [
                ('Autocontrast', 'pil_autocontrast'),
                ('Equalize', 'pil_equalize'),
                ('Invert', 'pil_invert'),
                ('Posterize', 'pil_posterize'),
                ('Solarize', 'pil_solarize'),
                ('Threshold', 'pil_threshold')
            ]
        )

        self.addMenu(point)

        effect = QMenu('Effects', self)
        self.add_actions(
            effect,
            [
                ('Contour', 'pil_contour'),
                ('Detail', 'pil_detail'),
                ('Edge Enhance', 'pil_edge_enhance'),
                ('Edge Enhance More', 'pil_edge_enhance_more'),
                ('Emboss', 'pil_emboss'),
                ('Find Edges', 'pil_find_edges'),
                ('Sharpen', 'pil_sharpen'),
                ('Smooth', 'pil_smooth'),
                ('Smooth More', 'pil_smooth_more'),
                ('Unsharp Mask', 'pil_unsharp_mask')
            ]
        )

        self.addMenu(effect)
