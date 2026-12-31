from __future__ import annotations

import numpy as np
import numpy.typing as npt


def as_uint8(image: npt.NDArray) -> npt.NDArray[np.uint8]:
    assert image.size > 0

    array = np.asarray(image)

    if array.dtype == np.bool_:
        return (array.astype(np.uint8) * 255)

    if np.issubdtype(array.dtype, np.floating):
        array = np.nan_to_num(array, nan=0.0, posinf=255.0, neginf=0.0)

        minimum = float(array.min())
        maximum = float(array.max())

        if 0.0 <= minimum <= maximum <= 1.0:
            array = array * 255.0
        elif maximum > minimum:
            array = (array - minimum) / (maximum - minimum) * 255.0
        else:
            array = np.zeros_like(array)

        return np.clip(array, 0, 255).astype(np.uint8)

    if array.dtype == np.uint8:
        return array

    return np.clip(array, 0, 255).astype(np.uint8)


def channel_count(image: npt.NDArray) -> int:
    assert 2 <= image.ndim <= 3

    if image.ndim == 2:
        return 1

    return image.shape[2]
