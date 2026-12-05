"""Hardware-free Qt layout regression tests; no device reports are sent."""
import os

import pytest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QLineEdit, QPushButton, QAbstractSpinBox

from hid_ctrl import config
from hid_ctrl.app import create_application
from hid_ctrl.backends.hid_backend import HIDBackend
from hid_ctrl.ui.main_window import MainWindow


@pytest.fixture(scope='module')
def app():
    return QApplication.instance() or create_application([])


@pytest.fixture
def window(app, monkeypatch, tmp_path):
    monkeypatch.setattr(config, 'APP_DIR', tmp_path)
    monkeypatch.setattr(config, 'PROFILE_FILE', tmp_path / 'device_profiles.json')
    monkeypatch.setattr(config, 'LEGACY_PROFILE_FILE', tmp_path / 'legacy.json')
    monkeypatch.setattr(HIDBackend, 'enumerate_devices', staticmethod(lambda: []))
    w = MainWindow()
    w.show()
    app.processEvents()
    yield w
    w.close()
    app.processEvents()


def test_no_device_controls(window):
    assert window.windowTitle() == 'HID-CTRL'
    assert window.refresh_button.isEnabled()
    assert not window.connect_button.isEnabled()
    assert not window.close_button.isEnabled()
    assert not window.start_cycle_button.isEnabled()
    assert window.log_view.isReadOnly()
    assert window.log_view.minimumHeight() >= 280


def test_responsive_geometry(window, app):
    # Exercise both resize directions and all layout breakpoints.
    for width, height, columns in [(1440, 1000, 3), (900, 650, 2), (600, 500, 1), (320, 300, 1), (1440, 1000, 3)]:
        window.resize(width, height)
        for _ in range(4):
            app.processEvents()
        assert window._layout_mode == columns
        panels = window.panels
        for i, panel in enumerate(panels):
            for other in panels[i+1:]:
                assert not panel.geometry().intersects(other.geometry())
            controls = []
            # Check top-level form controls, excluding internal editor widgets.
            for cls in (QCheckBox, QComboBox, QLineEdit, QPushButton, QAbstractSpinBox):
                for control in panel.findChildren(cls):
                    if control.parentWidget() is panel:
                        controls.append(control)
            rects = []
            for control in controls:
                r = control.geometry()
                assert r.width() > 0 and r.height() > 0
                assert panel.rect().contains(r), (width, control.objectName(), r, panel.rect())
                assert all(not r.intersects(previous) for previous in rects), (width, r, rects)
                rects.append(r)
        assert window.scroll.widget().width() <= window.scroll.viewport().width() + 1
        assert window.log_view.height() >= 280


def test_long_device_name(window, app, monkeypatch):
    device = {'path': b'layout-test', 'vendor_id': 1, 'product_id': 2,
              'manufacturer_string': '厂商' * 40, 'product_string': '很长的设备名称' * 30,
              'usage_page': 0xFF00, 'interface_number': 0}
    monkeypatch.setattr(HIDBackend, 'enumerate_devices', staticmethod(lambda: [device]))
    window._refresh_devices()
    assert not window.connect_button.isEnabled()
    window.device_combo.setCurrentIndex(1)
    window.resize(320, 360)
    app.processEvents()
    assert window.connect_button.isEnabled()
    assert window.device_combo.width() <= window.panels[0].width()
    assert window.scroll.widget().width() <= window.scroll.viewport().width() + 1
    assert not window.on_command.text()


def test_spinbox_buttons(window, app):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QStyle, QStyleOptionSpinBox
    for field in (window.interval_value, window.pulse_value, window.repeat_count):
        field.setEnabled(True)
        field.setValue(5)
        app.processEvents()
        opt = QStyleOptionSpinBox()
        field.initStyleOption(opt)
        style = field.style()
        cc = QStyle.ComplexControl.CC_SpinBox
        up = style.subControlRect(cc, opt, QStyle.SubControl.SC_SpinBoxUp, field)
        down = style.subControlRect(cc, opt, QStyle.SubControl.SC_SpinBoxDown, field)
        assert up.isValid() and down.isValid()
        assert field.rect().contains(up) and field.rect().contains(down)
        assert not up.intersects(down)
        initial = field.value()
        QTest.mouseClick(field, Qt.MouseButton.LeftButton, pos=up.center())
        assert field.value() > initial
        QTest.mouseClick(field, Qt.MouseButton.LeftButton, pos=down.center())
        assert abs(field.value() - initial) < 0.0001
