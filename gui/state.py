from __future__ import annotations

import hashlib
import json
import numpy as np

from constant import PREVIEW_CACHE_BUDGET
from filter.factory import FilterFactory
from filter.utility import as_uint8
from gui.filter import FilterItem
from gui.preview import PreviewCache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy.typing as npt
    from typing_extensions import Any


class ImageState:
    def __init__(self, original: npt.NDArray[np.uint8]):
        assert original.dtype == np.uint8
        assert 2 <= original.ndim <= 3
        assert original.size > 0

        self.filter: list[FilterItem] = []
        self.image: npt.NDArray[np.uint8] = original.copy()
        self.original: npt.NDArray[np.uint8] = original
        self.preview = PreviewCache(PREVIEW_CACHE_BUDGET)

    def _apply_and_cache(self) -> None:
        key = self._generate_key(self.filter)
        image = self.preview.get(key)

        if image is not None:
            self.image = image

            return

        self.apply_filter()
        self.preview.put(key, self.image)

    def _generate_key(self, items: list[FilterItem]) -> str:
        assert len({item.identifier for item in items}) == len(items)

        # Generate a cache key for the current state including the edited filter
        identifier = [
            (item.identifier, item.is_visible, item.parameter)
            for item in items
        ]

        string = json.dumps(identifier, sort_keys=True).encode()
        return hashlib.md5(string).hexdigest()

    def _update_filter(self, data: dict[str, Any]) -> list[FilterItem]:
        assert len(data['identifier']) > 0

        collection: list[FilterItem] = []

        identifier = data.get('identifier')

        for item in self.filter:
            if item.identifier == identifier:
                is_visible = item.is_visible

                item = FilterItem.from_data(data)
                item.is_visible = is_visible

            collection.append(item)

        if not any(item.identifier == identifier for item in self.filter):
            collection.append(FilterItem.from_data(data))

        return collection

    def add_filter(self, data: dict[str, Any]) -> None:
        assert len(data['identifier']) > 0

        identifier = data.get('identifier')

        item = next(
            (item for item in self.filter if item.identifier == identifier),
            None
        )

        if item is None:
            item = FilterItem.from_data(data)
            self.filter.append(item)
        else:
            parameter = data.get('parameter')

            if isinstance(parameter, dict):
                item.parameter = parameter

        self._apply_and_cache()

    def apply_filter(self) -> None:
        self.image = self.original.copy()

        for item in self.filter:
            if item.is_visible:
                instance = FilterFactory.create_filter(item.to_data())
                self.image = as_uint8(instance.apply(self.image))

    def preview_plan(
        self,
        data: dict[str, Any]
    ) -> tuple[str, list[dict[str, Any]]]:
        assert len(data['identifier']) > 0

        items = self._update_filter(data)
        key = self._generate_key(items)
        plan = []

        for item in items:
            entry = item.to_data()
            entry['is_visible'] = item.is_visible
            plan.append(entry)

        return key, plan

    def remove_filter(self, identifier: str) -> None:
        assert len(identifier) > 0

        self.filter = [
            item
            for item in self.filter
            if item.identifier != identifier
        ]

        self._apply_and_cache()

    def toggle_visibility(self, identifier: str) -> None:
        assert len(identifier) > 0

        for item in self.filter:
            if item.identifier == identifier:
                item.is_visible = not item.is_visible
                break

        self._apply_and_cache()

    def update_filter(self, data: dict[str, Any]) -> None:
        assert len(data['identifier']) > 0

        identifier = data.get('identifier')
        parameter = data.get('parameter')

        if not isinstance(parameter, dict):
            return

        for item in self.filter:
            if item.identifier == identifier:
                item.parameter = parameter
                break

        self._apply_and_cache()
