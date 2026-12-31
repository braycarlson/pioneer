from __future__ import annotations

from filter.composite import (
    CompositeSegmentationFilter,
)
from filter.opencv import (
    OpenCVBilateralFilter,
    OpenCVBlackHatFilter,
    OpenCVBrightnessFilter,
    OpenCVCannyFilter,
    OpenCVCLAHEFilter,
    OpenCVClosingFilter,
    OpenCVContourFilter,
    OpenCVContrastFilter,
    OpenCVDifferenceOfGaussiansFilter,
    OpenCVDilationFilter,
    OpenCVErosionFilter,
    OpenCVGaussianBlurFilter,
    OpenCVHistogramEqualizationFilter,
    OpenCVHoughTransformFilter,
    OpenCVLaplacianFilter,
    OpenCVMedianBlurFilter,
    OpenCVMorphologicalGradientFilter,
    OpenCVOpeningFilter,
    OpenCVORBFilter,
    OpenCVScharrFilter,
    OpenCVSobelFilter,
    OpenCVSIFTFilter,
    OpenCVSharpenFilter,
    OpenCVSkeletonizeFilter,
    OpenCVSuperpixelSegmentationFilter,
    OpenCVThresholdFilter,
    OpenCVTopHatFilter
)
from filter.pillow import (
    PILAutocontrastFilter,
    PILBlackHatFilter,
    PILBoxBlurFilter,
    PILBrightnessFilter,
    PILClosingFilter,
    PILContourFilter,
    PILContrastFilter,
    PILDetailFilter,
    PILDilationFilter,
    PILEdgeEnhanceFilter,
    PILEdgeEnhanceMoreFilter,
    PILEmbossFilter,
    PILEqualizeFilter,
    PILErosionFilter,
    PILFindEdgesFilter,
    PILGaussianBlurFilter,
    PILInvertFilter,
    PILMedianFilter,
    PILModeFilter,
    PILMorphologicalGradientFilter,
    PILOpeningFilter,
    PILPosterizeFilter,
    PILRankFilter,
    PILSharpenFilter,
    PILSharpnessFilter,
    PILSmoothFilter,
    PILSmoothMoreFilter,
    PILSolarizeFilter,
    PILThresholdFilter,
    PILTopHatFilter,
    PILUnsharpMaskFilter
)
from filter.scikit import (
    ScikitBilateralFilter,
    ScikitBlackHatFilter,
    ScikitBrightnessFilter,
    ScikitCannyFilter,
    ScikitCLAHEFilter,
    ScikitClosingFilter,
    ScikitContourFilter,
    ScikitContrastFilter,
    ScikitDBSCANFilter,
    ScikitDifferenceOfGaussiansFilter,
    ScikitDilationFilter,
    ScikitErosionFilter,
    ScikitGaussianBlurFilter,
    ScikitHistogramEqualizationFilter,
    ScikitHOGFilter,
    ScikitHoughTransformFilter,
    ScikitLaplacianFilter,
    ScikitMedianBlurFilter,
    ScikitMorphologicalGradientFilter,
    ScikitOpeningFilter,
    ScikitORBFilter,
    ScikitScharrFilter,
    ScikitSobelFilter,
    ScikitSIFTFilter,
    ScikitSharpenFilter,
    ScikitSkeletonizeFilter,
    ScikitSuperpixelSegmentationFilter,
    ScikitThresholdFilter,
    ScikitTopHatFilter,
    ScikitWatershedFilter
)
from typing import ClassVar, TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from filter.base import BaseFilter
    from typing_extensions import Any


class FilterFactory:
    _mapping: ClassVar[dict[str, dict[str, type[BaseFilter]]]] = {
        'composite': {
            'segmentation': CompositeSegmentationFilter
        },
        'opencv': {
            'bilateral': OpenCVBilateralFilter,
            'black_hat': OpenCVBlackHatFilter,
            'brightness': OpenCVBrightnessFilter,
            'canny': OpenCVCannyFilter,
            'clahe': OpenCVCLAHEFilter,
            'closing': OpenCVClosingFilter,
            'contour': OpenCVContourFilter,
            'contrast': OpenCVContrastFilter,
            'dilation': OpenCVDilationFilter,
            'difference_of_gaussians': OpenCVDifferenceOfGaussiansFilter,
            'erosion': OpenCVErosionFilter,
            'gaussian': OpenCVGaussianBlurFilter,
            'histogram_equalization': OpenCVHistogramEqualizationFilter,
            'hough': OpenCVHoughTransformFilter,
            'laplacian': OpenCVLaplacianFilter,
            'median': OpenCVMedianBlurFilter,
            'morphological_gradient': OpenCVMorphologicalGradientFilter,
            'opening': OpenCVOpeningFilter,
            'orb': OpenCVORBFilter,
            'scharr': OpenCVScharrFilter,
            'sift': OpenCVSIFTFilter,
            'sharpen': OpenCVSharpenFilter,
            'skeletonize': OpenCVSkeletonizeFilter,
            'sobel': OpenCVSobelFilter,
            'superpixel_segmentation': OpenCVSuperpixelSegmentationFilter,
            'threshold': OpenCVThresholdFilter,
            'top_hat': OpenCVTopHatFilter
        },
        'pil': {
            'autocontrast': PILAutocontrastFilter,
            'black_hat': PILBlackHatFilter,
            'box_blur': PILBoxBlurFilter,
            'brightness': PILBrightnessFilter,
            'closing': PILClosingFilter,
            'contour': PILContourFilter,
            'contrast': PILContrastFilter,
            'detail': PILDetailFilter,
            'dilation': PILDilationFilter,
            'edge_enhance': PILEdgeEnhanceFilter,
            'edge_enhance_more': PILEdgeEnhanceMoreFilter,
            'emboss': PILEmbossFilter,
            'equalize': PILEqualizeFilter,
            'erosion': PILErosionFilter,
            'find_edges': PILFindEdgesFilter,
            'gaussian': PILGaussianBlurFilter,
            'invert': PILInvertFilter,
            'median': PILMedianFilter,
            'mode': PILModeFilter,
            'morphological_gradient': PILMorphologicalGradientFilter,
            'opening': PILOpeningFilter,
            'posterize': PILPosterizeFilter,
            'rank': PILRankFilter,
            'sharpen': PILSharpenFilter,
            'sharpness': PILSharpnessFilter,
            'smooth': PILSmoothFilter,
            'smooth_more': PILSmoothMoreFilter,
            'solarize': PILSolarizeFilter,
            'threshold': PILThresholdFilter,
            'top_hat': PILTopHatFilter,
            'unsharp_mask': PILUnsharpMaskFilter
        },
        'scikit': {
            'bilateral': ScikitBilateralFilter,
            'black_hat': ScikitBlackHatFilter,
            'brightness': ScikitBrightnessFilter,
            'canny': ScikitCannyFilter,
            'clahe': ScikitCLAHEFilter,
            'closing': ScikitClosingFilter,
            'contour': ScikitContourFilter,
            'contrast': ScikitContrastFilter,
            'dbscan': ScikitDBSCANFilter,
            'dilation': ScikitDilationFilter,
            'difference_of_gaussians': ScikitDifferenceOfGaussiansFilter,
            'erosion': ScikitErosionFilter,
            'gaussian': ScikitGaussianBlurFilter,
            'histogram_equalization': ScikitHistogramEqualizationFilter,
            'hog': ScikitHOGFilter,
            'hough': ScikitHoughTransformFilter,
            'laplacian': ScikitLaplacianFilter,
            'median': ScikitMedianBlurFilter,
            'morphological_gradient': ScikitMorphologicalGradientFilter,
            'opening': ScikitOpeningFilter,
            'orb': ScikitORBFilter,
            'scharr': ScikitScharrFilter,
            'sift': ScikitSIFTFilter,
            'sharpen': ScikitSharpenFilter,
            'skeletonize': ScikitSkeletonizeFilter,
            'sobel': ScikitSobelFilter,
            'superpixel_segmentation': ScikitSuperpixelSegmentationFilter,
            'threshold': ScikitThresholdFilter,
            'top_hat': ScikitTopHatFilter,
            'watershed': ScikitWatershedFilter
        }
    }

    @staticmethod
    def create_filter(data: Mapping[str, Any]) -> BaseFilter:
        if data.get('library') not in FilterFactory._mapping:
            message = f'Unknown filter type: {data.get("library")}/{data.get("name")}'
            raise ValueError(message)

        library = data['library']
        name = data.get('name')
        parameter = data.get('parameter')

        if not isinstance(parameter, dict):
            parameter = {}

        mapping = FilterFactory._mapping[library]
        instance = mapping.get(name)

        if instance is None:
            message = f'Unknown filter type: {library}/{name}'
            raise ValueError(message)

        return instance(parameter)
