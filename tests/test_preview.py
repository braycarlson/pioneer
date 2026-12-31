import time

import numpy as np

from gui.filter_presenter import FilterPresenter
from gui.preview import PreviewCache
from gui.state import ImageState


def test_preview_cache_evicts_least_recently_used():
    cache = PreviewCache(40)
    first = np.zeros((4, 4), dtype=np.uint8)
    second = np.zeros((4, 4), dtype=np.uint8)
    third = np.zeros((4, 4), dtype=np.uint8)

    cache.put('first', first)
    cache.put('second', second)
    cache.get('first')
    cache.put('third', third)

    assert cache.get('first') is first
    assert cache.get('second') is None
    assert cache.get('third') is third


def test_preview_cache_keeps_single_entry_beyond_budget():
    cache = PreviewCache(1)
    image = np.zeros((4, 4), dtype=np.uint8)

    cache.put('key', image)

    assert cache.get('key') is image


def test_preview_cache_size_matches_its_entries():
    rng = np.random.default_rng(11)
    cache = PreviewCache(100)

    for _ in range(200):
        key = str(rng.integers(0, 8))
        image = np.zeros((4, rng.integers(1, 40)), dtype=np.uint8)

        cache.put(key, image)

        assert cache.get(key) is image
        assert cache.size == sum(entry.nbytes for entry in cache.entries.values())
        assert cache.size <= max(cache.budget, image.nbytes)


def test_preview_plan_does_not_commit_parameter():
    image = np.zeros((8, 8), dtype=np.uint8)
    state = ImageState(image)

    state.add_filter({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 1.0},
        'signal': 'pil_brightness'
    })

    preview = {
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 2.0},
        'signal': 'pil_brightness'
    }

    key, plan = state.preview_plan(preview)

    assert isinstance(key, str)
    assert state.filter[0].parameter == {'factor': 1.0}
    assert plan[0]['parameter'] == {'factor': 2.0}
    assert plan[0]['is_visible'] is True


def test_preview_coalesces_to_latest_request(qapp):
    image = np.full((8, 8), 100, dtype=np.uint8)
    state = ImageState(image)

    state.add_filter({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 1.0},
        'signal': 'pil_brightness'
    })

    presenter = FilterPresenter('tab-preview', state)
    images = []

    presenter.image_changed.connect(images.append)
    presenter.preview({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 2.0},
        'signal': 'pil_brightness'
    })
    presenter.preview({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 3.0},
        'signal': 'pil_brightness'
    })

    deadline = time.monotonic() + 5.0

    while time.monotonic() < deadline:
        if images:
            break

        qapp.processEvents()
        time.sleep(0.01)

    assert len(images) == 1
    assert images[0].mean() == 255
    assert state.filter[0].parameter == {'factor': 1.0}

    presenter.deleteLater()
