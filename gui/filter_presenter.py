from __future__ import annotations

import sys
import threading
import uuid
from functools import partial

from gui.dialog.manager import DialogManager
from gui.filter import FilterItem
from gui.preview import PreviewTask
from PyQt6.QtCore import QObject, QThreadPool, QTimer, pyqtSignal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np
    import numpy.typing as npt

    from gui.dialog.floating import Dialog
    from gui.state import ImageState
    from typing_extensions import Any


class FilterPresenter(QObject):
    filters_changed = pyqtSignal(object)
    image_changed = pyqtSignal(object)
    selection_changed = pyqtSignal(int)

    def __init__(self, identifier: str, state: ImageState):
        super().__init__()

        pool = QThreadPool.globalInstance()

        if pool is None:
            message = 'Global thread pool is unavailable'
            raise RuntimeError(message)

        self.cancel_event = threading.Event()
        self.connections: dict[tuple[str, str], Dialog] = {}
        self.current: Dialog | None = None
        self.generation = 0
        self.identifier = identifier
        self.manager = DialogManager()
        self.pool = pool
        self.requested: dict[str, Any] | None = None
        self.running = False
        self.state = state
        self.task: PreviewTask | None = None
        self.timer = QTimer(self)

        self.pool.setMaxThreadCount(1)
        self.timer.setInterval(40)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._start_preview)

    def _connect_dialog(self, signal: str, identifier: str) -> Dialog:
        pair = (signal, identifier)
        dialog = self.manager.get(self.identifier, signal, identifier)

        if self.connections.get(pair) is not dialog:
            dialog.preview.connect(self.preview)
            dialog.apply.connect(self.apply)
            dialog.cancel.connect(self.cancel)
            dialog.terminate.connect(self.cancel)
            dialog.destroyed.connect(
                partial(self._on_dialog_destroyed, dialog, pair)
            )

            self.connections[pair] = dialog

        return dialog

    def _emit_state(self) -> None:
        self._invalidate_preview()

        self.filters_changed.emit(self.state.filter)
        self.image_changed.emit(self.state.image)

    def _invalidate_preview(self) -> None:
        self.cancel_event.set()
        self.cancel_event = threading.Event()
        self.generation += 1
        self.requested = None
        self.timer.stop()

    def _on_dialog_destroyed(
        self,
        dialog: Dialog,
        pair: tuple[str, str],
        *_: object
    ) -> None:
        if self.connections.get(pair) is dialog:
            del self.connections[pair]

        if self.current is dialog:
            self.current = None

    def _on_preview_cancelled(self) -> None:
        self.running = False
        self.task = None

        self._schedule()

    def _on_preview_completed(
        self,
        generation: int,
        key: str,
        image: npt.NDArray[np.uint8]
    ) -> None:
        self.running = False
        self.task = None
        self.state.preview.put(key, image)

        if generation == self.generation:
            self.image_changed.emit(image)

        self._schedule()

    def _on_preview_failed(self, generation: int, message: str) -> None:
        self.running = False
        self.task = None

        if generation == self.generation:
            print(message, file=sys.stderr)

        self._schedule()

    def _remove_dialog(self, data: dict[str, Any]) -> None:
        signal = data.get('signal')
        fid = data.get('identifier')

        if not isinstance(signal, str) or not isinstance(fid, str):
            return

        self.connections.pop((signal, fid), None)

        if self.current is not None and self.current.identifier == fid:
            self.current = None

        self.manager.remove(self.identifier, signal, fid)

    def _schedule(self) -> None:
        if self.requested is None or self.timer.isActive():
            return

        self.timer.start()

    def _start_preview(self) -> None:
        if self.running or self.requested is None:
            return

        generation = self.generation
        data = self.requested
        key, items = self.state.preview_plan(data)
        self.requested = None

        image = self.state.preview.get(key)

        if image is not None:
            self.image_changed.emit(image)
            self._schedule()

            return

        self.running = True
        self.task = PreviewTask(
            self.cancel_event,
            generation,
            items,
            key,
            self.state.original
        )

        self.task.signals.cancelled.connect(self._on_preview_cancelled)
        self.task.signals.completed.connect(self._on_preview_completed)
        self.task.signals.failed.connect(self._on_preview_failed)
        self.pool.start(self.task)

    def apply(self, data: dict[str, Any]) -> None:
        self.state.add_filter(data)
        self._emit_state()

        identifier = data.get('identifier')
        index = len(self.state.filter) - 1

        for position, item in enumerate(self.state.filter):
            if item.identifier == identifier:
                index = position
                break

        self._remove_dialog(data)
        self.selection_changed.emit(index)

    def cancel(self, data: dict[str, Any]) -> None:
        self._remove_dialog(data)
        self._emit_state()

    def create_filter(self, signal: str) -> None:
        if self.current is not None:
            self.current.activateWindow()
            return

        dialog = self._connect_dialog(signal, str(uuid.uuid4()))

        self.current = dialog
        dialog.center()
        dialog.show()

    def delete(self, index: int) -> None:
        if index < 0 or index >= len(self.state.filter):
            return

        item = self.state.filter[index]

        self._remove_dialog(item.to_data())
        self.state.remove_filter(item.identifier)
        self._emit_state()

    def duplicate(self, index: int) -> None:
        if index < 0 or index >= len(self.state.filter):
            return

        source = self.state.filter[index]
        item = FilterItem(
            identifier=str(uuid.uuid4()),
            library=source.library,
            name=source.name,
            parameter=dict(source.parameter),
            signal=source.signal
        )

        self.state.add_filter(item.to_data())
        self._emit_state()
        self.selection_changed.emit(len(self.state.filter) - 1)

    def edit(self, item: FilterItem) -> None:
        for method in self.state.filter:
            if method.identifier == item.identifier:
                dialog = self._connect_dialog(item.signal, item.identifier)
                dialog.show()
                break

    def move_down(self, index: int) -> None:
        if index < 0 or index >= len(self.state.filter) - 1:
            return

        self.state.filter[index], self.state.filter[index + 1] = (
            self.state.filter[index + 1],
            self.state.filter[index]
        )

        self.state.apply_filter()
        self._emit_state()
        self.selection_changed.emit(index + 1)

    def move_up(self, index: int) -> None:
        if index <= 0 or index >= len(self.state.filter):
            return

        self.state.filter[index], self.state.filter[index - 1] = (
            self.state.filter[index - 1],
            self.state.filter[index]
        )

        self.state.apply_filter()
        self._emit_state()
        self.selection_changed.emit(index - 1)

    def preview(self, data: dict[str, Any]) -> None:
        self.generation += 1
        self.cancel_event.set()
        self.cancel_event = threading.Event()
        self.requested = data

        self._schedule()

    def refresh(self) -> None:
        self._emit_state()

    def reset(self) -> None:
        self._invalidate_preview()
        self.connections.clear()
        self.current = None
        self.manager.reset(self.identifier)

    def toggle_visibility(self, item: FilterItem) -> None:
        self.state.toggle_visibility(item.identifier)
        self._emit_state()
