from pathlib import Path

import pytest

from hid_ctrl import config
from hid_ctrl.backends.hid_backend import HIDBackend
from hid_ctrl.ui.theme import APP_STYLE, COLORS


def test_identical_commands_rejected():
    with pytest.raises(ValueError):
        HIDBackend({}, '00 A1 01', '00a101')


def test_unconnected_write_rejected():
    backend = HIDBackend({}, '00 A1 01', '00 A1 00')
    with pytest.raises(RuntimeError):
        backend.set_relay(True)


@pytest.mark.parametrize('written,valid', [(0, False), (-1, False), (2, False), (3, True), (8, True)])
def test_write_result(written, valid):
    class ReportWriter:
        def write(self, data):
            assert data == [0, 0xA1, 1]
            return written
    backend = HIDBackend({}, '00 A1 01', '00 A1 00')
    backend._device = ReportWriter()
    if valid:
        backend.set_relay(True)
    else:
        with pytest.raises(RuntimeError):
            backend.set_relay(True)


def test_config_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(config, 'APP_DIR', tmp_path)
    monkeypatch.setattr(config, 'PROFILE_FILE', tmp_path / 'device_profiles.json')
    monkeypatch.setattr(config, 'LEGACY_PROFILE_FILE', tmp_path / 'legacy.json')
    assert config.load_config() == config.default_config()
    value = config.default_config()
    value['hid_profiles']['1234:5678'] = {'on_hex': '00 A1 01', 'off_hex': '00 A1 00'}
    value['preferences']['release_on_exit'] = False
    config.save_config(value)
    assert config.load_config() == value
    config.PROFILE_FILE.write_text('{ broken', encoding='utf-8')
    assert config.load_config() == config.default_config()


def test_light_tokens_and_icon():
    assert COLORS['base'] == '#FFFFFF'
    assert COLORS['brand'] == '#4176E6'
    assert 'width: 7px' in APP_STYLE
    assert 'height: 7px' in APP_STYLE
    assert 'border-radius: 20px' in APP_STYLE
    assets = Path(__file__).resolve().parents[1] / 'hid_ctrl' / 'assets'
    assert (assets / 'logo.ico').read_bytes()[:4] == b'\x00\x00\x01\x00'
    assert (assets / 'logo.png').read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'


def test_legacy_profiles_read_until_new_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(config, 'APP_DIR', tmp_path)
    monkeypatch.setattr(config, 'PROFILE_FILE', tmp_path / 'new.json')
    legacy = tmp_path / 'legacy.json'
    monkeypatch.setattr(config, 'LEGACY_PROFILE_FILE', legacy)
    legacy.write_text('{"hid_profiles": {"1234:5678": {"on_hex": "00 01", "off_hex": "00 00"}}}', encoding='utf-8')
    old = config.load_config()
    assert old['hid_profiles']['1234:5678']['on_hex'] == '00 01'
    config.save_config(config.default_config())
    assert config.load_config() == config.default_config()
    assert legacy.exists()


def test_spinbox_assets_and_rules():
    assets = Path(__file__).resolve().parents[1] / 'hid_ctrl' / 'assets'
    for direction in ('up', 'down'):
        for state in ('', '-disabled'):
            file = assets / f'chevron-{direction}{state}.png'
            assert file.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'
            assert file.as_posix() in APP_STYLE
        for cls in ('QSpinBox', 'QDoubleSpinBox'):
            assert f'{cls}::{direction}-button' in APP_STYLE
            assert f'{cls}::{direction}-arrow' in APP_STYLE
            assert f'{cls}::{direction}-arrow:off' in APP_STYLE
