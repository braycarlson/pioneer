from __future__ import annotations

import math
import numpy as np
import numpy.typing as npt

from filter.base import BaseFilter
from filter.utility import as_uint8
from PIL import (
    Image,
    ImageChops,
    ImageEnhance,
    ImageFilter,
    ImageOps
)


def from_pil(image: Image.Image) -> npt.NDArray:
    assert image.mode in ('L', 'RGB', 'RGBA')

    return np.asarray(image).copy()


def odd_size(value: float, minimum: int = 1) -> int:
    assert math.isfinite(value)
    assert minimum > 0

    size = max(minimum, int(value))

    if size % 2 == 0:
        size = size + 1

    assert size % 2 == 1

    return size


def to_pil(image: npt.NDArray) -> Image.Image:
    assert image.size > 0

    array = as_uint8(image)

    match array.shape:
        case (_, _) | (_, _, 3 | 4):
            return Image.fromarray(array)
        case (_, _, 1):
            return Image.fromarray(array[:, :, 0])
        case _:
            message = 'Unsupported image format'
            raise ValueError(message)


class PILAutocontrastFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'autocontrast'

    def __repr__(self) -> str:
        return 'autocontrast'

    def __str__(self) -> str:
        return 'autocontrast'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        cutoff = self.parameter.get('cutoff', 0)

        result = ImageOps.autocontrast(to_pil(image), cutoff=cutoff)

        return from_pil(result)


class PILBlackHatFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        source = to_pil(image)
        eroded = source.filter(ImageFilter.MinFilter(size))
        closed = eroded.filter(ImageFilter.MaxFilter(size))

        return from_pil(ImageChops.subtract(closed, source))


class PILBoxBlurFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'box_blur'

    def __repr__(self) -> str:
        return 'box_blur'

    def __str__(self) -> str:
        return 'box_blur'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        radius = self.parameter.get('radius', 2.0)

        result = to_pil(image).filter(ImageFilter.BoxBlur(radius))

        return from_pil(result)


class PILBrightnessFilter(BaseFilter):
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

        factor = self.parameter.get('factor', 1.0)

        result = ImageEnhance.Brightness(to_pil(image)).enhance(factor)

        return from_pil(result)


class PILClosingFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        result = (
            to_pil(image)
            .filter(ImageFilter.MinFilter(size))
            .filter(ImageFilter.MaxFilter(size))
        )

        return from_pil(result)


class PILContourFilter(BaseFilter):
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

        result = to_pil(image).filter(ImageFilter.CONTOUR)

        return from_pil(result)


class PILContrastFilter(BaseFilter):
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

        factor = self.parameter.get('factor', 1.0)

        result = ImageEnhance.Contrast(to_pil(image)).enhance(factor)

        return from_pil(result)


class PILDetailFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'detail'

    def __repr__(self) -> str:
        return 'detail'

    def __str__(self) -> str:
        return 'detail'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.DETAIL)

        return from_pil(result)


class PILDilationFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        result = to_pil(image).filter(ImageFilter.MaxFilter(size))

        return from_pil(result)


class PILEdgeEnhanceFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'edge_enhance'

    def __repr__(self) -> str:
        return 'edge_enhance'

    def __str__(self) -> str:
        return 'edge_enhance'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.EDGE_ENHANCE)

        return from_pil(result)


class PILEdgeEnhanceMoreFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'edge_enhance_more'

    def __repr__(self) -> str:
        return 'edge_enhance_more'

    def __str__(self) -> str:
        return 'edge_enhance_more'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.EDGE_ENHANCE_MORE)

        return from_pil(result)


class PILEmbossFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'emboss'

    def __repr__(self) -> str:
        return 'emboss'

    def __str__(self) -> str:
        return 'emboss'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.EMBOSS)

        return from_pil(result)


class PILEqualizeFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'equalize'

    def __repr__(self) -> str:
        return 'equalize'

    def __str__(self) -> str:
        return 'equalize'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = ImageOps.equalize(to_pil(image))

        return from_pil(result)


class PILErosionFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        result = to_pil(image).filter(ImageFilter.MinFilter(size))

        return from_pil(result)


class PILFindEdgesFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'find_edges'

    def __repr__(self) -> str:
        return 'find_edges'

    def __str__(self) -> str:
        return 'find_edges'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.FIND_EDGES)

        return from_pil(result)


class PILGaussianBlurFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'gaussian'

    def __repr__(self) -> str:
        return 'gaussian'

    def __str__(self) -> str:
        return 'gaussian'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        radius = self.parameter.get('radius', 2.0)

        result = to_pil(image).filter(ImageFilter.GaussianBlur(radius))

        return from_pil(result)


class PILInvertFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'invert'

    def __repr__(self) -> str:
        return 'invert'

    def __str__(self) -> str:
        return 'invert'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = ImageOps.invert(to_pil(image))

        return from_pil(result)


class PILMedianFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'median'

    def __repr__(self) -> str:
        return 'median'

    def __str__(self) -> str:
        return 'median'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        result = to_pil(image).filter(ImageFilter.MedianFilter(size))

        return from_pil(result)


class PILModeFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'mode'

    def __repr__(self) -> str:
        return 'mode'

    def __str__(self) -> str:
        return 'mode'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        result = to_pil(image).filter(ImageFilter.ModeFilter(size))

        return from_pil(result)


class PILMorphologicalGradientFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        source = to_pil(image)
        eroded = source.filter(ImageFilter.MinFilter(size))
        dilated = source.filter(ImageFilter.MaxFilter(size))

        return from_pil(ImageChops.subtract(dilated, eroded))


class PILOpeningFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        result = (
            to_pil(image)
            .filter(ImageFilter.MinFilter(size))
            .filter(ImageFilter.MaxFilter(size))
        )

        return from_pil(result)


class PILPosterizeFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'posterize'

    def __repr__(self) -> str:
        return 'posterize'

    def __str__(self) -> str:
        return 'posterize'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        bits = int(self.parameter.get('bits', 4))
        bits = min(8, max(1, bits))

        result = ImageOps.posterize(to_pil(image), bits)

        return from_pil(result)


class PILRankFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'rank'

    def __repr__(self) -> str:
        return 'rank'

    def __str__(self) -> str:
        return 'rank'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        size = odd_size(self.parameter.get('kernel_size', 3), 3)
        percent = self.parameter.get('rank', 50)
        percent = min(100.0, max(0.0, float(percent)))

        rank = round(percent / 100.0 * (size * size - 1))
        result = to_pil(image).filter(ImageFilter.RankFilter(size, rank))

        return from_pil(result)


class PILSharpenFilter(BaseFilter):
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

        result = to_pil(image).filter(ImageFilter.SHARPEN)

        return from_pil(result)


class PILSharpnessFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'sharpness'

    def __repr__(self) -> str:
        return 'sharpness'

    def __str__(self) -> str:
        return 'sharpness'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        factor = self.parameter.get('factor', 1.0)

        result = ImageEnhance.Sharpness(to_pil(image)).enhance(factor)

        return from_pil(result)


class PILSmoothFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'smooth'

    def __repr__(self) -> str:
        return 'smooth'

    def __str__(self) -> str:
        return 'smooth'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.SMOOTH)

        return from_pil(result)


class PILSmoothMoreFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'smooth_more'

    def __repr__(self) -> str:
        return 'smooth_more'

    def __str__(self) -> str:
        return 'smooth_more'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        result = to_pil(image).filter(ImageFilter.SMOOTH_MORE)

        return from_pil(result)


class PILSolarizeFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'solarize'

    def __repr__(self) -> str:
        return 'solarize'

    def __str__(self) -> str:
        return 'solarize'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        threshold = int(self.parameter.get('threshold', 128))
        threshold = min(255, max(0, threshold))

        result = ImageOps.solarize(to_pil(image), threshold)

        return from_pil(result)


class PILThresholdFilter(BaseFilter):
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

        threshold = int(self.parameter.get('threshold', 128))
        threshold = min(255, max(0, threshold))

        result = to_pil(image).point(
            lambda value: 255 if value > threshold else 0
        )

        return from_pil(result)


class PILTopHatFilter(BaseFilter):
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

        size = odd_size(self.parameter.get('kernel_size', 3), 3)

        source = to_pil(image)
        eroded = source.filter(ImageFilter.MinFilter(size))
        opened = eroded.filter(ImageFilter.MaxFilter(size))

        return from_pil(ImageChops.subtract(source, opened))


class PILUnsharpMaskFilter(BaseFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = 'unsharp_mask'

    def __repr__(self) -> str:
        return 'unsharp_mask'

    def __str__(self) -> str:
        return 'unsharp_mask'

    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        radius = self.parameter.get('radius', 2.0)
        percent = int(self.parameter.get('percent', 150))
        threshold = int(self.parameter.get('threshold', 3))

        result = to_pil(image).filter(
            ImageFilter.UnsharpMask(
                radius=radius,
                percent=percent,
                threshold=threshold
            )
        )

        return from_pil(result)
