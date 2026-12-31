from __future__ import annotations

from gui.menu.base import FilterMenu


class ScikitMenu(FilterMenu):
    label = '&skimage'

    def build(self) -> None:
        # Submenu for Blur
        blur = [
            ('Bilateral Filter', 'scikit_bilateral'),
            ('Gaussian Blur', 'scikit_gaussian'),
            ('Median Blur', 'scikit_median'),
        ]

        self.add_submenu('Blur', blur)

        # Submenu for Edge Detection
        edge_detection = [
            ('Canny', 'scikit_canny'),
            ('Laplacian', 'scikit_laplacian'),
            ('Scharr', 'scikit_scharr'),
            ('Sobel', 'scikit_sobel'),
        ]

        self.add_submenu('Edge Detection', edge_detection)

        # Submenu for Feature Detection
        feature_detection = [
            ('CLAHE', 'scikit_clahe'),
            ('ORB', 'scikit_orb'),
            ('SIFT', 'scikit_sift'),
        ]

        self.add_submenu('Feature Detection', feature_detection)

        # Submenu for Morphological
        morphological = [
            ('Black Hat', 'scikit_black_hat'),
            ('Closing', 'scikit_closing'),
            ('Dilation', 'scikit_dilation'),
            ('Erosion', 'scikit_erosion'),
            ('Morphological Gradient', 'scikit_morphological_gradient'),
            ('Opening', 'scikit_opening'),
            ('Top Hat', 'scikit_top_hat'),
        ]

        self.add_submenu('Morphological', morphological)

        actions = [
            ('Brightness', 'scikit_brightness'),
            ('Contour', 'scikit_contour'),
            ('Contrast', 'scikit_contrast'),
            ('Difference of Gaussians', 'scikit_difference_of_gaussians'),
            ('Histogram Equalization', 'scikit_histogram_equalization'),
            ('Hough Transform', 'scikit_hough'),
            ('Sharpen', 'scikit_sharpen'),
            ('Superpixel Segmentation', 'scikit_superpixel_segmentation'),
            ('Threshold', 'scikit_threshold'),
            ('DBSCAN', 'scikit_dbscan'),
            ('HOG', 'scikit_hog'),
            ('Skeletonize', 'scikit_skeletonize'),
            ('Watershed', 'scikit_watershed'),
        ]

        self.add_actions(self, actions)
