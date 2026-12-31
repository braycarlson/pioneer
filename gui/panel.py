from __future__ import annotations

from constant import ACTION
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPaintEvent
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gui.filter import FilterItem


class FilterWidget(QWidget):
    visibility_changed = pyqtSignal(object)
    parameter_changed = pyqtSignal(object)

    def __init__(self, item: FilterItem):
        assert len(item.name) > 0

        super().__init__()

        self.item = item

        self.content_layout = QHBoxLayout(self)
        self._create_buttons()

    def _create_buttons(self) -> None:
        path = ACTION.joinpath('visibility_on.png').as_posix()
        icon = QIcon(path)

        self.visibility_button = QPushButton()
        self.visibility_button.setIcon(icon)
        self.visibility_button.clicked.connect(self._on_toggle_visibility)
        self.visibility_button.setFlat(True)
        self.visibility_button.setFixedWidth(20)

        self._update_visibility_icon()

        path = ACTION.joinpath('edit.png').as_posix()
        icon = QIcon(path)

        self.edit_button = QPushButton()
        self.edit_button.setIcon(icon)
        self.edit_button.clicked.connect(self._on_edit_filter)
        self.edit_button.setFlat(True)
        self.edit_button.setFixedWidth(20)

        self.label = QLabel(self.item.display)

        self.content_layout.addWidget(self.visibility_button)
        self.content_layout.addWidget(self.edit_button)
        self.content_layout.addWidget(self.label)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.content_layout.setSpacing(10)

    def _on_edit_filter(self) -> None:
        self.parameter_changed.emit(self.item)

    def _on_toggle_visibility(self) -> None:
        self._update_visibility_icon()
        self.visibility_changed.emit(self.item)

    def _update_visibility_icon(self) -> None:
        if self.item.is_visible:
            path = ACTION.joinpath('visibility_on.png').as_posix()
        else:
            path = ACTION.joinpath('visibility_off.png').as_posix()

        icon = QIcon(path)
        self.visibility_button.setIcon(icon)


class FilterListWidget(QListWidget):
    edit_requested = pyqtSignal(object)
    visibility_requested = pyqtSignal(object)

    def __init__(self):
        super().__init__()

        self.filters: list[FilterItem] = []

        self.setDragDropMode(QListWidget.DragDropMode.InternalMove)

    def _add_filter_widget(self, item: FilterItem) -> None:
        assert self.filters[self.count()] is item

        row = QListWidgetItem(self)

        widget = FilterWidget(item)
        widget.parameter_changed.connect(self.edit_requested.emit)
        widget.visibility_changed.connect(self.visibility_requested.emit)

        self.setItemWidget(row, widget)
        row.setSizeHint(widget.sizeHint())

    def paintEvent(self, e: QPaintEvent | None) -> None:
        if e is None:
            message = 'Paint event is unavailable'
            raise RuntimeError(message)

        super().paintEvent(e)

        viewport = self.viewport()
        painter = QPainter(viewport)

        count = self.count()

        for index in range(0, count, 2):
            item = self.item(index)

            if item is None:
                continue

            if item.isSelected():
                continue

            rectangle = self.visualItemRect(item)

            color = QColor(68, 68, 68)
            painter.fillRect(rectangle, color)

        painter.end()

    def selected_index(self) -> int:
        return self.currentRow()

    def selected_item(self) -> FilterItem | None:
        index = self.currentRow()

        if not 0 <= index < len(self.filters):
            return None

        return self.filters[index]

    def select_index(self, index: int) -> None:
        assert -1 <= index < self.count()

        self.setCurrentRow(index)

    def set_filters(self, items: list[FilterItem]) -> None:
        assert isinstance(items, list)

        self.clear()

        self.filters = list(items)

        for item in self.filters:
            self._add_filter_widget(item)


class FilterPanel(QWidget):
    add_requested = pyqtSignal()
    delete_requested = pyqtSignal()
    edit_requested = pyqtSignal(object)
    move_down_requested = pyqtSignal()
    move_up_requested = pyqtSignal()
    visibility_requested = pyqtSignal(object)

    def __init__(self):
        super().__init__()

        self.content_layout = QVBoxLayout(self)
        self.list_widget = FilterListWidget()
        self.button_group = self._create_button_group()

        self.content_layout.addWidget(self.list_widget, 1)
        self.content_layout.addWidget(self.button_group)

        self.list_widget.edit_requested.connect(self.edit_requested.emit)
        self.list_widget.visibility_requested.connect(
            self.visibility_requested.emit
        )

    def _create_button_group(self) -> QWidget:
        group = QWidget()
        layout = QHBoxLayout()

        path = ACTION.joinpath('add.png').as_posix()
        icon = QIcon(path)
        add = QPushButton(icon, '')

        path = ACTION.joinpath('arrow_up.png').as_posix()
        icon = QIcon(path)
        up = QPushButton(icon, '')

        path = ACTION.joinpath('arrow_down.png').as_posix()
        icon = QIcon(path)
        down = QPushButton(icon, '')

        path = ACTION.joinpath('delete.png').as_posix()
        icon = QIcon(path)
        delete = QPushButton(icon, '')

        add.clicked.connect(self._on_add)
        up.clicked.connect(self._on_move_up)
        down.clicked.connect(self._on_move_down)
        delete.clicked.connect(self._on_delete)

        layout.addWidget(add)
        layout.addWidget(up)
        layout.addWidget(down)
        layout.addWidget(delete)

        group.setLayout(layout)
        return group

    def _on_add(self) -> None:
        self.add_requested.emit()

    def _on_delete(self) -> None:
        self.delete_requested.emit()

    def _on_move_down(self) -> None:
        self.move_down_requested.emit()

    def _on_move_up(self) -> None:
        self.move_up_requested.emit()

    def selected_index(self) -> int:
        return self.list_widget.selected_index()

    def selected_item(self) -> FilterItem | None:
        return self.list_widget.selected_item()

    def select_index(self, index: int) -> None:
        count = self.list_widget.count()
        assert -1 <= index < count

        self.list_widget.select_index(index)

    def set_filters(self, items: list[FilterItem]) -> None:
        assert isinstance(items, list)

        self.list_widget.set_filters(items)
