import cv2
import numpy as np
import pytest

from filter.base import BaseFilter
from filter.factory import FilterFactory
from filter.scikit import ScikitSkeletonizeFilter
from filter.utility import as_uint8


def make_image() -> np.ndarray:
    rng = np.random.default_rng(7)
    image = rng.integers(0, 256, (64, 64), dtype=np.uint8)
    image[16:48, 16:48] = 200
    image[24:40, 24:40] = 32

    return image


def test_factory_exposes_all_libraries():
    assert set(FilterFactory._mapping) == {
        'composite',
        'opencv',
        'pil',
        'scikit'
    }


@pytest.mark.parametrize('library', sorted(FilterFactory._mapping))
def test_factory_classes_are_filters(library):
    for filter_class in FilterFactory._mapping[library].values():
        assert issubclass(filter_class, BaseFilter)


@pytest.mark.parametrize('library', sorted(FilterFactory._mapping))
def test_factory_applies_every_filter(library):
    assert len(FilterFactory._mapping[library]) > 0

    image = make_image()

    for name in sorted(FilterFactory._mapping[library]):
        data = {'library': library, 'name': name, 'parameter': {}}
        result = as_uint8(
            FilterFactory.create_filter(data).apply(image.copy())
        )

        assert result.ndim in (2, 3)
        assert result.dtype == np.uint8
        assert result.shape[:2] == image.shape[:2]


def test_factory_rejects_unknown_library():
    with pytest.raises(ValueError, match='Unknown filter type'):
        FilterFactory.create_filter(
            {'library': 'unknown', 'name': 'brightness', 'parameter': {}}
        )


def test_factory_rejects_unknown_filter():
    with pytest.raises(ValueError, match='Unknown filter type'):
        FilterFactory.create_filter(
            {'library': 'opencv', 'name': 'missing', 'parameter': {}}
        )


def test_scikit_mapping_uses_scikit_skeletonize():
    assert FilterFactory._mapping['scikit']['skeletonize'] is ScikitSkeletonizeFilter


def test_opencv_sobel_uses_independent_derivatives():
    image = np.zeros((32, 32), dtype=np.uint8)
    image[:, 16:] = 255
    data = {
        'library': 'opencv',
        'name': 'sobel',
        'parameter': {
            'destination_depth': cv2.CV_64F,
            'dx': 1,
            'dy': 0,
            'kernel_size': 3
        }
    }

    result = FilterFactory.create_filter(data).apply(image)
    expected = np.abs(cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3))

    assert np.allclose(result, expected)


def test_scikit_closing_keeps_isolated_pixel():
    image = np.zeros((32, 32), dtype=np.uint8)
    image[16, 16] = 255

    closing = FilterFactory.create_filter(
        {
            'library': 'scikit',
            'name': 'closing',
            'parameter': {'iterations': 1}
        }
    ).apply(image)
    opening = FilterFactory.create_filter(
        {
            'library': 'scikit',
            'name': 'opening',
            'parameter': {'iterations': 1}
        }
    ).apply(image)

    assert closing[16, 16] == 255
    assert opening[16, 16] == 0


def test_scikit_threshold_rejects_unknown_method():
    image = make_image()
    data = {
        'library': 'scikit',
        'name': 'threshold',
        'parameter': {'method': 'unknown'}
    }

    with pytest.raises(ValueError, match='Unknown threshold method'):
        FilterFactory.create_filter(data).apply(image)


def test_scikit_threshold_is_binary():
    image = make_image()
    data = {
        'library': 'scikit',
        'name': 'threshold',
        'parameter': {'method': 'otsu'}
    }

    result = FilterFactory.create_filter(data).apply(image)

    assert set(np.unique(result)) <= {0, 255}


@pytest.mark.parametrize('name', ['contour', 'hough', 'orb', 'sift'])
def test_scikit_feature_filters_return_rgb_images(name):
    assert name in FilterFactory._mapping['scikit']

    image = make_image()
    data = {'library': 'scikit', 'name': name, 'parameter': {}}

    result = FilterFactory.create_filter(data).apply(image)

    assert result.ndim == 3
    assert result.shape[2] == 3
    assert result.dtype == np.uint8


def test_scikit_watershed_rejects_unknown_marker_option():
    image = make_image()

    data = {
        'library': 'scikit',
        'name': 'watershed',
        'parameter': {'marker_option': 'unknown'}
    }

    failure = 'Unknown marker option: unknown'
    instance = FilterFactory.create_filter(data)

    with pytest.raises(ValueError, check=lambda error: str(error) == failure):
        instance.apply(image)


def test_opencv_contour_draws_green_edges():
    image = np.zeros((32, 32), dtype=np.uint8)
    image[8:24, 8:24] = 255
    data = {
        'library': 'opencv',
        'name': 'contour',
        'parameter': {}
    }

    result = FilterFactory.create_filter(data).apply(image)

    assert result.ndim == 3
    assert result.dtype == np.uint8
    assert np.any((result[:, :, 1] == 255) & (result[:, :, 0] == 0))
