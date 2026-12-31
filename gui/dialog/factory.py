from __future__ import annotations

from enum import Enum
from functools import partial
from gui.dialog.control import FloatSlider, OddSlider
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QLabel,
    QSlider,
    QSpinBox,
    QWidget
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class ControlType(Enum):
    CHECKBOX = 'checkbox'
    COMBOBOX = 'combobox'
    FLOAT_SLIDER = 'float_slider'
    LABEL = 'label'
    ODD_SLIDER = 'odd_slider'
    SLIDER = 'slider'
    SPINBOX = 'spinbox'


class ControlFactory:
    @staticmethod
    def create_control(
        parameter: dict[str, Any]
    ) -> QWidget:
        builders = {
            ControlType.CHECKBOX: ControlFactory.create_checkbox,
            ControlType.COMBOBOX: ControlFactory.create_combobox,
            ControlType.FLOAT_SLIDER: ControlFactory.create_float_slider,
            ControlType.LABEL: ControlFactory.create_label,
            ControlType.ODD_SLIDER: ControlFactory.create_odd_slider,
            ControlType.SLIDER: ControlFactory.create_slider,
            ControlType.SPINBOX: ControlFactory.create_spinbox
        }

        if parameter.get('control') not in builders:
            message = f'Unknown control type: {parameter.get("control")}'
            raise ValueError(message)

        builder = builders[parameter['control']]

        return builder(parameter)

    @staticmethod
    def create(
        parameter: dict[str, Any]
    ) -> list[Any]:
        assert len(parameter) > 0

        widget = []

        for metadata in parameter.values():
            control = ControlFactory.create_control(metadata)
            widget.append(control)

        return widget

    @staticmethod
    def create_checkbox(
        parameter: dict[str, Any]
    ) -> QCheckBox:
        assert len(parameter.get('text', '')) > 0

        checked = parameter.get('default', False)
        text = parameter.get('text')

        checkbox = QCheckBox(text)
        checkbox.setChecked(checked)

        function = parameter.get('callback')

        if function is not None:
            for name in function:
                callback = partial(name)
                checkbox.stateChanged.connect(callback)

        return checkbox

    @staticmethod
    def create_combobox(
        parameter: dict[str, Any]
    ) -> QComboBox:
        assert len(parameter.get('items', [])) > 0

        items = parameter.get('items', [])

        combobox = QComboBox()

        for label, item in items:
            combobox.addItem(label, item)

        function = parameter.get('callback')

        if function is not None:
            for name in function:
                callback = partial(name)
                combobox.currentIndexChanged.connect(callback)

        return combobox

    @staticmethod
    def create_float_slider(
        parameter: dict[str, Any]
    ) -> FloatSlider:
        assert parameter.get('minimum', 0.0) <= parameter.get('maximum', 1.0)

        minimum = parameter.get('minimum', 0.0)
        maximum = parameter.get('maximum', 1.0)
        current = parameter.get('current', 0.0)
        step = parameter.get('step', 0.01)

        slider = FloatSlider()
        slider.setSingleStep(step)
        slider.setMinimum(minimum)
        slider.setMaximum(maximum)
        slider.setValue(current)

        function = parameter.get('callback')

        if function is not None:
            for name in function:
                callback = partial(name)
                slider.float_changed.connect(callback)

        return slider

    @staticmethod
    def create_label(
        parameter: dict[str, Any]
    ) -> QLabel:
        assert len(parameter.get('text', '')) > 0

        text = parameter.get('text')
        current = parameter.get('current')

        label = QLabel(text)

        if current is None:
            label.setText(text)
        else:
            label.setText(f"{text}: {current}")

        return label

    @staticmethod
    def create_odd_slider(
        parameter: dict[str, Any]
    ) -> OddSlider:
        assert parameter.get('minimum', 1) <= parameter.get('maximum', 99)

        minimum = parameter.get('minimum', 1)
        maximum = parameter.get('maximum', 99)
        current = parameter.get('current', 1)

        slider = OddSlider()
        slider.setMinimum(minimum)
        slider.setMaximum(maximum)
        slider.setValue(current)

        function = parameter.get('callback')

        if function is not None:
            for name in function:
                callback = partial(name)
                slider.value_changed.connect(callback)

        return slider

    @staticmethod
    def create_slider(
        parameter: dict[str, Any]
    ) -> QSlider:
        assert parameter.get('minimum', 0) <= parameter.get('maximum', 10)

        minimum = parameter.get('minimum', 0)
        maximum = parameter.get('maximum', 10)
        current = parameter.get('current', 1)
        step = parameter.get('step', 1)

        slider = QSlider(Qt.Orientation.Horizontal)

        slider.setMinimum(minimum)
        slider.setMaximum(maximum)
        slider.setValue(current)
        slider.setSingleStep(step)

        function = parameter.get('callback')

        if function is not None:
            for name in function:
                callback = partial(name)
                slider.valueChanged.connect(callback)

        return slider

    @staticmethod
    def create_spinbox(
        parameter: dict[str, Any]
    ) -> QSpinBox:
        assert parameter.get('minimum', 0) <= parameter.get('maximum', 10)

        minimum = parameter.get('minimum', 0)
        maximum = parameter.get('maximum', 10)
        current = parameter.get('current', 1)
        step = parameter.get('step', 1)

        spinbox = QSpinBox()
        spinbox.setMinimum(minimum)
        spinbox.setMaximum(maximum)
        spinbox.setValue(current)
        spinbox.setSingleStep(step)

        function = parameter.get('callback')

        if function is not None:
            for name in function:
                callback = partial(name)
                spinbox.valueChanged.connect(callback)

        return spinbox
