import time

import numpy as np
import pytest
from matplotlib.figure import Figure
from PIL import Image
from PyQt6.QtCore import QEvent
from PyQt6.QtWidgets import QFileDialog, QMenu, QWidget
from types import SimpleNamespace

from constant import COLOR
from filter.factory import FilterFactory
from filter.utility import as_uint8
from gui.dialog.control import FloatSlider
from gui.dialog.factory import ControlFactory
from gui.dialog.manager import DialogManager
from gui.dialog.opencv.superpixel_segmentation import (
    OpenCVSuperpixelSegmentation
)
from gui.dialog.pillow.enhance import PILBrightness
from gui.document import Document, DocumentComponentFactory
from gui.menu.composite import CompositeMenu
from gui.menu.opencv import OpenCVMenu
from gui.menu.pillow import PILMenu
from gui.menu.scikit import ScikitMenu
from gui.filter_presenter import FilterPresenter
from gui.panel import FilterPanel, FilterWidget
from gui.preferences import Preferences
from gui.scroll import ScrollableWindow
from gui.state import ImageState
from gui.tab import TabWidget
from gui.window import Window


class MenuRecorder(QWidget):
    def __init__(self):
        super().__init__()

        self.signals = []
        self.on_preview = self.signals.append


def collect_actions(menu: QMenu):
    assert len(menu.actions()) > 0

    actions = []

    for action in menu.actions():
        submenu = action.menu()

        if submenu is None:
            actions.append(action)
        else:
            actions.extend(submenu.actions())

    return [action for action in actions if not action.isSeparator()]


@pytest.mark.parametrize(
    ('menu_class', 'library'),
    [
        (CompositeMenu, 'composite'),
        (OpenCVMenu, 'opencv'),
        (PILMenu, 'pil'),
        (ScikitMenu, 'scikit')
    ]
)
def test_menu_signals_exist_in_manager_and_factory(qapp, menu_class, library):
    assert issubclass(menu_class, QMenu)
    assert library in FilterFactory._mapping

    recorder = MenuRecorder()
    menu = menu_class(recorder)
    actions = collect_actions(menu)

    for action in actions:
        action.trigger()

    expected = {
        f'{library}_{name}'
        for name in FilterFactory._mapping[library]
    }

    assert set(recorder.signals) == expected
    assert len(recorder.signals) == len(set(recorder.signals))

    for signal in recorder.signals:
        assert signal in DialogManager._mapping

    menu.deleteLater()
    recorder.deleteLater()


def test_menu_rejects_parent_without_preview(qapp):
    parent = QWidget()
    failure = 'QWidget must have an on_preview method'

    with pytest.raises(TypeError, check=lambda error: str(error) == failure):
        PILMenu(parent)

    parent.deleteLater()


@pytest.mark.parametrize('signal', sorted(DialogManager._mapping))
def test_dialog_round_trip(qapp, signal):
    assert signal.partition('_')[0] in FilterFactory._mapping

    dialog = DialogManager._mapping[signal]('filter-id')
    data = dialog.send()

    assert data['identifier'] == 'filter-id'
    assert data['signal'] == signal
    assert data['library'] in FilterFactory._mapping
    assert data['name'] in FilterFactory._mapping[data['library']]

    dialog.deleteLater()


@pytest.mark.parametrize('signal', sorted(DialogManager._mapping))
def test_dialog_defaults_apply(qapp, signal):
    assert signal.partition('_')[0] in FilterFactory._mapping

    dialog = DialogManager._mapping[signal]('filter-id')
    data = dialog.send()

    image = np.zeros((64, 64), dtype=np.uint8)
    image[16:48, 16:48] = 200

    result = as_uint8(FilterFactory.create_filter(data).apply(image))

    assert result.dtype == np.uint8
    assert result.ndim in (2, 3)
    assert result.shape[:2] == image.shape

    dialog.deleteLater()


def test_manager_reuses_and_removes_dialogs(qapp):
    manager = DialogManager()
    manager.reset('tab-test')

    first = manager.get('tab-test', 'pil_brightness', 'filter-1')
    second = manager.get('tab-test', 'pil_brightness', 'filter-1')

    assert first is second

    manager.remove('tab-test', 'pil_brightness', 'filter-1')
    third = manager.get('tab-test', 'pil_brightness', 'filter-1')

    assert third is not first

    manager.reset('tab-test')


def test_manager_remove_deletes_dialog(qapp):
    manager = DialogManager()
    manager.reset('tab-delete')

    dialog = manager.get('tab-delete', 'pil_brightness', 'filter-1')
    manager.remove('tab-delete', 'pil_brightness', 'filter-1')

    qapp.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    with pytest.raises(RuntimeError):
        dialog.show()


def test_panel_edit_wires_preview_and_apply(qapp):
    image = np.zeros((32, 32), dtype=np.uint8)
    image[8:24, 8:24] = 200

    state = ImageState(image)
    state.add_filter({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 1.0},
        'signal': 'pil_brightness'
    })

    artboard = DummyArtboard()

    panel = FilterPanel()
    presenter = FilterPresenter('tab-panel', state)

    panel.edit_requested.connect(presenter.edit)
    presenter.filters_changed.connect(panel.set_filters)
    presenter.image_changed.connect(artboard.update_image)
    presenter.selection_changed.connect(panel.select_index)
    presenter.refresh()

    panel.edit_requested.emit(state.filter[0])

    dialog = presenter.manager.get('tab-panel', 'pil_brightness', 'filter-1')

    preview = dialog.send()
    preview['parameter'] = {'factor': 0.5}
    dialog.preview.emit(preview)

    deadline = time.monotonic() + 5.0

    while time.monotonic() < deadline:
        if artboard.images:
            break

        qapp.processEvents()
        time.sleep(0.01)

    assert artboard.images

    applied = dialog.send()
    applied['parameter'] = {'factor': 1.5}
    dialog.apply.emit(applied)

    assert state.filter[0].parameter == {'factor': 1.5}
    assert panel.selected_index() == 0
    assert presenter.manager.get(
        'tab-panel',
        'pil_brightness',
        'filter-1'
    ) is not dialog

    presenter.deleteLater()
    panel.deleteLater()


class DummyArtboard:
    def __init__(self):
        self.images = []
        self.update_image = self.images.append


def test_panel_add_duplicates_selected_filter(qapp):
    image = np.zeros((32, 32), dtype=np.uint8)

    state = ImageState(image)
    state.add_filter({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 1.0},
        'signal': 'pil_brightness'
    })

    panel = FilterPanel()
    presenter = FilterPresenter('tab-panel', state)

    panel.add_requested.connect(
        lambda: presenter.duplicate(panel.selected_index())
    )
    presenter.filters_changed.connect(panel.set_filters)
    presenter.selection_changed.connect(panel.select_index)
    presenter.refresh()

    panel.select_index(0)
    panel.add_requested.emit()

    assert len(state.filter) == 2
    assert state.filter[0].identifier != state.filter[1].identifier
    assert state.filter[0].parameter == state.filter[1].parameter
    assert state.filter[0].signal == state.filter[1].signal
    assert panel.selected_index() == 1

    presenter.deleteLater()
    panel.deleteLater()


def test_panel_move_down_without_selection_does_nothing(qapp):
    image = np.zeros((32, 32), dtype=np.uint8)

    state = ImageState(image)
    state.add_filter({
        'identifier': 'filter-1',
        'library': 'pil',
        'name': 'brightness',
        'parameter': {'factor': 1.0},
        'signal': 'pil_brightness'
    })
    state.add_filter({
        'identifier': 'filter-2',
        'library': 'pil',
        'name': 'contrast',
        'parameter': {'factor': 1.0},
        'signal': 'pil_contrast'
    })

    panel = FilterPanel()
    presenter = FilterPresenter('tab-panel', state)

    panel.move_down_requested.connect(
        lambda: presenter.move_down(panel.selected_index())
    )
    presenter.filters_changed.connect(panel.set_filters)
    presenter.selection_changed.connect(panel.select_index)
    presenter.refresh()

    panel.select_index(-1)
    panel.move_down_requested.emit()

    assert [item.identifier for item in state.filter] == ['filter-1', 'filter-2']

    presenter.deleteLater()
    panel.deleteLater()


def test_preferences_saves_paths(qapp):
    preferences = Preferences('/data/images', '/data/settings')
    results = []

    preferences.saved.connect(results.append)
    preferences.on_save()

    assert results == [
        {'dataset': '/data/images', 'settings': '/data/settings'}
    ]


def test_preferences_browse_updates_fields(qapp, monkeypatch):
    preferences = Preferences()

    monkeypatch.setattr(
        QFileDialog,
        'getExistingDirectory',
        lambda *args, **kwargs: '/browsed/path'
    )

    preferences.on_dbrowse()
    preferences.on_sbrowse()

    assert preferences.dataset.text() == '/browsed/path'
    assert preferences.settings.text() == '/browsed/path'


def test_window_save_writes_png(qapp, tmp_path, monkeypatch):
    image = np.zeros((32, 32), dtype=np.uint8)
    image[8:24, 8:24] = 200

    window = Window()
    document = SimpleNamespace(image=image)
    monkeypatch.setattr(
        window,
        'tab',
        SimpleNamespace(document=document)
    )

    target = tmp_path / 'result'
    monkeypatch.setattr(
        QFileDialog,
        'getSaveFileName',
        lambda *args, **kwargs: (str(target), 'PNG (*.png)')
    )

    window.on_click_save()

    output = target.with_suffix('.png')
    saved = np.asarray(Image.open(output))

    assert output.exists()
    assert np.array_equal(saved, image)

    window.deleteLater()


def test_window_save_without_tab_does_nothing(qapp, monkeypatch):
    window = Window()
    monkeypatch.setattr(window, 'tab', SimpleNamespace(document=None))

    monkeypatch.setattr(
        QFileDialog,
        'getSaveFileName',
        lambda *args, **kwargs: pytest.fail('save dialog should not open')
    )

    window.on_click_save()

    window.deleteLater()


def test_window_persists_preferences(qapp, monkeypatch):
    window = Window()
    settings = FakeSettings()
    monkeypatch.setattr(window, 'settings', settings)

    window.on_save_preferences({
        'dataset': '/data/images',
        'settings': '/data/settings'
    })

    assert settings.values == {
        'dataset': '/data/images',
        'settings': '/data/settings'
    }
    assert settings.synced

    window.deleteLater()


def test_window_settings_dialog_uses_stored_paths(qapp, monkeypatch):
    window = Window()
    monkeypatch.setattr(window, 'settings', FakeSettings())

    window.on_click_settings()

    assert isinstance(window.preferences, Preferences)
    assert window.preferences.dataset.text() == '/data/images'
    assert window.preferences.settings.text() == '/data/settings'

    window.preferences.close()
    window.deleteLater()


class FakeSettings:
    def __init__(self):
        self.synced = False
        self.values = {
            'dataset': '/data/images',
            'settings': '/data/settings'
        }

    def setValue(self, key, value) -> None:
        assert key in self.values
        assert isinstance(value, str)

        self.values[key] = value

    def sync(self) -> None:
        self.synced = True

    def value(self, key, default='', kind=None):
        assert key in self.values
        assert default == ''
        assert kind is str

        return self.values.get(key, default)


def test_manager_rejects_unknown_signal(qapp):
    manager = DialogManager()

    with pytest.raises(ValueError, match='Unknown dialog signal'):
        manager.create('tab-test', 'unknown_signal', 'filter-1')


def test_dialog_cancel_emits_cancel_only(qapp):
    dialog = PILBrightness('filter-1')
    events = []

    dialog.cancel.connect(lambda data: events.append(('cancel', data['signal'])))
    dialog.terminate.connect(lambda data: events.append(('terminate', data['signal'])))
    dialog.apply.connect(lambda data: events.append(('apply', data['signal'])))

    dialog.on_cancel()

    assert events == [('cancel', 'pil_brightness')]


def test_dialog_apply_emits_apply_only(qapp):
    dialog = PILBrightness('filter-1')
    events = []

    dialog.cancel.connect(lambda data: events.append(('cancel', data['signal'])))
    dialog.terminate.connect(lambda data: events.append(('terminate', data['signal'])))
    dialog.apply.connect(lambda data: events.append(('apply', data['signal'])))

    dialog.on_apply()

    assert events == [('apply', 'pil_brightness')]


def test_dialog_close_emits_terminate(qapp):
    dialog = PILBrightness('filter-1')
    events = []

    dialog.terminate.connect(lambda data: events.append(('terminate', data['signal'])))

    dialog.close()

    assert events == [('terminate', 'pil_brightness')]


def test_float_slider_handles_nonzero_minimum(qapp):
    slider = FloatSlider()
    slider.setMinimum(0.1)
    slider.setMaximum(2.0)
    slider.setSingleStep(0.01)
    slider.setValue(0.55)

    assert slider.value() == pytest.approx(0.55)


def test_float_slider_clamps_to_range(qapp):
    slider = FloatSlider()
    slider.setMinimum(0.1)
    slider.setMaximum(2.0)
    slider.setSingleStep(0.01)
    slider.setValue(5.0)

    assert slider.value() == pytest.approx(2.0)


def test_window_constructs(qapp):
    window = Window()

    assert window.menu.pil is not None
    assert window.menu.opencv is not None
    assert window.menu.scikit is not None
    assert window.menu.composite is not None
    assert COLOR[0] == (0, 0, 0)

    window.deleteLater()


def test_scikit_contour_renders_input_shape():
    image = np.zeros((32, 32), dtype=np.uint8)
    image[8:24, 8:24] = 255
    data = {'library': 'scikit', 'name': 'contour', 'parameter': {}}

    result = FilterFactory.create_filter(data).apply(image)

    assert result.shape == (32, 32, 3)


def test_scrollable_window_has_finite_maximum(qapp):
    figure = Figure()
    axes = figure.add_subplot(111)
    window = ScrollableWindow(figure, axes)

    window.update_image(np.zeros((16, 32), dtype=np.uint8))

    assert window.canvas.x_minimum == 0
    assert window.canvas.x_maximum == 32
    assert np.isfinite(window.maximum)

    window.deleteLater()


def test_document_factory_builds_scrollable_window(qapp):
    factory = DocumentComponentFactory()
    axes, figure = factory.create_canvas()

    window = factory.create_scrollable_window(
        axes,
        figure,
        np.zeros((16, 32), dtype=np.uint8)
    )

    assert window.canvas.x_maximum == 32

    window.deleteLater()


def test_document_wires_panel_presenter_and_state(qapp, tmp_path):
    image = np.zeros((16, 16), dtype=np.uint8)
    image[4:12, 4:12] = 200
    path = tmp_path.joinpath('document.png')
    Image.fromarray(image).save(path)

    document = Document(DocumentComponentFactory(), str(path))
    document.build()

    assert document.panel.list_widget.count() == 0
    assert np.array_equal(document.image, image)

    document.open_filter('pil_brightness')

    dialog = document.presenter.current

    assert dialog is not None

    identifier = dialog.identifier

    data = dialog.send()
    data['parameter'] = {'factor': 1.5}
    dialog.apply.emit(data)

    assert document.panel.list_widget.count() == 1
    assert document.panel.selected_index() == 0
    assert document.state.filter[0].identifier == identifier
    assert not np.array_equal(document.image, image)

    widget = document.panel.list_widget.itemWidget(
        document.panel.list_widget.item(0)
    )

    assert isinstance(widget, FilterWidget)

    widget.visibility_button.click()

    assert not document.state.filter[0].is_visible
    assert np.array_equal(document.image, image)

    document.panel.select_index(0)
    document.panel.add_requested.emit()

    assert document.panel.list_widget.count() == 2
    assert document.panel.selected_index() == 1

    document.panel.move_up_requested.emit()

    assert document.panel.selected_index() == 0
    assert document.state.filter[0].identifier != identifier

    document.panel.delete_requested.emit()

    assert document.panel.list_widget.count() == 1

    document.deleteLater()


def test_tab_switch_resets_previous_dialogs(qapp, tmp_path):
    tab = TabWidget()
    documents = []

    for index in range(2):
        image = np.full((8, 8), index * 40, dtype=np.uint8)
        path = tmp_path.joinpath(f'image-{index}.png')
        Image.fromarray(image).save(path)

        document = Document(DocumentComponentFactory(), str(path))
        document.build()
        documents.append(document)

        tab.build(document)

    first = documents[0]

    tab.setCurrentIndex(0)
    first.open_filter('pil_brightness')

    assert first.presenter.current is not None

    identifier = first.identifier

    tab.setCurrentIndex(1)

    assert first.presenter.current is None
    assert first.presenter.manager.reference.get(identifier, {}) == {}

    tab.deleteLater()


def test_window_routes_menu_filter_requests(qapp, tmp_path, monkeypatch):
    image = np.zeros((16, 16), dtype=np.uint8)
    path = tmp_path.joinpath('menu.png')
    Image.fromarray(image).save(path)

    monkeypatch.setattr(
        QFileDialog,
        'getOpenFileName',
        lambda *args, **kwargs: (str(path), '')
    )

    window = Window()

    window.menu.filter_requested.emit('pil_brightness')

    assert window.tab.document is None

    window.on_click_load()

    document = window.tab.document

    assert document is not None

    window.menu.filter_requested.emit('pil_brightness')

    dialog = document.presenter.current

    assert dialog is not None

    window.menu.filter_requested.emit('pil_brightness')

    assert document.presenter.current is dialog

    dialog.on_cancel()

    assert document.presenter.current is None

    window.close()


def test_float_slider_factory_respects_step(qapp):
    widget = ControlFactory.create_float_slider({
        'minimum': 0.1,
        'maximum': 2.0,
        'current': 0.55,
        'step': 0.05
    })

    assert isinstance(widget, FloatSlider)
    assert widget.value() == pytest.approx(0.55)

    widget.deleteLater()


def test_superpixel_dialog_sends_region_size(qapp):
    dialog = OpenCVSuperpixelSegmentation('filter-1')
    data = dialog.send()

    assert data['parameter'] == {'region_size': 20, 'compactness': 10}

    dialog.deleteLater()


def test_document_rejects_unreadable_image(qapp, tmp_path):
    path = tmp_path.joinpath('missing.png')
    document = Document(DocumentComponentFactory(), str(path))

    with pytest.raises(ValueError, match='Could not read image'):
        document.build()

    document.deleteLater()


def test_window_loads_image_into_tab(qapp, tmp_path, monkeypatch):
    image = np.zeros((16, 32), dtype=np.uint8)
    image[4:12, 8:24] = 255
    path = tmp_path.joinpath('image.png')
    Image.fromarray(image).save(path)

    monkeypatch.setattr(
        QFileDialog,
        'getOpenFileName',
        lambda *args, **kwargs: (str(path), '')
    )

    window = Window()
    window.on_click_load()

    assert window.tab.count() == 1

    document = window.tab.document

    assert document is not None
    assert document.state.original.shape == image.shape
    assert np.array_equal(document.state.original, image)

    window.close()
