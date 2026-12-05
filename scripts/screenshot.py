"""Render the main window to docs/screenshot.png without a relay attached.

The window is built exactly as the shipped app builds it, so the capture shows
the real layout, palette and empty device list. Run with the project virtual
environment:

    .venv\\Scripts\\python.exe scripts\\screenshot.py

The window is rendered off-screen at a fixed logical size and a 2x device pixel
ratio, so the PNG stays sharp on GitHub and the capture is not clamped by the
size of the physical monitor. The native platform plugin is used because the
offscreen plugin has no fonts on a plain Windows install and would draw every
glyph as a box.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QEventLoop, Qt, QTimer  # noqa: E402
from PySide6.QtGui import QPixmap  # noqa: E402

from hid_ctrl.app import create_application  # noqa: E402
from hid_ctrl.ui.main_window import MainWindow  # noqa: E402

LOGICAL_SIZE = (1180, 840)
SCALE = 2


def settle(app, rounds: int = 4, delay_ms: int = 100) -> None:
    """Let layout, the resize event filter and deferred repaints settle."""
    for _ in range(rounds):
        loop = QEventLoop()
        QTimer.singleShot(delay_ms, loop.quit)
        loop.exec()
        app.processEvents()


def main() -> int:
    app = create_application([])
    window = MainWindow()
    # Keep the window off-screen: rendering a hidden widget bypasses the
    # monitor-size clamp that would otherwise shrink the capture.
    window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    window.resize(*LOGICAL_SIZE)
    window.show()
    settle(app)

    width, height = LOGICAL_SIZE
    pixmap = QPixmap(width * SCALE, height * SCALE)
    pixmap.setDevicePixelRatio(SCALE)
    pixmap.fill()
    window.render(pixmap)

    output = ROOT / "docs" / "screenshot.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    if not pixmap.save(str(output), "PNG"):
        print(f"[ERROR] could not write {output}", file=sys.stderr)
        return 1
    print(f"[OK] {output} ({pixmap.width()}x{pixmap.height()})")
    window.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
