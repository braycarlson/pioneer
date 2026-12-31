from __future__ import annotations

import math

from PyQt6.QtCore import pyqtBoundSignal, pyqtSignal, Qt
from PyQt6.QtWidgets import (
    QSlider,
    QVBoxLayout,
    QWidget
)


class FloatSlider(QWidget):
    float_changed = pyqtSignal(float)

    def __init__(self):
        super().__init__()

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.valueChanged.connect(self.on_value_changed)

        layout = QVBoxLayout()
        layout.addWidget(self.slider)
        self.setLayout(layout)

        self._minimum = 0.0
        self._maximum = 1.0
        self._step = 0.01

        self.update_range()

    @property
    def valueChanged(self) -> pyqtBoundSignal:
        return self.slider.valueChanged

    def on_value_changed(self, value: float) -> None:
        assert 0 <= value <= self.slider.maximum()

        float_value = self._minimum + (value * self._step)
        self.float_changed.emit(float_value)

    def setMinimum(self, value: float) -> None:
        assert math.isfinite(value)

        self._minimum = value
        self.update_range()

    def setMaximum(self, value: float) -> None:
        assert value >= self._minimum

        self._maximum = value
        self.update_range()

    def setSingleStep(self, value: float) -> None:
        assert value > 0

        self._step = value
        self.update_range()

    def setValue(self, value: float) -> None:
        assert math.isfinite(value)

        internal = int((value - self._minimum) / self._step)
        self.slider.setValue(internal)

    def value(self) -> float:
        value = self._minimum + (self.slider.value() * self._step)
        assert value >= self._minimum

        return value

    def update_range(self) -> None:
        maximum = int((self._maximum - self._minimum) / self._step)

        self.slider.setRange(0, maximum)
        self.slider.setSingleStep(1)


class OddSlider(QWidget):
    value_changed = pyqtSignal(int)

    def __init__(self):
        super().__init__()

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.valueChanged.connect(self.on_value_changed)

        layout = QVBoxLayout()
        layout.addWidget(self.slider)
        self.setLayout(layout)

        self._minimum = 1
        self._maximum = 99

        self.update_range()

    def on_value_changed(self, value: int) -> None:
        assert value > 0

        if value % 2 == 0:
            self.slider.blockSignals(True)

            value = (
                value + 1
                if value < self._maximum
                else value - 1
            )

            self.slider.setValue(value)
            self.slider.blockSignals(False)

        self.value_changed.emit(value)

    def setMinimum(self, value: int) -> None:
        assert value > 0

        if value % 2 == 0:
            value = value + 1

        self._minimum = value
        self.update_range()

    def setMaximum(self, value: int) -> None:
        assert value >= self._minimum

        if value % 2 == 0:
            value = value - 1

        self._maximum = value
        self.update_range()

    def setValue(self, value: int) -> None:
        assert value > 0

        if value % 2 == 0:
            value = value + 1

        self.slider.setValue(value)

    def value(self) -> int:
        return self.slider.value()

    def update_range(self) -> None:
        minimum = (
            self._minimum + 1
            if self._minimum % 2 == 0
            else self._minimum
        )

        maximum = (
            self._maximum - 1
            if self._maximum % 2 == 0
            else self._maximum
        )

        self.slider.setRange(minimum, maximum)
        self.slider.setSingleStep(2)
