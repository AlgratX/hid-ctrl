import pytest

from hid_ctrl.backends.base import parse_hex_command


def test_parse_hex_command_with_spaces():
    assert parse_hex_command("00 A1 01") == bytes([0x00, 0xA1, 0x01])


def test_parse_hex_command_without_spaces():
    assert parse_hex_command("00A101") == bytes([0x00, 0xA1, 0x01])


def test_parse_hex_command_rejects_empty():
    with pytest.raises(ValueError):
        parse_hex_command("  ")


def test_parse_hex_command_rejects_invalid():
    with pytest.raises(ValueError):
        parse_hex_command("not-hex")
