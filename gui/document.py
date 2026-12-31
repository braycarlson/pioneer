from __future__ import annotations

import cv2
import numpy as np
import uuid

from filter.utility import as_uint8
from gui.filter_presenter import FilterPresenter
from gui.panel import FilterPanel
from gui.scroll import ScrollableWindow
from gui.state import ImageState
from matplotlib.figure import Figure
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QVBoxLayout,
    QWidget
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy.typing as npt

    from matplotlib.axes import Axes


class DocumentComponentFactory:
    def create_canvas(self) -> tuple[Axes, Figure]:
        fig = Figure()
        ax = fig.add_subplot(111, autoscale_on=True)

        return (ax, fig)

    def create_filter_panel(self) -> FilterPanel:
        return FilterPanel()

    def create_filter_presenter(
        self,
        identifier: str,
        state: ImageState
    ) -> FilterPresenter:
        assert len(identifier) > 0
        assert isinstance(state, ImageState)

        return FilterPresenter(identifier, state)

    def create_image_state(self, image: npt.NDArray[np.uint8]) -> ImageState:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        return ImageState(image)

    def create_scrollable_window(
        self,
        ax: Axes,
        fig: Figure,
        image: npt.NDArray[np.uint8]
    ) -> ScrollableWindow:
        assert ax.figure is fig
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        window = ScrollableWindow(fig, ax)
        window.update_image(image)
        return window


class Document(QWidget):
    artboard: ScrollableWindow
    ax: Axes
    fig: Figure
    identifier: str
    panel: FilterPanel
    presenter: FilterPresenter
    state: ImageState

    def __init__(self, factory: DocumentComponentFactory, path: str):
        assert isinstance(factory, DocumentComponentFactory)
        assert len(path) > 0

        super().__init__()

        self.factory = factory
        self.content_layout = QHBoxLayout(self)
        self.path = path

    def build(self) -> None:
        self.identifier = str(uuid.uuid4())

        image = cv2.imread(self.path, cv2.IMREAD_GRAYSCALE)

        if image is None:
            message = f'Could not read image: {self.path}'
            raise ValueError(message)

        image = as_uint8(image)

        self.ax, self.fig = self.factory.create_canvas()
        self.artboard = self.factory.create_scrollable_window(
            self.ax,
            self.fig,
            image
        )
        self.state = self.factory.create_image_state(image)
        self.panel = self.factory.create_filter_panel()
        self.presenter = self.factory.create_filter_presenter(
            self.identifier,
            self.state
        )

        self.panel.add_requested.connect(self.on_add_filter)
        self.panel.delete_requested.connect(self.on_delete_filter)
        self.panel.edit_requested.connect(self.presenter.edit)
        self.panel.move_down_requested.connect(self.on_move_down)
        self.panel.move_up_requested.connect(self.on_move_up)
        self.panel.visibility_requested.connect(
            self.presenter.toggle_visibility
        )

        self.presenter.filters_changed.connect(self.panel.set_filters)
        self.presenter.image_changed.connect(self.artboard.update_image)
        self.presenter.selection_changed.connect(self.panel.select_index)

        left = QVBoxLayout()
        right = QVBoxLayout()

        left.addWidget(self.artboard)
        right.addWidget(self.panel)

        self.content_layout.addLayout(left, 3)
        self.content_layout.addLayout(right, 1)

        self.presenter.refresh()

    @property
    def image(self) -> npt.NDArray[np.uint8]:
        return self.state.image

    def on_add_filter(self) -> None:
        self.presenter.duplicate(self.panel.selected_index())

    def on_delete_filter(self) -> None:
        self.presenter.delete(self.panel.selected_index())

    def on_move_down(self) -> None:
        self.presenter.move_down(self.panel.selected_index())

    def on_move_up(self) -> None:
        self.presenter.move_up(self.panel.selected_index())

    def open_filter(self, signal: str) -> None:
        assert len(signal) > 0

        self.presenter.create_filter(signal)

    def refresh(self) -> None:
        self.presenter.refresh()

    def reset(self) -> None:
        self.presenter.reset()
