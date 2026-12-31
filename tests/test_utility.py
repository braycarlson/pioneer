import cv2
import numpy as np
import pytest

from filter.pillow import to_pil
from filter.utility import as_uint8, channel_count


def test_as_uint8_preserves_uint8():
    image = np.array([[0, 128], [255, 64]], dtype=np.uint8)

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert np.array_equal(result, image)


def test_as_uint8_scales_boolean():
    image = np.array([[False, True], [True, False]])

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert np.array_equal(result, np.array([[0, 255], [255, 0]]))


def test_as_uint8_scales_unit_float():
    image = np.array([[0.0, 0.5], [1.0, 0.25]])

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert np.array_equal(result, np.array([[0, 127], [255, 63]]))


def test_as_uint8_stretches_wide_float():
    image = np.array([[-1.0, 0.0], [1.0, 2.0]])

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert result.min() == 0
    assert result.max() == 255


def test_as_uint8_handles_non_finite_float():
    image = np.array([[np.nan, np.inf], [-np.inf, 128.0]])

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert np.isfinite(result).all()


def test_as_uint8_clips_integer():
    image = np.array([[-10, 0], [255, 300]], dtype=np.int16)

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert np.array_equal(result, np.array([[0, 0], [255, 255]]))


def test_as_uint8_constant_float():
    image = np.full((4, 4), 5.0)

    result = as_uint8(image)

    assert result.dtype == np.uint8
    assert np.array_equal(result, np.zeros((4, 4), dtype=np.uint8))


@pytest.mark.parametrize('shape', [(4, 6), (4, 6, 1), (4, 6, 3), (4, 6, 4)])
def test_channel_count_matches_the_planes_of_opencv(shape):
    assert len(shape) in (2, 3)

    image = np.zeros(shape, dtype=np.uint8)

    assert channel_count(image) == len(cv2.split(image))


def test_to_pil_rejects_unsupported_shape():
    with pytest.raises(ValueError, match='Unsupported image format'):
        to_pil(np.zeros((4, 4, 2), dtype=np.uint8))


def test_to_pil_squeezes_single_channel():
    image = to_pil(np.zeros((4, 4, 1), dtype=np.uint8))

    assert image.mode == 'L'


def test_to_pil_preserves_rgb():
    image = to_pil(np.zeros((4, 4, 3), dtype=np.uint8))

    assert image.mode == 'RGB'
