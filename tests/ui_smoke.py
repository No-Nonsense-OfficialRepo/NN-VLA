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
from vla_app.backend import Backend, _app_dir  # noqa: E402

install_root = Path(temporary.name) / "Program Files (x86)"
portable_root = Path(temporary.name).resolve() / "Portable"
portable_root.mkdir()
with patch.dict(os.environ, {"ProgramFiles(x86)": str(install_root), "NN_VLA_DATA": ""}), \
        patch.object(sys, "frozen", True, create=True):
    with patch.object(sys, "executable", str(install_root / "NN VLA" / "NN VLA.exe")):
        assert _app_dir() == Path(temporary.name) / "NN VLA"
    with patch.object(sys, "executable", str(portable_root / "NN VLA.exe")):
        assert _app_dir() == portable_root / "NN VLA Data"
        with patch("vla_app.backend.NamedTemporaryFile", side_effect=PermissionError):
            assert _app_dir() == Path(temporary.name) / "NN VLA"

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
actions = window.findChild(QObject, "startActions")
assert [item.property("text") for item in actions.children() if item.property("text")] == [
    "Choose a room role", "Create a private virtual LAN or join one.", "Host", "Join"
]
assert not window.findChild(QObject, "forceSetup").property("visible")
for screen in ("host", "options", "join", "options", "start"):
    backend.show(screen)
    app.processEvents()
    assert backend.state["screen"] == screen
backend._apply({"role": "host"})
backend.show("options")
app.processEvents()
setup = window.findChild(QObject, "forceSetup")
diagnostic = window.findChild(QObject, "diagnosticPopup")
assert setup.property("text") == "Force Setup"
assert setup.property("visible") and setup.property("enabled")
QTest.qWait(100)
assert window.findChild(QObject, "settingsScrollBar").property("visible")
rows = [{"title": "Setup check", "detail": str(i)} for i in range(10)]
with patch("vla_app.pc_setup.occupied_ports", return_value=[]), \
        patch.object(backend, "_run_setup", return_value=rows) as repair:
    setup.clicked.emit()
    for _ in range(50):
        QTest.qWait(20)
        if not backend.state["checking"]:
            break
    repair.assert_called_once_with()
    assert diagnostic.property("visible") and not backend.state["checking"]
    assert backend.state["diagnostic"][0] == rows[0]
    QTest.qWait(100)
    assert window.findChild(QObject, "setupScrollBar").property("visible")
    diagnostic.close()
backend.show("start")
QTimer.singleShot(750, app.quit)
app.exec()
if len(sys.argv) > 1:
    window.grabWindow().save(sys.argv[1])
assert not warnings, "QML warnings: " + "\n".join(warnings)
print("QML smoke check passed")
temporary.cleanup()
