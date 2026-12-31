import numpy as np
import pytest

from filter.factory import FilterFactory
from filter.pillow import odd_size


PIL_FILTERS = tuple(sorted(FilterFactory._mapping['pil']))


def make_image() -> np.ndarray:
    image = np.zeros((64, 64), dtype=np.uint8)
    image[16:48, 16:48] = 160
    image[24:40, 24:40] = 240
    image[0:8, 0:8] = 64

    return image


@pytest.mark.parametrize('name', PIL_FILTERS)
def test_pil_filter_applies_to_grayscale(name):
    assert FilterFactory._mapping['pil'][name].__module__ == 'filter.pillow'

    image = make_image()
    data = {'library': 'pil', 'name': name, 'parameter': {}}

    result = FilterFactory.create_filter(data).apply(image)

    assert result.ndim == 2
    assert result.dtype == np.uint8
    assert result.shape == image.shape


@pytest.mark.parametrize('name', PIL_FILTERS)
def test_pil_filter_applies_to_rgb(name):
    assert FilterFactory._mapping['pil'][name].__module__ == 'filter.pillow'

    image = np.dstack([make_image(), make_image()[::-1], make_image()[:, ::-1]])
    data = {'library': 'pil', 'name': name, 'parameter': {}}

    result = FilterFactory.create_filter(data).apply(image)

    assert result.ndim == 3
    assert result.shape[2] == 3
    assert result.dtype == np.uint8
    assert result.shape[:2] == image.shape[:2]


def test_pil_invert_is_involution():
    image = make_image()
    data = {'library': 'pil', 'name': 'invert', 'parameter': {}}
    instance = FilterFactory.create_filter(data)

    result = instance.apply(instance.apply(image))

    assert np.array_equal(result, image)


def test_pil_threshold_is_binary():
    image = make_image()
    data = {
        'library': 'pil',
        'name': 'threshold',
        'parameter': {'threshold': 128}
    }

    result = FilterFactory.create_filter(data).apply(image)

    assert set(np.unique(result)) <= {0, 255}


def test_pil_opening_and_closing_bracket_source():
    image = make_image()
    window = np.s_[8:56, 8:56]
    opening = FilterFactory.create_filter(
        {'library': 'pil', 'name': 'opening', 'parameter': {'kernel_size': 5}}
    ).apply(image)
    closing = FilterFactory.create_filter(
        {'library': 'pil', 'name': 'closing', 'parameter': {'kernel_size': 5}}
    ).apply(image)

    assert np.all(opening[window] <= image[window])
    assert np.all(image[window] <= closing[window])


def test_pil_top_hat_and_black_hat_are_nonnegative():
    image = make_image()

    top_hat = FilterFactory.create_filter(
        {'library': 'pil', 'name': 'top_hat', 'parameter': {}}
    ).apply(image)
    black_hat = FilterFactory.create_filter(
        {'library': 'pil', 'name': 'black_hat', 'parameter': {}}
    ).apply(image)

    assert np.issubdtype(top_hat.dtype, np.integer)
    assert np.issubdtype(black_hat.dtype, np.integer)
    assert top_hat.min() >= 0
    assert black_hat.min() >= 0


def test_pil_rank_extremes_match_erosion_and_dilation():
    image = make_image()
    erosion = FilterFactory.create_filter(
        {'library': 'pil', 'name': 'erosion', 'parameter': {'kernel_size': 5}}
    ).apply(image)
    dilation = FilterFactory.create_filter(
        {'library': 'pil', 'name': 'dilation', 'parameter': {'kernel_size': 5}}
    ).apply(image)
    minimum = FilterFactory.create_filter(
        {
            'library': 'pil',
            'name': 'rank',
            'parameter': {'kernel_size': 5, 'rank': 0}
        }
    ).apply(image)
    maximum = FilterFactory.create_filter(
        {
            'library': 'pil',
            'name': 'rank',
            'parameter': {'kernel_size': 5, 'rank': 100}
        }
    ).apply(image)

    assert np.array_equal(minimum, erosion)
    assert np.array_equal(maximum, dilation)


def test_pil_unsharp_mask_is_identity_without_detail():
    image = make_image()
    data = {
        'library': 'pil',
        'name': 'unsharp_mask',
        'parameter': {'radius': 2, 'percent': 0, 'threshold': 0}
    }

    result = FilterFactory.create_filter(data).apply(image)

    assert np.array_equal(result, image)


def test_odd_size_coerces_even_values():
    assert odd_size(2, 3) == 3
    assert odd_size(4, 3) == 5
    assert odd_size(1, 3) == 3
    assert odd_size(7) == 7
