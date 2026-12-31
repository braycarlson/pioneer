from __future__ import annotations

from gui.menu.base import FilterMenu


class PILMenu(FilterMenu):
    label = '&PIL'

    def build(self) -> None:
        enhance = [
            ('Brightness', 'pil_brightness'),
            ('Contrast', 'pil_contrast'),
            ('Sharpness', 'pil_sharpness'),
        ]

        self.add_submenu('Enhance', enhance)

        blur = [
            ('Box Blur', 'pil_box_blur'),
            ('Gaussian Blur', 'pil_gaussian'),
            ('Median', 'pil_median'),
            ('Mode', 'pil_mode'),
            ('Rank', 'pil_rank'),
        ]

        self.add_submenu('Blur', blur)

        morphological = [
            ('Black Hat', 'pil_black_hat'),
            ('Closing', 'pil_closing'),
            ('Dilation', 'pil_dilation'),
            ('Erosion', 'pil_erosion'),
            ('Morphological Gradient', 'pil_morphological_gradient'),
            ('Opening', 'pil_opening'),
            ('Top Hat', 'pil_top_hat'),
        ]

        self.add_submenu('Morphological', morphological)

        point = [
            ('Autocontrast', 'pil_autocontrast'),
            ('Equalize', 'pil_equalize'),
            ('Invert', 'pil_invert'),
            ('Posterize', 'pil_posterize'),
            ('Solarize', 'pil_solarize'),
            ('Threshold', 'pil_threshold'),
        ]

        self.add_submenu('Point', point)

        effect = [
            ('Contour', 'pil_contour'),
            ('Detail', 'pil_detail'),
            ('Edge Enhance', 'pil_edge_enhance'),
            ('Edge Enhance More', 'pil_edge_enhance_more'),
            ('Emboss', 'pil_emboss'),
            ('Find Edges', 'pil_find_edges'),
            ('Sharpen', 'pil_sharpen'),
            ('Smooth', 'pil_smooth'),
            ('Smooth More', 'pil_smooth_more'),
            ('Unsharp Mask', 'pil_unsharp_mask'),
        ]

        self.add_submenu('Effects', effect)
