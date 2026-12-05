from __future__ import annotations

from typing import Any

from .base import RelayBackend, parse_hex_command


class HIDBackend(RelayBackend):
    def __init__(self, device_info: dict[str, Any], on_hex: str, off_hex: str):
        self.device_info = device_info
        self.on_command = parse_hex_command(on_hex)
        self.off_command = parse_hex_command(off_hex)
        if self.on_command == self.off_command:
            raise ValueError("闭合与断开指令不能相同")
        self._device = None

    @staticmethod
    def enumerate_devices() -> list[dict[str, Any]]:
        try:
            import hid
        except ImportError as exc:
            raise RuntimeError("未安装 hidapi。请执行：pip install hidapi") from exc

        devices = hid.enumerate()
        normalized = []
        for item in devices:
            normalized.append({
                "path": item.get("path"),
                "vendor_id": int(item.get("vendor_id", 0)),
                "product_id": int(item.get("product_id", 0)),
                "manufacturer_string": item.get("manufacturer_string") or "未知厂商",
                "product_string": item.get("product_string") or "HID 设备",
                "usage_page": item.get("usage_page"),
                "usage": item.get("usage"),
                "interface_number": item.get("interface_number"),
            })
        return normalized

    def connect(self) -> None:
        if self.is_connected:
            return
        try:
            import hid
        except ImportError as exc:
            raise RuntimeError("未安装 hidapi。请执行：pip install hidapi") from exc

        if not self.device_info.get("path"):
            raise RuntimeError("所选 HID 设备没有可用的设备路径")
        device = hid.device()
        try:
            device.open_path(self.device_info["path"])
            device.set_nonblocking(0)
        except Exception:
            try:
                device.close()
            except Exception:
                pass
            raise
        self._device = device

    def disconnect(self) -> None:
        if self._device is not None:
            try:
                self._device.close()
            finally:
                self._device = None

    def set_relay(self, closed: bool) -> None:
        if not self.is_connected:
            raise RuntimeError("HID 设备尚未连接")
        command = self.on_command if closed else self.off_command
        written = self._device.write(list(command))
        if written < len(command):
            raise RuntimeError(f"HID 写入不完整：{written}/{len(command)} 字节；硬件状态未知")

    @property
    def is_connected(self) -> bool:
        return self._device is not None
