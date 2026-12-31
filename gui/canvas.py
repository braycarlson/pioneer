from __future__ import annotations

import matplotlib.pyplot as plt

from PyQt6.QtWidgets import QSizePolicy
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure
    from matplotlib.image import AxesImage


class Canvas(FigureCanvasQTAgg):
    def __init__(self, figure: Figure, ax: Axes):
        assert ax.figure is figure

        super().__init__(figure)

        self.setSizePolicy(
            QSizePolicy.Policy.MinimumExpanding,
            QSizePolicy.Policy.Fixed
        )

        self.ax = ax
        self.callback: int | None = None
        self.figure = figure
        self.image: AxesImage | None = None

        self.figure.set_layout_engine('tight')

        self.figure.patch.set_facecolor('#222222')
        self.ax.patch.set_facecolor('#222222')

        self.ax.xaxis.label.set_color('white')
        self.ax.yaxis.label.set_color('white')

        self.ax.set_axis_off()

        self.draw()

        self.x_minimum = 0
        self.x_maximum = 0

    def cleanup(self) -> None:
        if self.callback is not None:
            self.figure.canvas.mpl_disconnect(self.callback)

        for text in self.ax.texts:
            text.remove()

        for patch in self.ax.patches:
            patch.remove()

        for line in self.ax.lines:
            line.remove()

        if self.image is not None:
            self.image.remove()

        plt.close(self.figure)
