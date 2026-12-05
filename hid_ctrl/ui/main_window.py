from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QPlainTextEdit,
    QScrollArea,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from hid_ctrl.backends.hid_backend import HIDBackend
from hid_ctrl.config import load_config, save_config, hid_profile_key
from hid_ctrl.backends.base import parse_hex_command


TIME_UNITS = {
    "毫秒": 1,
    "秒": 1_000,
    "分钟": 60_000,
    "小时": 3_600_000,
    "天": 86_400_000,
}
MAX_TIMER_MS = 2_000_000_000


from .theme import APP_STYLE, COLORS


def panel() -> QFrame:
    frame = QFrame()
    frame.setObjectName("Panel")
    return frame


def heading(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("PanelTitle")
    return label


def styled_label(text: str, object_name: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName(object_name)
    return label


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HID-CTRL")
        self.resize(1180, 840)
        self.setMinimumSize(320, 300)
        screen = self.screen()
        if screen is not None:
            available = screen.availableGeometry()
            self.resize(min(1180, max(320, available.width() - 32)), min(840, max(300, available.height() - 64)))
        self.setStyleSheet(APP_STYLE)

        self.config = load_config()
        self.backend = None
        self.connected = False
        self.relay_closed: bool | None = None
        self.cycling = False
        self.cycle_count = 0
        self.cycle_limit = 0
        self.pulse_active = False
        self._cycle_interval_ms = 10_000
        self._cycle_pulse_ms = 1_000

        self.cycle_timer = QTimer(self)
        self.cycle_timer.setSingleShot(True)
        self.cycle_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.cycle_timer.timeout.connect(self._trigger_cycle_pulse)

        self.pulse_timer = QTimer(self)
        self.pulse_timer.setSingleShot(True)
        self.pulse_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.pulse_timer.timeout.connect(self._finish_pulse)

        self._build_ui()
        self._refresh_devices()
        self._update_controls()
        self._update_status()

    def _build_ui(self) -> None:
        self.scroll = QScrollArea()
        self.scroll.setObjectName("WorkspaceScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.setCentralWidget(self.scroll)
        central = QWidget()
        central.setObjectName("Workspace")
        self.scroll.setWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        self.content = content = QGridLayout()
        content.setSpacing(12)
        self._layout_mode = 0

        # Connection panel
        connection = panel()
        c = QVBoxLayout(connection)
        c.setContentsMargins(16, 16, 16, 16)
        c.setSpacing(8)
        c.addWidget(heading("设备连接"))
        c.addWidget(styled_label("USB HID 设备", "Muted"))
        self.device_combo = QComboBox()
        self.device_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.device_combo.setMinimumContentsLength(8)
        self.device_combo.setMinimumWidth(0)
        self.device_combo.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.device_combo.currentIndexChanged.connect(self._on_device_changed)
        c.addWidget(self.device_combo)
        self.refresh_button = QPushButton("刷新设备")
        self.refresh_button.clicked.connect(self._refresh_devices)
        c.addWidget(self.refresh_button)
        device_actions = QHBoxLayout()
        device_actions.setSpacing(8)
        self.connect_button = QPushButton("连接")
        self.connect_button.setObjectName("Primary")
        self.connect_button.clicked.connect(self._connect_device)
        device_actions.addWidget(self.connect_button, 1)
        self.disconnect_button = QPushButton("断开")
        self.disconnect_button.clicked.connect(self._disconnect_device)
        device_actions.addWidget(self.disconnect_button, 1)
        c.addLayout(device_actions)

        self.device_info = QLabel("选择设备后显示设备信息。")
        self.device_info.setWordWrap(True)
        self.device_info.setTextFormat(Qt.TextFormat.PlainText)
        self.device_info.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.device_info.setObjectName("Muted")
        c.addWidget(self.device_info)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setObjectName("Divider")
        c.addWidget(divider)
        c.addWidget(styled_label("设备指令", "SectionLabel"))
        c.addWidget(styled_label("闭合指令（HEX）", "Muted"))
        self.on_command = self._make_command_field("例如：00 A1 01")
        c.addWidget(self.on_command)
        c.addWidget(styled_label("断开指令（HEX）", "Muted"))
        self.off_command = self._make_command_field("例如：00 A1 00")
        c.addWidget(self.off_command)
        self.save_profile_button = QPushButton("保存指令配置")
        self.save_profile_button.clicked.connect(self._save_profile)
        c.addWidget(self.save_profile_button)
        self.release_on_exit = QCheckBox("退出或断连时断开继电器")
        self.release_on_exit.setChecked(
            bool(self.config.get("preferences", {}).get("release_on_exit", True))
        )
        self.release_on_exit.stateChanged.connect(self._save_preferences)
        c.addWidget(self.release_on_exit)

        # Manual control panel
        manual = panel()
        m = QVBoxLayout(manual)
        m.setContentsMargins(16, 16, 16, 16)
        m.setSpacing(12)
        m.addWidget(heading("继电器控制"))
        status_row = QHBoxLayout()
        self.status_dot = QLabel()
        self.status_dot.setObjectName("StatusDot")
        self.status_title = QLabel("尚未连接")
        self.status_title.setObjectName("StatusTitle")
        self.status_title.setWordWrap(True)
        status_row.addWidget(self.status_dot)
        status_row.addWidget(self.status_title, 1)
        m.addLayout(status_row)
        self.status_description = QLabel("连接设备后即可控制继电器。")
        self.status_description.setObjectName("Muted")
        self.status_description.setWordWrap(True)
        m.addWidget(self.status_description)

        state_box = QFrame()
        state_box.setObjectName("StateBox")
        state_layout = QVBoxLayout(state_box)
        state_layout.setContentsMargins(12, 12, 12, 12)
        state_layout.addWidget(styled_label("当前软件控制状态", "Muted"))
        self.state_value = QLabel("未知")
        self.state_value.setObjectName("StateValue")
        self.state_value.setWordWrap(True)
        state_layout.addWidget(self.state_value)
        self.state_hint = QLabel("状态以最近一次成功发送的控制指令为准")
        self.state_hint.setObjectName("Muted")
        self.state_hint.setWordWrap(True)
        state_layout.addWidget(self.state_hint)
        m.addWidget(state_box)

        manual_buttons = QGridLayout()
        manual_buttons.setHorizontalSpacing(10)
        manual_buttons.setVerticalSpacing(10)
        self.close_button = QPushButton("闭合继电器")
        self.close_button.setObjectName("Primary")
        self.close_button.setMinimumHeight(40)
        self.close_button.clicked.connect(self._manual_close)
        self.open_button = QPushButton("断开继电器")
        self.open_button.setObjectName("Secondary")
        self.open_button.setMinimumHeight(40)
        self.open_button.clicked.connect(self._manual_open)
        self.pulse_button = QPushButton("单次脉冲")
        self.pulse_button.setMinimumHeight(36)
        self.pulse_button.clicked.connect(self._start_one_shot)
        manual_buttons.addWidget(self.close_button, 0, 0)
        manual_buttons.addWidget(self.open_button, 1, 0)
        manual_buttons.addWidget(self.pulse_button, 2, 0)
        m.addLayout(manual_buttons)
        self.emergency_button = QPushButton("停止任务并断开")
        self.emergency_button.setObjectName("Danger")
        self.emergency_button.setMinimumHeight(36)
        self.emergency_button.clicked.connect(self._stop_and_open)
        m.addWidget(self.emergency_button)

        # Automation panel
        automation = panel()
        a = QVBoxLayout(automation)
        a.setContentsMargins(16, 16, 16, 16)
        a.setSpacing(8)
        a.addWidget(heading("周期闭合"))
        a.addWidget(styled_label("每隔多久触发一次", "Muted"))
        self.interval_value, self.interval_unit = self._duration_row(10, "秒")
        a.addLayout(self._last_duration_layout)
        a.addWidget(styled_label("每次闭合持续时间", "Muted"))
        self.pulse_value, self.pulse_unit = self._duration_row(1, "秒")
        a.addLayout(self._last_duration_layout)
        a.addWidget(styled_label("循环次数（0 = 无限）", "Muted"))
        self.repeat_count = QSpinBox()
        self.repeat_count.setRange(0, 1_000_000)
        self.repeat_count.setValue(0)
        self.repeat_count.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        a.addWidget(self.repeat_count)
        self.immediate_check = QCheckBox("启动后立即闭合一次")
        self.immediate_check.setChecked(True)
        a.addWidget(self.immediate_check)

        self.cycle_status = QLabel("循环未启动")
        self.cycle_status.setObjectName("Muted")
        self.cycle_status.setWordWrap(True)
        a.addWidget(self.cycle_status)
        self.start_cycle_button = QPushButton("启动循环")
        self.start_cycle_button.setObjectName("Primary")
        self.start_cycle_button.setMinimumHeight(36)
        self.start_cycle_button.clicked.connect(self._start_cycle)
        self.stop_cycle_button = QPushButton("停止循环并断开")
        self.stop_cycle_button.setMinimumHeight(36)
        self.stop_cycle_button.clicked.connect(self._stop_and_open)
        a.addWidget(self.start_cycle_button)
        a.addWidget(self.stop_cycle_button)
        note = QLabel("提示：循环间隔必须大于或等于单次闭合时长。")
        note.setObjectName("Muted")
        note.setWordWrap(True)
        a.addWidget(note)

        self.panels = (connection, manual, automation)
        for item in self.panels:
            item.setMinimumWidth(0)
            item.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        c.addStretch(1)
        m.addStretch(1)
        a.addStretch(1)
        root.addLayout(content)

        log_panel = panel()
        log_layout = QVBoxLayout(log_panel)
        log_layout.setContentsMargins(16, 12, 16, 12)
        log_head = QHBoxLayout()
        log_head.addWidget(styled_label("运行日志", "PanelTitle"))
        log_head.addStretch()
        clear_log = QPushButton("清空")
        clear_log.clicked.connect(lambda: self.log_view.clear())
        clear_log.setMaximumWidth(76)
        log_head.addWidget(clear_log)
        log_layout.addLayout(log_head)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(280)
        self.log_view.setMaximumBlockCount(5000)
        self.log_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.log_view.setAccessibleName("运行日志")
        log_layout.addWidget(self.log_view)
        root.addWidget(log_panel, 1)
        self.scroll.installEventFilter(self)
        self._reflow()

        self._log("HID-CTRL 已启动。请确认继电器设备协议后连接。")

    def eventFilter(self, watched, event):
        if hasattr(self, "scroll") and watched is self.scroll and event.type() == QEvent.Type.Resize:
            self._reflow()
        return super().eventFilter(watched, event)

    def _reflow(self):
        width = self.scroll.width() - 12
        columns = 3 if width >= 1080 else 2 if width >= 720 else 1
        if columns == self._layout_mode:
            return
        self._layout_mode = columns
        for item in self.panels:
            self.content.removeWidget(item)
        for col in range(3):
            self.content.setColumnStretch(col, int(col < columns))
        for index, item in enumerate(self.panels):
            if columns == 2 and index == 2:
                self.content.addWidget(item, 1, 0, 1, 2)
            else:
                self.content.addWidget(item, index // columns, index % columns)

    def _make_command_field(self, placeholder: str):
        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        field.setClearButtonEnabled(True)
        field.setMinimumWidth(0)
        field.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        return field

    def _duration_row(self, default_value: float, default_unit: str):
        row = QHBoxLayout()
        row.setSpacing(8)
        value = QDoubleSpinBox()
        value.setDecimals(3)
        value.setRange(0.001, 1_000_000)
        value.setValue(default_value)
        unit = QComboBox()
        unit.addItems(list(TIME_UNITS.keys()))
        unit.setCurrentText(default_unit)
        value.setMinimumWidth(0)
        value.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        row.addWidget(value, 2)
        row.addWidget(unit, 1)
        self._last_duration_layout = row
        return value, unit

    def _log(self, message: str) -> None:
        if not hasattr(self, "log_view"):
            return
        timestamp = datetime.now().strftime("%H:%M:%S")
        bar = self.log_view.verticalScrollBar()
        follow = bar.value() >= bar.maximum() - 2
        old = bar.value()
        self.log_view.appendPlainText(f"[{timestamp}] {message}")
        bar.setValue(bar.maximum() if follow else old)

    def _refresh_devices(self) -> None:
        if self.connected:
            return
        previous = self.device_combo.currentData() or {}
        self.device_combo.blockSignals(True)
        try:
            self.device_combo.clear()
            devices = HIDBackend.enumerate_devices()
            self.device_combo.addItem("请选择继电器设备", None)
            for device in devices:
                if not device.get("path"):
                    continue
                name = device["product_string"]
                vid_pid = hid_profile_key(device)
                label = f"{name} [{vid_pid}]"
                self.device_combo.addItem(label, device)
                index = self.device_combo.count() - 1
                self.device_combo.setItemData(index, label, Qt.ItemDataRole.ToolTipRole)
                if previous.get("path") == device["path"]:
                    self.device_combo.setCurrentIndex(index)
            count = self.device_combo.count() - 1
            if not count:
                self.device_combo.setItemText(0, "未发现可用 HID 设备")
            self._log(f"设备扫描完成：发现 {count} 个 HID 接口。")
        except Exception as exc:
            self.device_combo.clear()
            self.device_combo.addItem("设备扫描失败", None)
            self._log(f"设备扫描失败：{exc}")
        finally:
            self.device_combo.blockSignals(False)
        self._on_device_changed()

    def _on_device_changed(self) -> None:
        data = self.device_combo.currentData()
        self.device_combo.setToolTip(self.device_combo.currentText())
        if not data:
            self.device_info.setText("请选择已确认的继电器接口。")
        else:
            self.device_info.setText(
                f'VID / PID：{hid_profile_key(data)}\n'
                f'厂商：{data["manufacturer_string"]}\n'
                f'产品：{data["product_string"]}\n'
                f'接口：{data.get("interface_number")} / 用途页：{data.get("usage_page")}'
            )
        self.device_info.setToolTip(self.device_info.text())
        self._load_selected_profile()
        self._update_controls()

    def _load_selected_profile(self) -> None:
        data = self.device_combo.currentData()
        profile = self.config.get("hid_profiles", {}).get(hid_profile_key(data), {}) if data else {}
        if not isinstance(profile, dict):
            profile = {}
        for field, key in ((self.on_command, "on_hex"), (self.off_command, "off_hex")):
            value = profile.get(key, "")
            field.setText(value if isinstance(value, str) else "")

    def _save_preferences(self) -> None:
        self.config.setdefault("preferences", {})["release_on_exit"] = self.release_on_exit.isChecked()
        try:
            save_config(self.config)
        except Exception as exc:
            self._log(f"保存偏好设置失败：{exc}")

    def _save_profile(self) -> None:
        data = self.device_combo.currentData()
        if not data or self.connected:
            return
        try:
            on = parse_hex_command(self.on_command.text())
            off = parse_hex_command(self.off_command.text())
            if on == off:
                raise ValueError("闭合与断开指令不能相同")
            self.config.setdefault("hid_profiles", {})[hid_profile_key(data)] = {
                "on_hex": on.hex(" ").upper(), "off_hex": off.hex(" ").upper(),
            }
            save_config(self.config)
            self._log("设备指令配置已保存到本机。")
        except Exception as exc:
            QMessageBox.warning(self, "保存失败", str(exc))

    def _connect_device(self) -> None:
        if self.connected:
            return
        data = self.device_combo.currentData()
        try:
            if not data:
                raise RuntimeError("请先刷新并选择一个 HID 设备")
            self.backend = HIDBackend(data, self.on_command.text(), self.off_command.text())
            self.backend.connect()
            self.connected = True
            self.relay_closed = None
            self._log(f"已连接：{hid_profile_key(data)}。未自动发送继电器指令。")
        except Exception as exc:
            self.backend = None
            self.connected = False
            QMessageBox.critical(self, "连接失败", str(exc))
            self._log(f"连接失败：{exc}")
        self._update_controls()
        self._update_status()

    def _disconnect_device(self) -> None:
        if not self.connected:
            return
        self._stop_cycle(send_open=False)
        self.pulse_timer.stop()
        try:
            if self.release_on_exit.isChecked():
                try:
                    self._send_relay(False)
                except Exception as exc:
                    self._log(f"断开前发送断开指令失败：{exc}")
            self.backend.disconnect()
            self._log("设备已断开。")
        except Exception as exc:
            self._log(f"断开设备时发生错误：{exc}")
        finally:
            self.backend = None
            self.connected = False
            self.relay_closed = None
            self._update_controls()
            self._update_status()

    def _send_relay(self, closed: bool) -> None:
        if not self.connected or self.backend is None:
            raise RuntimeError("请先连接设备")
        try:
            self.backend.set_relay(closed)
        except Exception:
            self.relay_closed = None
            self._update_status()
            raise
        self.relay_closed = closed
        self._update_status()
        self._log("已发送闭合指令。" if closed else "已发送断开指令。")

    def _manual_close(self) -> None:
        self._stop_cycle(send_open=False)
        self.pulse_timer.stop()
        try:
            self._send_relay(True)
        except Exception as exc:
            self._show_operation_error(exc)

    def _manual_open(self) -> None:
        self._stop_cycle(send_open=False)
        self.pulse_timer.stop()
        try:
            self._send_relay(False)
        except Exception as exc:
            self._show_operation_error(exc)

    def _show_operation_error(self, exc: Exception) -> None:
        self._log(f"操作失败：{exc}")
        QMessageBox.critical(self, "操作失败", str(exc))

    def _duration_ms(self, value: QDoubleSpinBox, unit: QComboBox) -> int:
        result = int(round(value.value() * TIME_UNITS[unit.currentText()]))
        if result <= 0:
            raise ValueError("时间必须大于 0")
        if result > MAX_TIMER_MS:
            raise ValueError("单次定时不能超过约 23.1 天，请缩短时间")
        return result

    def _start_one_shot(self) -> None:
        if not self.connected:
            QMessageBox.information(self, "尚未连接", "请先连接继电器设备。")
            return
        try:
            duration = self._duration_ms(self.pulse_value, self.pulse_unit)
            self._stop_cycle(send_open=False)
            self.pulse_timer.stop()
            self._send_relay(True)
            self.pulse_active = True
            self._update_controls()
            self.pulse_timer.start(duration)
            self.cycle_status.setText(f"单次脉冲运行中，{self._format_ms(duration)} 后自动断开")
        except Exception as exc:
            self._show_operation_error(exc)

    def _start_cycle(self) -> None:
        if not self.connected:
            QMessageBox.information(self, "尚未连接", "请先连接继电器设备。")
            return
        try:
            interval = self._duration_ms(self.interval_value, self.interval_unit)
            pulse = self._duration_ms(self.pulse_value, self.pulse_unit)
            if interval < pulse:
                raise ValueError("循环间隔必须大于或等于每次闭合持续时间")
            self._stop_cycle(send_open=False)
            self.pulse_timer.stop()
            self.pulse_active = False
            self._send_relay(False)
            self._cycle_interval_ms = interval
            self._cycle_pulse_ms = pulse
            self.cycling = True
            self.cycle_count = 0
            self.cycle_limit = self.repeat_count.value()
            self._update_controls()
            self._log(
                f"周期闭合已启动：间隔 {self._format_ms(interval)}，"
                f"闭合 {self._format_ms(pulse)}，"
                f"次数 {'无限' if self.cycle_limit == 0 else self.cycle_limit}。"
            )
            self.cycle_status.setText("循环运行中 · 已完成 0 次")
            if self.immediate_check.isChecked():
                self._trigger_cycle_pulse()
            else:
                self.cycle_timer.start(interval)
                self.cycle_status.setText(f"等待首次触发 · {self._format_ms(interval)}")
        except Exception as exc:
            QMessageBox.warning(self, "无法启动循环", str(exc))

    def _trigger_cycle_pulse(self) -> None:
        if not self.cycling or not self.connected:
            self._stop_cycle(send_open=False)
            return
        try:
            pulse = self._cycle_pulse_ms
            self._send_relay(True)
            self.pulse_active = True
            self.cycle_count += 1
            self.pulse_timer.start(pulse)
            count_text = "无限循环" if self.cycle_limit == 0 else f"{self.cycle_count}/{self.cycle_limit}"
            self.cycle_status.setText(
                f"循环运行中 · 第 {count_text} 次 · 本次闭合 {self._format_ms(pulse)}"
            )
        except Exception as exc:
            self._log(f"循环执行失败，已停止：{exc}")
            self._stop_cycle(send_open=True)
            self.cycle_status.setText("循环执行失败，已停止")

    def _finish_pulse(self) -> None:
        self.pulse_active = False
        self._update_controls()
        if self.connected:
            try:
                self._send_relay(False)
            except Exception as exc:
                self._log(f"自动断开失败：{exc}")
                self._stop_cycle(send_open=False)
                self.cycle_status.setText("自动断开失败，请检查设备和负载")
                return
        if self.cycling and self.cycle_limit > 0 and self.cycle_count >= self.cycle_limit:
            self._stop_cycle(send_open=False)
            self.cycle_status.setText(f"循环完成 · 共执行 {self.cycle_count} 次")
            self._log(f"周期任务完成，共执行 {self.cycle_count} 次。")
        elif self.cycling:
            # Interval is measured start-to-start. Schedule only after the relay
            # has opened to avoid overlapping pulses and equal-deadline races.
            wait_ms = max(1, self._cycle_interval_ms - self._cycle_pulse_ms)
            self.cycle_timer.start(wait_ms)
            self.cycle_status.setText(
                f"循环运行中 · 已完成 {self.cycle_count} 次 · 下一次约 {self._format_ms(wait_ms)} 后触发"
            )
        else:
            self.cycle_status.setText("单次脉冲已完成")

    def _stop_cycle(self, send_open: bool = False) -> None:
        was_running = self.cycling
        was_pulsing = self.pulse_active
        self.cycle_timer.stop()
        self.pulse_timer.stop()
        self.cycling = False
        self.pulse_active = False
        if was_running:
            self._log("周期任务已停止。")
            self.cycle_status.setText("循环已停止")
        elif was_pulsing:
            self.cycle_status.setText("单次脉冲已停止")
        self._update_controls()
        if send_open and self.connected:
            try:
                self._send_relay(False)
            except Exception as exc:
                self._log(f"停止任务时断开失败：{exc}")

    def _stop_and_open(self) -> None:
        self._stop_cycle(send_open=False)
        self.pulse_timer.stop()
        self.pulse_active = False
        self._update_controls()
        if self.connected:
            try:
                self._send_relay(False)
                self.cycle_status.setText("任务已停止，继电器已发送断开指令")
            except Exception as exc:
                self._show_operation_error(exc)

    def _format_ms(self, milliseconds: int) -> str:
        if milliseconds % 86_400_000 == 0:
            return f"{milliseconds // 86_400_000} 天"
        if milliseconds % 3_600_000 == 0:
            return f"{milliseconds // 3_600_000} 小时"
        if milliseconds % 60_000 == 0:
            return f"{milliseconds // 60_000} 分钟"
        if milliseconds % 1_000 == 0:
            return f"{milliseconds // 1_000} 秒"
        return f"{milliseconds} 毫秒"

    def _update_status(self) -> None:
        if not self.connected:
            title, description, value, color = "尚未连接", "连接设备后即可控制继电器。", "未知", COLORS["muted"]
        elif self.relay_closed is True:
            title, description, value, color = "设备已连接", "最近一次成功写入的是闭合指令。", "已发送闭合", COLORS["success_text"]
        elif self.relay_closed is False:
            title, description, value, color = "设备已连接", "最近一次成功写入的是断开指令。", "已发送断开", COLORS["brand"]
        else:
            title, description, value, color = "设备已连接", "尚无可确认的最近一次指令状态。", "未知", COLORS["warning_text"]
        self.status_dot.setStyleSheet(f"background:{COLORS['success'] if self.connected else COLORS['muted']};border-radius:5px;")
        self.status_title.setText(title)
        self.status_description.setText(description)
        self.state_value.setText(value)
        self.state_value.setStyleSheet(f"color:{color};font-size:24px;font-weight:600;")

    def _update_controls(self) -> None:
        selected = bool(self.device_combo.currentData())
        idle = not self.connected
        self.connect_button.setEnabled(idle and selected)
        self.disconnect_button.setEnabled(self.connected)
        self.close_button.setEnabled(self.connected)
        self.open_button.setEnabled(self.connected)
        self.pulse_button.setEnabled(self.connected and not self.pulse_active and not self.cycling)
        self.emergency_button.setEnabled(self.connected)
        self.start_cycle_button.setEnabled(self.connected and not self.cycling and not self.pulse_active)
        self.stop_cycle_button.setEnabled(self.connected and (self.cycling or self.pulse_active))
        self.device_combo.setEnabled(idle)
        self.refresh_button.setEnabled(idle)
        self.on_command.setEnabled(idle and selected)
        self.off_command.setEnabled(idle and selected)
        self.save_profile_button.setEnabled(idle and selected)
        for control in (self.interval_value, self.interval_unit, self.pulse_value, self.pulse_unit, self.repeat_count, self.immediate_check):
            control.setEnabled(not self.cycling and not self.pulse_active)

    def closeEvent(self, event) -> None:
        try:
            self._stop_cycle(send_open=False)
            self.cycle_timer.stop()
            self.pulse_timer.stop()
            self.pulse_active = False
            if self.connected and self.backend is not None:
                if self.release_on_exit.isChecked():
                    try:
                        self.backend.set_relay(False)
                        self._log("退出前已发送断开指令。")
                    except Exception as exc:
                        self._log(f"退出前发送断开指令失败：{exc}")
                try:
                    self.backend.disconnect()
                except Exception as exc:
                    self._log(f"关闭设备失败：{exc}")
        finally:
            self._save_preferences()
            event.accept()
