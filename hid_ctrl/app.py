from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import QApplication

from hid_ctrl import __version__
from hid_ctrl.ui.main_window import MainWindow
from hid_ctrl.ui.theme import COLORS


def create_application(argv=None) -> QApplication:
    if sys.platform == 'win32':
        import ctypes
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('HID.CTRL.Desktop')
        except (AttributeError, OSError):
            pass
    app = QApplication(sys.argv if argv is None else argv)
    app.setApplicationName('HID-CTRL')
    app.setApplicationVersion(__version__)
    app.setApplicationDisplayName('HID-CTRL')
    app.setOrganizationName('HID-CTRL')
    app.setStyle('Fusion')
    if hasattr(app.styleHints(), 'setColorScheme'):
        app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    palette = QPalette()
    for role, token in {
        'Window': 'sidebar', 'WindowText': 'text', 'Base': 'base',
        'AlternateBase': 'module', 'Text': 'text', 'Button': 'surface',
        'ButtonText': 'text', 'Highlight': 'brand', 'HighlightedText': 'base',
        'ToolTipBase': 'base', 'ToolTipText': 'text', 'PlaceholderText': 'muted',
        'Light': 'base', 'Midlight': 'module', 'Mid': 'border_strong',
        'Dark': 'secondary', 'Shadow': 'border', 'Link': 'brand',
    }.items():
        palette.setColor(getattr(QPalette.ColorRole, role), QColor(COLORS[token]))
    for role in ('WindowText', 'Text', 'ButtonText', 'PlaceholderText'):
        palette.setColor(QPalette.ColorGroup.Disabled, getattr(QPalette.ColorRole, role), QColor(COLORS['disabled_text']))
    app.setPalette(palette)
    app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent / 'assets' / 'logo.ico')))
    return app


def main() -> int:
    app = create_application()
    window = MainWindow()
    window.show()
    return app.exec()
