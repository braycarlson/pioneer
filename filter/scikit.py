from __future__ import annotations

import numpy as np
import numpy.typing as npt

from constant import COLOR
from filter.base import BaseFilter
from filter.utility import channel_count
from scipy import ndimage as ndi
from skimage import exposure
from skimage import measure
from skimage.draw import circle_perimeter, line
from sklearn.cluster import DBSCAN
from skimage.feature import (
    canny,
    hog,
    ORB,
    peak_local_max,
    SIFT
)
from skimage.filters import (
    gaussian,
    laplace,
    median,
    scharr,
    sobel,
    threshold_local,
    threshold_otsu,
    unsharp_mask
)
from skimage.measure import label
from skimage.morphology import (
    dilation,
    erosion,
    skeletonize
)
from skimage.restoration import denoise_bilateral
from skimage.segmentation import slic, watershed
from skimage.transform import probabilistic_hough_line


def as_rgb(image: npt.NDArray[np.uint8]) -> npt.NDArray:
    assert image.dtype == np.uint8
    assert 2 <= image.ndim <= 3
    assert image.size > 0

    if image.ndim == 2:
        image = np.stack([image] * 3, axis=-1)
    elif image.shape[2] == 1:
        image = np.repeat(image, 3, axis=2)
    elif image.shape[2] > 3:
        image = image[:, :, :3]

    return np.clip(image, 0, 255).astype(np.uint8)


def binary_footprint(parameter: dict) -> npt.NDArray[np.bool_]:
    assert isinstance(parameter, dict)

    footprint = parameter.get('selem')

    if footprint is not None:
        return np.asarray(footprint, dtype=bool)

    kernel_size = int(parameter.get('kernel_size', 3))
    kernel_size = max(1, kernel_size)

    if kernel_size % 2 == 0:
        kernel_size = kernel_size + 1

    return np.ones((kernel_size, kernel_size), dtype=bool)


def draw_keypoints(image: npt.NDArray, keypoints: npt.NDArray) -> npt.NDArray:
    assert image.dtype == np.uint8
    assert 2 <= image.ndim <= 3
    assert image.size > 0
    assert keypoints.shape[1:] == (2,)

    canvas = as_rgb(image)
    height, width = image.shape[:2]

    for keypoint in np.asarray(keypoints):
        row = round(keypoint[0])
        column = round(keypoint[1])

        if not 0 <= row < height:
            continue

        if not 0 <= column < width:
            continue

        rr, cc = circle_perimeter(
            row,
            column,
            radius=3,
            shape=(height, width)
        )

        canvas[rr, cc] = (255, 0, 0)

    return canvas


def draw_lines(image: npt.NDArray, lines: list) -> npt.NDArray:
    assert image.dtype == np.uint8
    assert 2 <= image.ndim <= 3
    assert image.size > 0
    assert isinstance(lines, list)

    canvas = as_rgb(image)
    height, width = image.shape[:2]

    for start, end in lines:
        rr, cc = line(
            int(start[0]),
            int(start[1]),
            int(end[0]),
            int(end[1])
        )

        valid = (
            (rr >= 0)
            & (rr < height)
            & (cc >= 0)
            & (cc < width)
        )

        canvas[rr[valid], cc[valid]] = (255, 0, 0)

    return canvas


def render_contours(image: npt.NDArray[np.uint8]) -> npt.NDArray:
    assert image.dtype == np.uint8
    assert 2 <= image.ndim <= 3
    assert image.size > 0

    canvas = as_rgb(image)
    height, width = image.shape[:2]

    gray = (
        image.astype(float).mean(axis=2)
        if image.ndim == 3
        else image.astype(float)
    )

    if gray.max() > 1.0:
        gray = gray / 255.0

    for contour in measure.find_contours(gray, 0.5):
        rows = np.clip(np.rint(contour[:, 0]).astype(int), 0, height - 1)
        columns = np.clip(np.rint(contour[:, 1]).astype(int), 0, width - 1)

        canvas[rows, columns] = (0, 255, 0)

    return canvas


class ScikitBilateralFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'bilateral_filter'

    def __repr__(self) -> str:
        return 'bilateral_filter'

    def __str__(self) -> str:
        return 'bilateral_filter'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        sigma_color = self.parameter.get('sigma_color', 1.0)
        sigma_spatial = self.parameter.get('sigma_spatial', 1.0)

        return denoise_bilateral(
            image,
            sigma_color=sigma_color,
            sigma_spatial=sigma_spatial
        )


class ScikitBlackHatFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'black_hat'

    def __repr__(self) -> str:
        return 'black_hat'

    def __str__(self) -> str:
        return 'black_hat'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        iterations = self.parameter.get('iterations', 1)

        binary = (image > 128).astype(bool)

        original = binary.copy()

        for _ in range(iterations):
            binary = dilation(binary)

        for _ in range(iterations):
            binary = erosion(binary)

        result = np.logical_xor(original, binary)

        return result.astype(np.uint8) * 255


class ScikitBrightnessFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'brightness'

    def __repr__(self) -> str:
        return 'brightness'

    def __str__(self) -> str:
        return 'brightness'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        gamma = self.parameter.get('gamma', 1.0)
        return exposure.adjust_gamma(image, gamma=gamma)


class ScikitCannyFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'canny'

    def __repr__(self) -> str:
        return 'canny'

    def __str__(self) -> str:
        return 'canny'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        sigma = self.parameter.get('sigma', 1.0)
        low_threshold = self.parameter.get('low_threshold', 0.1)
        high_threshold = self.parameter.get('high_threshold', 0.2)

        return canny(
            image,
            sigma=sigma,
            low_threshold=low_threshold,
            high_threshold=high_threshold
        )


class ScikitCLAHEFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'clahe'

    def __repr__(self) -> str:
        return 'clahe'

    def __str__(self) -> str:
        return 'clahe'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        clip_limit = self.parameter.get('clip_limit', 0.01)
        kernel_size = self.parameter.get('grid_size', (8, 8))

        return exposure.equalize_adapthist(
            image,
            clip_limit=clip_limit,
            kernel_size=kernel_size
        )


class ScikitClosingFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'closing'

    def __repr__(self) -> str:
        return 'closing'

    def __str__(self) -> str:
        return 'closing'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        iterations = self.parameter.get('iterations', 1)

        binary = (image > 128).astype(bool)

        for _ in range(iterations):
            binary = dilation(binary)

        for _ in range(iterations):
            binary = erosion(binary)

        return binary.astype(np.uint8) * 255


class ScikitContourFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'contour'

    def __repr__(self) -> str:
        return 'contour'

    def __str__(self) -> str:
        return 'contour'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        return render_contours(image)


class ScikitContrastFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'contrast'

    def __repr__(self) -> str:
        return 'contrast'

    def __str__(self) -> str:
        return 'contrast'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        contrast = self.parameter.get('contrast', 1.0)

        adjusted = exposure.rescale_intensity(
            image,
            in_range='image',
            out_range='dtype'
        )

        return adjusted * contrast


class ScikitDBSCANFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'dbscan'

    def __repr__(self) -> str:
        return 'dbscan'

    def __str__(self) -> str:
        return 'dbscan'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        eps = self.parameter.get('epsilon', 10)
        samples_min = self.parameter.get('min_samples', 5)

        if channel_count(image) == 3:
            flat = image.reshape(-1, 3)
        elif image.ndim == 2:
            flat = np.repeat(image[:, :, np.newaxis], 3, axis=2).reshape(-1, 3)
        else:
            message = 'Unsupported image format'
            raise ValueError(message)

        dbscan = DBSCAN(eps=eps, min_samples=samples_min)
        labels = dbscan.fit_predict(flat)

        clustered = np.array(
            [
                COLOR[0]
                if label == -1 else COLOR[int(label) % len(COLOR)]
                for label in labels
            ]
        )
        clustered = (clustered * 255).astype(np.uint8)

        if image.ndim == 2:
            return clustered.reshape(
                image.shape[0],
                image.shape[1],
                3
            )

        return clustered.reshape(image.shape)


class ScikitDifferenceOfGaussiansFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'difference_of_gaussians'

    def __repr__(self) -> str:
        return 'difference_of_gaussians'

    def __str__(self) -> str:
        return 'difference_of_gaussians'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        sigma1 = self.parameter.get('sigma1', 1.0)
        sigma2 = self.parameter.get('sigma2', 2.0)

        first = gaussian(image, sigma=sigma1)
        second = gaussian(image, sigma=sigma2)

        return first - second


class ScikitDilationFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'dilation'

    def __repr__(self) -> str:
        return 'dilation'

    def __str__(self) -> str:
        return 'dilation'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        footprint = binary_footprint(self.parameter)

        binary = (image > 128).astype(bool)
        return dilation(binary, footprint=footprint).astype(np.uint8) * 255


class ScikitErosionFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'erosion'

    def __repr__(self) -> str:
        return 'erosion'

    def __str__(self) -> str:
        return 'erosion'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        footprint = binary_footprint(self.parameter)

        binary = (image > 128).astype(bool)
        return erosion(binary, footprint=footprint).astype(np.uint8) * 255


class ScikitGaussianBlurFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'gaussian_blur'

    def __repr__(self) -> str:
        return 'gaussian_blur'

    def __str__(self) -> str:
        return 'gaussian_blur'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        sigma = self.parameter.get('sigma', 1.0)

        return gaussian(image, sigma=sigma)


class ScikitHistogramEqualizationFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'histogram_equalization'

    def __repr__(self) -> str:
        return 'histogram_equalization'

    def __str__(self) -> str:
        return 'histogram_equalization'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        return exposure.equalize_hist(image)


class ScikitHOGFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'hog'

    def __repr__(self) -> str:
        return 'hog'

    def __str__(self) -> str:
        return 'hog'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        orientations = self.parameter.get('orientation', 1)

        _, result = hog(
            image,
            orientations=orientations,
            pixels_per_cell=(16, 16),
            cells_per_block=(1, 1),
            visualize=True,
        )

        return result


class ScikitHoughTransformFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'hough'

    def __repr__(self) -> str:
        return 'hough'

    def __str__(self) -> str:
        return 'hough'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        threshold = self.parameter.get('threshold', 10)
        line_length = self.parameter.get('line_length', 5)
        line_gap = self.parameter.get('line_gap', 3)

        lines = probabilistic_hough_line(
            image,
            threshold=threshold,
            line_length=line_length,
            line_gap=line_gap
        )

        return draw_lines(image, lines)


class ScikitLaplacianFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'laplacian'

    def __repr__(self) -> str:
        return 'laplacian'

    def __str__(self) -> str:
        return 'laplacian'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        return laplace(image)


class ScikitMedianBlurFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'median_blur'

    def __repr__(self) -> str:
        return 'median_blur'

    def __str__(self) -> str:
        return 'median_blur'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        kernel_size = self.parameter.get('kernel_size', 3)
        footprint = np.ones((kernel_size, kernel_size))

        return median(
            image,
            footprint=footprint
        )


class ScikitMorphologicalGradientFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'morphological_gradient'

    def __repr__(self) -> str:
        return 'morphological_gradient'

    def __str__(self) -> str:
        return 'morphological_gradient'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        iterations = self.parameter.get('iterations', 1)
        footprint = binary_footprint(self.parameter)

        binary = (image > 128).astype(bool)

        dilated = binary.copy()
        eroded = binary.copy()

        for _ in range(iterations):
            dilated = dilation(dilated, footprint=footprint)

        for _ in range(iterations):
            eroded = erosion(eroded, footprint=footprint)

        return np.logical_xor(dilated, eroded).astype(np.uint8) * 255


class ScikitOpeningFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'opening'

    def __repr__(self) -> str:
        return 'opening'

    def __str__(self) -> str:
        return 'opening'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        iterations = self.parameter.get('iterations', 1)

        binary = (image > 128).astype(bool)

        for _ in range(iterations):
            binary = erosion(binary)

        for _ in range(iterations):
            binary = dilation(binary)

        return binary.astype(np.uint8) * 255


class ScikitORBFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'orb'

    def __repr__(self) -> str:
        return 'orb'

    def __str__(self) -> str:
        return 'orb'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        orb = ORB()

        orb.detect_and_extract(image)

        if orb.keypoints is None:
            return as_rgb(image)

        return draw_keypoints(image, orb.keypoints)


class ScikitScharrFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'scharr_operator'

    def __repr__(self) -> str:
        return 'scharr_operator'

    def __str__(self) -> str:
        return 'scharr_operator'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        return scharr(image)


class ScikitSIFTFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'sift'

    def __repr__(self) -> str:
        return 'sift'

    def __str__(self) -> str:
        return 'sift'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        sift = SIFT()

        sift.detect_and_extract(image)

        if sift.keypoints is None:
            return as_rgb(image)

        return draw_keypoints(image, sift.keypoints)


class ScikitSharpenFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'sharpen'

    def __repr__(self) -> str:
        return 'sharpen'

    def __str__(self) -> str:
        return 'sharpen'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        alpha = self.parameter.get('alpha', 1.5)
        amount = self.parameter.get('amount', 1.0)

        return unsharp_mask(image, radius=alpha, amount=amount)


class ScikitSkeletonizeFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'skeletonize'

    def __repr__(self) -> str:
        return 'skeletonize'

    def __str__(self) -> str:
        return 'skeletonize'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        binary = (image > 0).astype(np.uint8)

        return skeletonize(binary).astype(np.uint8) * 255


class ScikitSobelFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'sobel'

    def __repr__(self) -> str:
        return 'sobel'

    def __str__(self) -> str:
        return 'sobel'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        return sobel(image)


class ScikitSuperpixelSegmentationFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'superpixel_segmentation'

    def __repr__(self) -> str:
        return 'superpixel_segmentation'

    def __str__(self) -> str:
        return 'superpixel_segmentation'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        segment_count = self.parameter.get('n_segments', 100)
        compactness = self.parameter.get('compactness', 1.0)

        labels = slic(
            image,
            channel_axis=None,
            n_segments=segment_count,
            compactness=compactness
        )

        colored = np.zeros((*labels.shape, 3), dtype=np.uint8)

        for label_id in np.unique(labels):
            color = COLOR[int(label_id) % len(COLOR)]
            colored[labels == label_id] = (
                np.array(color) * 255
            ).astype(np.uint8)

        return colored


class ScikitThresholdFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'threshold'

    def __repr__(self) -> str:
        return 'threshold'

    def __str__(self) -> str:
        return 'threshold'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        threshold_method = self.parameter.get('method', 'otsu')
        block_size = self.parameter.get('block_size', 35)
        offset = self.parameter.get('offset', 0)

        if threshold_method == 'otsu':
            threshold_value = threshold_otsu(image)
            thresholded_image = image > threshold_value
        elif threshold_method == 'local':
            thresholded_image = image > threshold_local(
                image,
                block_size,
                offset=offset
            )
        else:
            message = f'Unknown threshold method: {threshold_method}'
            raise ValueError(message)

        return thresholded_image.astype(np.uint8) * 255


class ScikitTopHatFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'top_hat'

    def __repr__(self) -> str:
        return 'top_hat'

    def __str__(self) -> str:
        return 'top_hat'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        iterations = self.parameter.get('iterations', 1)

        binary = (image > 128).astype(bool)
        original = binary.copy()

        for _ in range(iterations):
            binary = erosion(binary)

        for _ in range(iterations):
            binary = dilation(binary)

        result = np.logical_xor(original, binary)
        return result.astype(np.uint8) * 255


class ScikitWatershedFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name = 'watershed'

    def __repr__(self) -> str:
        return 'watershed'

    def __str__(self) -> str:
        return 'watershed'

    def _create_markers(
        self,
        image: npt.NDArray,
        distance: npt.NDArray,
        rng: np.random.Generator,
    ) -> npt.NDArray:
        assert distance.shape == image.shape
        assert isinstance(rng, np.random.Generator)

        marker_option = self.parameter.get('marker_option', 'peak_local_max')
        peak_count = self.parameter.get('markers', 10)

        match marker_option:
            case 'peak_local_max':
                local_maxi = peak_local_max(
                    distance,
                    footprint=np.ones((3, 3)),
                    labels=image,
                    num_peaks=peak_count
                )

                markers = label(local_maxi)

                expanded_markers = np.zeros_like(image, dtype=np.int32)

                for marker_idx, coords in enumerate(local_maxi, start=1):
                    expanded_markers[coords[0], coords[1]] = marker_idx

                markers = expanded_markers
            case 'otsu_thresholding':
                thresh = threshold_otsu(image)
                markers = np.zeros_like(image)
                markers[image > thresh] = 1
                markers = label(markers)
            case 'distance_transform':
                distance = ndi.distance_transform_edt(image)
                markers = label(distance > distance.mean())
            case 'manual':
                markers = self.parameter.get(
                    'manual',
                    np.zeros_like(image, dtype=np.int32)
                )
            case 'random':
                markers_count = self.parameter.get('markers', 10)
                expanded_markers = np.zeros_like(image, dtype=np.int32)

                for m in range(1, markers_count + 1):
                    x, y = (
                        rng.integers(0, image.shape[0]),
                        rng.integers(0, image.shape[1])
                    )

                    expanded_markers[x, y] = m

                markers = expanded_markers
            case _:
                message = f'Unknown marker option: {marker_option}'
                raise ValueError(message)

        return markers

    def apply(self, image: npt.NDArray) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        connectivity = self.parameter.get('connectivity', 1)

        if channel_count(image) == 3:
            image = np.mean(image, axis=2)

        # Generate markers
        rng = np.random.default_rng()
        distance = ndi.distance_transform_edt(image)
        markers = self._create_markers(image, distance, rng)

        # Apply Watershed
        labels = watershed(
            -distance,
            markers,
            mask=image,
            connectivity=connectivity
        )

        # Color the segments - this is just for visualization
        segmented = np.zeros(
            (image.shape[0], image.shape[1], 3),
            dtype=np.uint8
        )

        for label_id in np.unique(labels):
            if label_id == 0:
                continue

            segmented[labels == label_id] = rng.integers(0, 255, 3)

        return segmented
