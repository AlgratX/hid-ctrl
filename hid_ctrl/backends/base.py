from __future__ import annotations

from abc import ABC, abstractmethod


class RelayBackend(ABC):
    """Minimal interface implemented by all relay transports."""

    @abstractmethod
    def connect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def disconnect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def set_relay(self, closed: bool) -> None:
        raise NotImplementedError

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        raise NotImplementedError


def parse_hex_command(value: str) -> bytes:
    """Parse a hex command, accepting spaces, tabs and line breaks."""
    cleaned = (value or "").strip()
    if not cleaned:
        raise ValueError("指令不能为空")
    try:
        data = bytes.fromhex(cleaned)
    except ValueError as exc:
        raise ValueError("指令格式错误，请输入十六进制字节，例如：00 A1 01") from exc
    if not data:
        raise ValueError("指令不能为空")
    return data
