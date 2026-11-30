import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QMessageBox

from acr.gui.app import MainWindow
from acr.gui.hexview import HexView, line_of, render


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def wait(app, condition, steps=200):
    import time
    for _ in range(steps):
        app.processEvents()
        if condition():
            return True
        time.sleep(0.02)
    return False


def test_hex_layout():
    text = render(bytes(range(256)) * 32).splitlines()
    assert text[0].startswith("----")
    assert text[line_of(0x1000)].startswith("01000")
    assert text[line_of(0x10)].startswith("00010  10 11")


def test_compare(app):
    view = HexView()
    view.set_data(bytes(4096))
    assert view.compare_with(bytes(4095) + b"\x01") == [4095]


def test_demo_read(app, tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    settings.setValue("download_titles", False)
    window = MainWindow(settings, demo=True)
    assert wait(app, lambda: window.reader is not None and not window.busy)
    window.read_cartridge()
    assert wait(app, lambda: window.rom is not None and not window.busy)
    assert window.scheme == "4K" and len(window.rom) == 4096
    window.save_to_library()
    assert window.games.count() == 1
    window.close()


def test_renamed_port_is_found_again(app, tmp_path, monkeypatch):
    from acr.gui import app as app_module
    from acr.reader import Port
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "p.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    settings.setValue("port", "/dev/ttyUSB0")
    settings.setValue("port_key", "1A86:7523:")
    monkeypatch.setattr(app_module, "list_ports", lambda: [Port("/dev/ttyUSB1", "USB Serial", "1A86:7523:")])
    monkeypatch.setattr(app_module, "detect", lambda ports: [])
    window = MainWindow(settings)
    assert window.ports.currentData() == "/dev/ttyUSB1"
    assert wait(app, lambda: "no reader" in window.reader_light.text())
    window.close()


def test_reader_is_detected_and_connected(app, tmp_path, monkeypatch):
    from acr.gui import app as app_module
    from acr.reader import Found, Port, Reader
    from acr.simulator import SimulatedCartridge, SimulatedSerial
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "d.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    ports = [Port("/dev/ttyS0", "ttyS0", ""), Port("/dev/ttyUSB0", "USB Serial", "1A86:7523:")]
    monkeypatch.setattr(app_module, "list_ports", lambda: ports)

    def detect(candidates):
        reader = Reader(SimulatedSerial(SimulatedCartridge(bytes(4096)), board="NANO"))
        reader.connect()
        return [Found(ports[1], reader)]

    monkeypatch.setattr(app_module, "detect", detect)
    window = MainWindow(settings)
    assert wait(app, lambda: window.reader is not None and not window.busy)
    assert "Nano carrier (74HC595)" in window.reader_light.text()
    labels = [window.ports.itemText(i) for i in range(window.ports.count())]
    assert labels[0].startswith("Nano carrier (74HC595) · FW") and not any("ttyS0" in t for t in labels)
    window.close()


def test_split_multicart(app, tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    settings.setValue("download_titles", False)
    window = MainWindow(settings)
    games = [bytes([n]) * 0x800 for n in range(4)]
    window.show_rom(b"".join(games), "4IN1", "Test 4 in 1", None)
    assert window.split_action.isEnabled()
    window.split_multicart()
    assert wait(app, lambda: window.games.count() == 4 and not window.busy)
    assert {g.title for g in window.library.games()} == {f"Test 4 in 1, game {n}" for n in range(1, 5)}
    window.close()


def test_clear_library_asks_first(app, tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    window = MainWindow(settings)
    window.library.add(bytes(0x800), "Test game", "2K")
    window.refresh_library()
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: QMessageBox.Cancel)
    window.clear_library()
    assert window.games.count() == 1
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: QMessageBox.Yes)
    window.clear_library()
    assert window.games.count() == 0 and not list(window.library.folder.glob("*.a26"))
    window.close()


def test_board_test_dialog(app, tmp_path, monkeypatch):
    from acr.gui import app as app_module
    from acr.gui.app import BoardTestDialog
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "b.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    window = MainWindow(settings, demo=True)
    assert wait(app, lambda: window.reader is not None and not window.busy)
    window.reader.port.faults["short"] = "FAIL A3/5-D4/14"
    dialog = BoardTestDialog(window)
    monkeypatch.setattr(app_module.QMessageBox, "question", lambda *a: app_module.QMessageBox.Cancel)
    dialog.run(1)  # slot not confirmed empty: nothing runs
    assert "Testing" not in dialog.result.toPlainText() and not window.busy
    monkeypatch.setattr(app_module.QMessageBox, "question", lambda *a: app_module.QMessageBox.Yes)
    dialog.run(1)
    assert wait(app, lambda: dialog.copy.isEnabled())
    assert "A3/5-D4/14" in dialog.report and "solder bridge" in dialog.report
    dialog.run(2)
    assert wait(app, lambda: "Step 2" in dialog.report and not window.busy)
    dialog.close()
    window.close()


def test_board_test_offered_once_per_arduino_and_board(app, tmp_path, monkeypatch):
    from acr.gui import app as app_module
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "o.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    window = MainWindow(settings)
    offered = []
    monkeypatch.setattr(app_module.QMessageBox, "open", lambda box: offered.append(box))
    for key in ("1A86:7523:|UNO_MCP23017", "1A86:7523:|UNO_MCP23017", "1A86:7523:|UNO"):
        window._offer_board_test(key)
    assert len(offered) == 2
    window.close()


def test_measure_lines(app, tmp_path, monkeypatch):
    from acr.gui.app import BoardTestDialog
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = QSettings(str(tmp_path / "m.ini"), QSettings.IniFormat)
    settings.setValue("check_updates", False)
    window = MainWindow(settings, demo=True)
    assert wait(app, lambda: window.reader is not None and not window.busy)
    sent = []
    write = window.reader.port.write
    monkeypatch.setattr(window.reader.port, "write", lambda data: sent.append(data) or write(data))
    dialog = BoardTestDialog(window, tab=1)
    dialog._toggle_pin(8)   # A0
    assert wait(app, lambda: dialog.slot.high == {8} and not window.busy)
    dialog._toggle_pin(9)   # D0
    assert wait(app, lambda: dialog.slot.high == {8, 9} and not window.busy)
    assert b"M 1 1\n" in sent
    dialog._toggle_pin(23)
    assert wait(app, lambda: dialog.slot.supply and not window.busy and "5.00 V" in dialog.measure_text.text())
    assert dialog.slot.high == {8} and dialog.slot.read is not None and "A12" in dialog.measure_text.text()
    dialog._toggle_pin(18)  # A12 selects the ROM: data lines released and read back
    assert wait(app, lambda: dialog.slot.high == {8, 18} and not window.busy and dialog.slot.read is not None)
    assert b"M 1001 0\n" in sent
    assert f"{dialog.slot.read:02X}" in dialog.measure_text.text()
    dialog._toggle_pin(9)   # data pin while the ROM drives: refused
    assert dialog.slot.high == {8, 18} and "empty slot" in dialog.measure_text.text()
    dialog.address.setText("1FFC")
    dialog._fetch_address()
    assert wait(app, lambda: not window.busy and dialog.slot.read is not None and 18 in dialog.slot.high
                and "$1FFC" in dialog.measure_text.text())
    assert b"M 1FFC 0\n" in sent
    dialog._toggle_pin(12)  # GND: nothing to switch
    dialog.reject()
    assert wait(app, lambda: not window.busy and not dialog.slot.high and not dialog.slot.supply)
    assert sent[-2:] == [b"V 0\n", b"M 0 0\n"]
    window.close()
