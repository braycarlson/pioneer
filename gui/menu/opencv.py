from __future__ import annotations

from gui.menu.base import FilterMenu


class OpenCVMenu(FilterMenu):
    label = '&OpenCV'

    def build(self) -> None:
        # Submenu for Blur
        blur = [
            ('Bilateral Filter', 'opencv_bilateral'),
            ('Gaussian Blur', 'opencv_gaussian'),
            ('Median Blur', 'opencv_median'),
        ]

        self.add_submenu('Blur', blur)

        # Submenu for Edge Detection
        edge_detection = [
            ('Canny', 'opencv_canny'),
            ('Laplacian', 'opencv_laplacian'),
            ('Scharr', 'opencv_scharr'),
            ('Sobel', 'opencv_sobel'),
        ]

        self.add_submenu('Edge Detection', edge_detection)

        # Submenu for Feature Detection
        feature_detection = [
            ('CLAHE', 'opencv_clahe'),
            ('ORB', 'opencv_orb'),
            ('SIFT', 'opencv_sift'),
        ]

        self.add_submenu('Feature Detection', feature_detection)

        # Submenu for Morphological
        morphological = [
            ('Black Hat', 'opencv_black_hat'),
            ('Closing', 'opencv_closing'),
            ('Dilation', 'opencv_dilation'),
            ('Erosion', 'opencv_erosion'),
            ('Morphological Gradient', 'opencv_morphological_gradient'),
            ('Opening', 'opencv_opening'),
            ('Top Hat', 'opencv_top_hat'),
        ]

        self.add_submenu('Morphological', morphological)

        actions = [
            ('Brightness', 'opencv_brightness'),
            ('Contour', 'opencv_contour'),
            ('Contrast', 'opencv_contrast'),
            ('Difference of Gaussians', 'opencv_difference_of_gaussians'),
            ('Histogram Equalization', 'opencv_histogram_equalization'),
            ('Hough Transform', 'opencv_hough'),
            ('Sharpen', 'opencv_sharpen'),
            ('Skeletonize', 'opencv_skeletonize'),
            ('Superpixel Segmentation', 'opencv_superpixel_segmentation'),
            ('Threshold', 'opencv_threshold'),
        ]

        self.add_actions(self, actions)
