from __future__ import annotations

import numpy as np

from gui.canvas import Canvas
from matplotlib.backend_bases import MouseButton
from PyQt6.QtGui import QResizeEvent
from PyQt6.QtWidgets import (
    QScrollArea,
    QScrollBar,
    QVBoxLayout,
    QWidget
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy.typing as npt

    from matplotlib.axes import Axes
    from matplotlib.backend_bases import MouseEvent
    from matplotlib.figure import Figure


class ScrollArea(QScrollArea):
    def __init__(self, window: ScrollableWindow):
        assert isinstance(window, ScrollableWindow)

        super().__init__(window)

        self.owner = window

    def resizeEvent(self, a0: QResizeEvent | None) -> None:
        if a0 is None:
            message = 'Resize event is unavailable'
            raise RuntimeError(message)

        super().resizeEvent(a0)
        self.owner.on_resize(a0)


class ScrollableWindow(QWidget):
    def __init__(self, fig: Figure, ax: Axes):
        assert ax.figure is fig

        super().__init__()

        self.minimum = 1.0
        self.press: tuple[float, float] | None = None
        self.cursor_x: float | None = None
        self.zoom = 1.0

        self.canvas = Canvas(fig, ax)
        self.canvas.mpl_connect('scroll_event', self.on_scroll)
        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)

        self.scroll_area = ScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.canvas)

        self.content_layout = QVBoxLayout(self)
        self.content_layout.addWidget(self.scroll_area)
        self.setLayout(self.content_layout)

        self.setFixedWidth(1280)

    @property
    def maximum(self) -> float:
        length = self.canvas.x_maximum - self.canvas.x_minimum
        width = self.canvas.width()

        if length == 0:
            return float('inf')

        maximum = width / length

        restriction = 2 ** 16
        image = restriction / width
        return min(maximum, image)

    def horizontal_bar(self) -> QScrollBar:
        bar = self.scroll_area.horizontalScrollBar()

        if bar is None:
            message = 'Horizontal scroll bar is unavailable'
            raise RuntimeError(message)

        return bar

    def vertical_bar(self) -> QScrollBar:
        bar = self.scroll_area.verticalScrollBar()

        if bar is None:
            message = 'Vertical scroll bar is unavailable'
            raise RuntimeError(message)

        return bar

    def viewport_widget(self) -> QWidget:
        viewport = self.scroll_area.viewport()

        if viewport is None:
            message = 'Viewport is unavailable'
            raise RuntimeError(message)

        return viewport

    def on_motion(self, event: MouseEvent) -> None:
        assert event.canvas is self.canvas

        if self.press is not None:
            x, _ = self.press

            if self.cursor_x is None:
                self.cursor_x = event.x
            else:
                dx = event.x - x
                self.cursor_x = event.x

                scroll = self.horizontal_bar().value()

                factor = 0.5
                scroll = scroll - int(dx * factor)

                self.horizontal_bar().setValue(scroll)

    def on_press(self, event: MouseEvent) -> None:
        assert event.canvas is self.canvas

        if event.button == MouseButton.RIGHT:
            self.press = event.x, event.y

    def on_release(self, event: MouseEvent) -> None:
        assert event.canvas is self.canvas

        if event.button == MouseButton.RIGHT:
            self.press = None

    def on_resize(self, event: QResizeEvent) -> None:
        assert event.size().isValid()

        viewport = self.viewport_widget().size()
        scroll = event.size().width()

        width = int(scroll * self.zoom)
        height = int(viewport.height() * (width / viewport.width()))

        self.canvas.setFixedWidth(width)
        self.canvas.setFixedHeight(height)

    def on_scroll(self, event: MouseEvent) -> None:
        assert event.button in ('up', 'down')

        if event.button == 'up':
            if self.zoom >= self.maximum:
                return

            self.zoom = min(self.zoom * 1.50, self.maximum)

        if event.button == 'down':
            if self.zoom <= self.minimum:
                return

            self.zoom = max(self.zoom * 0.50, self.minimum)

        size = self.viewport_widget().size()
        resize = QResizeEvent(size, size)

        # Calculate the center of the current viewport
        center_x = self.viewport_widget().width() / 2
        center_y = self.viewport_widget().height() / 2

        # Apply zoom and redraw
        self.on_resize(resize)
        self.canvas.draw_idle()

        # Calculate new scroll positions based on the center
        sx = int(center_x * self.zoom - center_x)
        sy = int(center_y * self.zoom - center_y)

        # Ensure the scroll positions are within the allowed range
        sx = min(max(0, sx), self.horizontal_bar().maximum())
        sy = min(max(0, sy), self.vertical_bar().maximum())

        # Update the scroll positions
        self.horizontal_bar().setValue(sx)
        self.vertical_bar().setValue(sy)

    def update_image(self, image: npt.NDArray[np.uint8]) -> None:
        assert image.dtype == np.uint8
        assert 2 <= image.ndim <= 3
        assert image.size > 0

        if self.canvas.image is None:
            self.canvas.image = self.canvas.ax.matshow(
                image,
                aspect='auto',
                cmap='gray',
                interpolation=None,
                origin='upper'
            )

            self.canvas.ax.set_axis_off()
        else:
            self.canvas.image.set_data(image)

        self.canvas.x_minimum = 0
        self.canvas.x_maximum = image.shape[1]
        self.canvas.draw_idle()
