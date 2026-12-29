"""Headless QML smoke check; does not open or join a real room."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
temporary = tempfile.TemporaryDirectory(prefix="nn-vla-ui-")
os.environ["LOCALAPPDATA"] = temporary.name
os.environ["NN_VLA_DATA"] = str(Path(temporary.name) / "NN VLA Data")
os.environ["SILENT_TUNNEL_HOME"] = str(Path(temporary.name) / "tunnel")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtCore import QObject, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtGui import QFontDatabase  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtQuickControls2 import QQuickStyle  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from vla_app.backend import Backend  # noqa: E402

QQuickStyle.setStyle("Basic")
app = QApplication([])
for font in (ROOT / "src/lantool/qt/assets/fonts").glob("*.ttf"):
    assert QFontDatabase.addApplicationFont(str(font)) >= 0, font
backend = Backend()
engine = QQmlApplicationEngine()
warnings = []
engine.warnings.connect(lambda items: warnings.extend(str(item) for item in items))
engine.rootContext().setContextProperty("backend", backend)
engine.load(QUrl.fromLocalFile(str(ROOT / "src/vla_app/Main.qml")))
assert engine.rootObjects(), "QML did not create its window: " + "\n".join(warnings)
window = engine.rootObjects()[0]
assert window.width() == 320 and window.height() == 320
assert window.flags() & Qt.FramelessWindowHint
assert window.minimumHeight() == 320 and window.maximumHeight() > 320
for screen in ("host", "options", "join", "options", "start"):
    backend.show(screen)
    app.processEvents()
    assert backend.state["screen"] == screen
backend.show("options")
app.processEvents()
setup = window.findChild(QObject, "completeSetup")
consent = window.findChild(QObject, "setupConsent")
diagnostic = window.findChild(QObject, "diagnosticPopup")
assert setup.property("visible") and setup.property("enabled")
with patch("vla_app.pc_setup.check_pc", return_value=([{"title": "Setup needed", "detail": "Test"}], True)), \
        patch("vla_app.pc_setup.occupied_ports", return_value=[]), \
        patch.object(backend, "_run_setup") as repair:
    setup.clicked.emit()
    for _ in range(50):
        QTest.qWait(20)
        if consent.property("visible"):
            break
    assert diagnostic.property("visible") and consent.property("visible")
    assert backend.state["needsSetup"] and not backend.state["checking"]
    consent.close()
    diagnostic.close()
    repair.assert_not_called()
backend.show("start")
QTimer.singleShot(750, app.quit)
app.exec()
if len(sys.argv) > 1:
    window.grabWindow().save(sys.argv[1])
assert not warnings, "QML warnings: " + "\n".join(warnings)
print("QML smoke check passed")
temporary.cleanup()
