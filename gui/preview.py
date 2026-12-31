from __future__ import annotations

import numpy as np
import threading

from collections import OrderedDict

from filter.factory import FilterFactory
from filter.utility import as_uint8
from PyQt6.QtCore import QObject, QRunnable, pyqtSignal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy.typing as npt
    from typing_extensions import Any


class PreviewCache:
    def __init__(self, budget: int):
        assert budget > 0

        self.budget = budget
        self.entries: OrderedDict[str, npt.NDArray[np.uint8]] = OrderedDict()
        self.size = 0

    def _evict(self) -> None:
        for key in list(self.entries)[:-1]:
            if self.size <= self.budget:
                break

            image = self.entries.pop(key)

            self.size -= image.nbytes

    def get(self, key: str) -> npt.NDArray[np.uint8] | None:
        assert len(key) > 0

        image = self.entries.get(key)

        if image is None:
            return None

        self.entries.move_to_end(key)

        return image

    def put(self, key: str, image: npt.NDArray[np.uint8]) -> None:
        assert len(key) > 0
        assert image.nbytes > 0

        previous = self.entries.pop(key, None)

        if previous is not None:
            self.size -= previous.nbytes

        self.entries[key] = image
        self.size += image.nbytes

        self._evict()


class PreviewSignals(QObject):
    cancelled = pyqtSignal()
    completed = pyqtSignal(int, str, object)
    failed = pyqtSignal(int, str)


class PreviewTask(QRunnable):
    def __init__(
        self,
        cancel: threading.Event,
        generation: int,
        items: list[dict[str, Any]],
        key: str,
        original: npt.NDArray[np.uint8]
    ):
        assert isinstance(cancel, threading.Event)
        assert generation > 0
        assert len(items) > 0
        assert len(key) > 0
        assert original.dtype == np.uint8
        assert 2 <= original.ndim <= 3
        assert original.size > 0

        super().__init__()

        self.cancel = cancel
        self.generation = generation
        self.items = items
        self.key = key
        self.original = original
        self.signals = PreviewSignals()

    def run(self) -> None:
        if self.cancel.is_set():
            self.signals.cancelled.emit()

            return

        try:
            image = self.original.copy()

            for item in self.items:
                if self.cancel.is_set():
                    self.signals.cancelled.emit()

                    return

                if not item.get('is_visible', True):
                    continue

                instance = FilterFactory.create_filter(item)
                image = as_uint8(instance.apply(image))
        except Exception as error:
            self.signals.failed.emit(self.generation, str(error))

            return

        self.signals.completed.emit(self.generation, self.key, image)
