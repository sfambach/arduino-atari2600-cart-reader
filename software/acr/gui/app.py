"""Main window: connect the reader, read a cartridge, save it, look at it in hex, play it in Stella."""
from __future__ import annotations

import argparse
import pathlib
import sys
from typing import Callable, Optional

from PySide6.QtCore import QObject, QSettings, QSize, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QColor, QDesktopServices, QFont, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog,
                               QFormLayout, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QProgressBar,
                               QPushButton, QTabWidget, QTextBrowser, QVBoxLayout, QWidget)

from .. import __version__, bootloader, emulator, multicart, rom as romlib, selftest, updates
from ..demo_rom import build as build_demo_rom
from ..gamedb import GameDatabase
from ..i18n import LANGUAGES, set_language, tr
from ..library import Game, Library
from ..reader import Hello, Reader, board_title, detect, list_ports
from ..simulator import SimulatedCartridge, SimulatedSerial
from .hexview import HexView
from .style import QSS, Banner, load_fonts

DEMO_PORT = "demo"
AUTO = "auto"
MULTICART = "multicart"


class Worker(QObject):
    """Runs one function off the GUI thread; the serial port is used only by one worker at a time."""
    progress = Signal(int, int)
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, job: Callable[["Worker"], object], callback: Callable[[object], None]):
        super().__init__()
        self.job = job
        self.callback = callback

    def run(self) -> None:
        try:
            self.done.emit((self.callback, self.job(self)))
        except Exception as e:  # any error must reach the GUI, otherwise the thread never ends
            self.failed.emit(str(e) or type(e).__name__)


class Light(QLabel):
    COLOURS = {"ok": "#58c43a", "bad": "#e03c28", "off": "#4a4a4a"}

    def set(self, state: str, text: str) -> None:
        self.setText(f"<span style='color:{self.COLOURS[state]}'>&#9679;</span> {text}")


class SettingsDialog(QDialog):
    def __init__(self, settings: QSettings, parent: QWidget):
        super().__init__(parent)
        self.setWindowTitle(tr("Settings"))
        self.settings = settings
        self.stella = QLineEdit(settings.value("stella", ""))
        browse = QPushButton("...")
        browse.clicked.connect(self._browse)
        row = QHBoxLayout()
        row.addWidget(self.stella)
        row.addWidget(browse)
        self.language = QComboBox()
        for code, name in LANGUAGES.items():
            self.language.addItem(name, code)
        self.language.setCurrentIndex(max(0, self.language.findData(settings.value("language", "en"))))
        self.updates = QCheckBox(tr("Check for updates at start"))
        self.updates.setChecked(settings.value("check_updates", True, type=bool))
        self.titles = QCheckBox(tr("Download game titles and covers"))
        self.titles.setChecked(settings.value("download_titles", True, type=bool))
        self.all_ports = QCheckBox(tr("Also list serial ports without USB"))
        self.all_ports.setChecked(settings.value("show_all_ports", False, type=bool))
        form = QFormLayout(self)
        form.addRow(tr("Stella path"), row)
        form.addRow(tr("Language"), self.language)
        form.addRow(QLabel(tr("Language changes apply after a restart."), objectName="dim"))
        form.addRow(self.updates)
        form.addRow(self.titles)
        form.addRow(self.all_ports)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def _browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("Stella path"))
        if path:
            self.stella.setText(path)

    def _save(self) -> None:
        self.settings.setValue("stella", self.stella.text())
        self.settings.setValue("language", self.language.currentData())
        self.settings.setValue("check_updates", self.updates.isChecked())
        self.settings.setValue("download_titles", self.titles.isChecked())
        self.settings.setValue("show_all_ports", self.all_ports.isChecked())
        self.accept()


class SlotView(QWidget):
    """The slot as seen from above on the reader board (pin 1 bottom left, pin 24 opposite it; hardware/pinout shows
    the cartridge from below, i.e. mirrored). Clicking a pin asks to switch it: bus pins high/low, pin 23 the
    cartridge supply. Red = high, orange = supply on, black = GND; with the ROM selected (A12 high) the data pins
    show what it drives: blue = 1, grey = 0."""
    clicked = Signal(int)
    GOLD, RED, DARK, ORANGE = QColor("#d4af37"), QColor("#e03c28"), QColor("#202020"), QColor("#f08c00")
    BLUE, GREY = QColor("#2f7de0"), QColor("#5a5a5a")

    def __init__(self):
        super().__init__()
        self.high: set[int] = set()
        self.supply = False
        self.read: Optional[int] = None  # byte the ROM drives while A12 is high
        self.setMinimumHeight(132)
        self.setCursor(Qt.PointingHandCursor)

    def _pads(self):
        step = (self.width() - 20) / 12
        for row, pins in ((0, range(24, 12, -1)), (1, range(1, 13))):  # seen from above, pin 1 bottom left
            for i, pin in enumerate(pins):
                yield pin, int(10 + i * step + 3), 22 + row * 46, int(step - 6)

    def mousePressEvent(self, event) -> None:
        x, y = event.position().x(), event.position().y()
        for pin, px, py, w in self._pads():
            if px <= x <= px + w and py <= y <= py + 40:
                self.clicked.emit(pin)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(10, 18, self.width() - 20, 96, QColor("#2f6b3a"))
        p.setPen(QColor("#e8dcc8"))
        p.drawText(10, 13, tr("Slot seen from above on the board: pins 24-13"))
        p.drawText(10, 128, tr("Pins 1-12, pin 1 bottom left · click a pin: red = high (5 V), orange = supply on, "
                               "black = GND"))
        small = QFont(self.font())
        small.setPointSizeF(max(6.5, self.font().pointSizeF() - 1.5))
        p.setFont(small)
        for pin, x, y, w in self._pads():
            on = pin in self.high or (pin == 23 and self.supply)
            signal = selftest.SLOT_SIGNALS[pin]
            colour = self.RED if pin in self.high else self.ORANGE if on else \
                self.DARK if signal == "GND" else self.GOLD
            label = "A12 CS" if signal == "A12" else signal  # A12 is the ROM's chip select
            if self.read is not None and signal[0] == "D":
                bit = self.read >> int(signal[1:]) & 1
                colour, label = (self.BLUE if bit else self.GREY), f"{signal}={bit}"
            p.setPen(QPen(QColor("#ffffff") if on else QColor("#8c6d1f"), 2 if on else 1))
            p.setBrush(colour)
            p.drawRoundedRect(x, y, w, 40, 3, 3)
            p.setPen(QColor("#202020") if colour == self.GOLD else QColor("#ffffff"))
            p.drawText(x, y, w, 20, Qt.AlignCenter, str(pin))
            p.drawText(x, y + 18, w, 20, Qt.AlignCenter, label)
        p.end()


class BoardTestDialog(QDialog):
    """Runs the firmware self-test in two steps and shows each check with the probable cause of a failure."""
    MARKS = {"OK": ("&#10004;", "#58c43a"), "FAIL": ("&#10008;", "#e03c28"), "SKIP": ("&#8211;", "#8a8a8a"),
             "NOTE": ("i", "#f0b030")}

    def __init__(self, window: "MainWindow", tab: int = 0):
        super().__init__(window)
        self.window = window
        self.setWindowTitle(tr("Board test"))
        self.resize(720, 640)
        self.report = ""
        outer = QVBoxLayout(self)
        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, 1)
        test_tab = QWidget()
        layout = QVBoxLayout(test_tab)
        intro = QLabel(tr("Step 1 checks a new board before its first use: take any cartridge out of the slot. "
                          "The cartridge supply stays off; only the weak pull-ups of the Arduino are used, so "
                          "lines tied to GND or to each other are found.<br>Step 2 checks the basic function: "
                          "insert a cartridge that is known to work, label towards pins 13-24."))
        intro.setWordWrap(True)
        layout.addWidget(intro)
        row = QHBoxLayout()
        self.step1 = QPushButton(tr("1. Test board (empty slot)"))
        self.step2 = QPushButton(tr("2. Test with cartridge"))
        self.copy = QPushButton(tr("Copy report"))
        self.step1.clicked.connect(lambda: self.run(selftest.EMPTY_SLOT))
        self.step2.clicked.connect(lambda: self.run(selftest.CARTRIDGE))
        self.copy.clicked.connect(lambda: QApplication.clipboard().setText(self.report))
        for b in (self.step1, self.step2, self.copy):
            row.addWidget(b)
        layout.addLayout(row)
        self.result = QTextBrowser()
        layout.addWidget(self.result, 1)
        self.result.setStyleSheet("background: #15110d; color: #e8dcc8; border: 1px solid #3a2e22;")
        self.tabs.addTab(test_tab, tr("Self-test"))
        self.tabs.addTab(self._build_measure(), tr("Measure lines"))
        self.tabs.setCurrentIndex(tab)
        self.tabs.currentChanged.connect(lambda _i: self._release_lines())  # nothing stays driven out of sight
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)
        self.copy.setEnabled(False)
        self.finished.connect(lambda _r: self._release_lines())

    def _build_measure(self) -> QWidget:
        """Click pins of the slot to put them high (several at once) and pin 23 for the supply; measure with a
        multimeter against GND. Finds open connections between Arduino / MCP23017 / 74HC595 and the slot."""
        box = QWidget()
        layout = QVBoxLayout(box)
        intro = QLabel(tr("Empty slot. Click a pin to put it high (5 V); every other address and data line stays "
                          "low (0 V). Data lines only with the supply off and an empty slot. Several pins can be high at once; pin 23 switches the cartridge supply. Measure "
                          "at the slot against GND (pin 12).<br>With a cartridge: switch on pin 23 and A12 (pin 18): "
                          "the ROM then drives the data lines, the reader reads them back (blue = 1, grey = 0); set "
                          "the address with the other address pins."))
        intro.setWordWrap(True)
        self.slot = SlotView()
        self.slot.clicked.connect(self._toggle_pin)
        self.release = QPushButton(tr("All off"))
        self.release.clicked.connect(self._release_lines)
        self.measure_text = QLabel("")
        self.measure_text.setWordWrap(True)
        self.address = QLineEdit()
        self.address.setPlaceholderText("1FFC")
        self.address.setMaxLength(4)
        self.address.setFixedWidth(80)
        self.address.returnPressed.connect(self._fetch_address)
        self.fetch = QPushButton(tr("Fetch"))
        self.fetch.clicked.connect(self._fetch_address)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Address (hex):")))
        row.addWidget(self.address)
        row.addWidget(self.fetch)
        row.addStretch(1)
        row.addWidget(self.release)
        how = QLabel(tr("<b>Show the byte at an address:</b> cartridge in, enter the address in hex and press Fetch "
                        "(switches on the supply, A12 CS and the address pins). Or by hand: pin 23 on, A12 CS (pin "
                        "18) on, then click the address pins; switching an address pin shows the new byte at once. "
                        "A12 CS off: the ROM drives nothing, the value is gone."))
        how.setWordWrap(True)
        layout.addWidget(intro)
        layout.addWidget(how)
        layout.addWidget(self.slot)
        layout.addLayout(row)
        layout.addWidget(self.measure_text)
        layout.addStretch(1)
        return box

    def _fetch_address(self) -> None:
        """Hex address -> supply on, A12 (chip select) and the address pins high; the ROM byte is read back."""
        try:
            addr = int(self.address.text().strip().lstrip("$") or "x", 16) & 0x0FFF | 0x1000
        except ValueError:
            self.measure_text.setText(tr("Enter the address in hex, e.g. 1FFC."))
            return
        pins = {p for p, signal in selftest.SLOT_SIGNALS.items()
                if signal[0] == "A" and addr >> int(signal[1:]) & 1}
        self._apply(pins, True)

    def _toggle_pin(self, pin: int) -> None:
        signal = selftest.SLOT_SIGNALS[pin]
        if signal == "GND":
            return
        high = set(self.slot.high)
        supply = self.slot.supply
        if signal == "+5V":
            supply = not supply
        elif signal[0] == "D" and (18 in high or supply):
            # driving a data line against a cartridge output can destroy it; the firmware also checks the slot
            self.measure_text.setText(tr("Data lines can only be switched with the supply off and an empty slot."))
            return
        else:
            high ^= {pin}
        if 18 in high or supply:
            high = {p for p in high if selftest.SLOT_SIGNALS[p][0] != "D"}
        self._apply(high, supply)

    def _apply(self, high: set, supply: bool) -> None:
        reader = self.window.reader
        if reader is None or getattr(self.window, "busy", False):
            return
        addr = sum(1 << int(selftest.SLOT_SIGNALS[p][1:]) for p in high if selftest.SLOT_SIGNALS[p][0] == "A")
        data = sum(1 << int(selftest.SLOT_SIGNALS[p][1:]) for p in high if selftest.SLOT_SIGNALS[p][0] == "D")
        supply_changes = supply != self.slot.supply

        def job(_w: Worker) -> tuple[Optional[int], Optional[int]]:
            adc = reader.supply(supply) if supply_changes else None  # first, so a read below sees the supply
            return adc, reader.set_lines(addr, data)

        def done(result: tuple[Optional[int], Optional[int]]) -> None:
            adc, read = result
            self.slot.high, self.slot.supply, self.slot.read = high, supply, read
            self.slot.update()
            text = []
            if high and read is None:
                pins = ", ".join(f"{selftest.SLOT_SIGNALS[p]} ({tr('pin')} {p})" for p in sorted(high))
                text.append(tr("<b>High:</b> {pins}. Expect about 5 V at these pins against GND (pin 12) and 0 V at "
                               "every other bus pin. 0 V at a high pin: open connection between Arduino / MCP23017 / "
                               "74HC595 and the slot. 5 V at a low pin: short to a high one.", pins=pins))
            if read is not None:
                text.append(tr("<b>ROM at ${addr}:</b> {byte} = {bits} (D7-D0). Compare with a reading on another "
                               "board or with the ROM file.", addr=f"{addr:04X}", byte=f"{read:02X}",
                               bits=f"{read:08b}"))
                if not supply:
                    text.append(tr("The cartridge supply is off: switch on pin 23 for a valid value."))
                if 18 not in high:
                    text.append(tr("A12 (pin 18) is off: the ROM is not selected and drives nothing. Switch on A12."))
            if adc is not None:
                text.append(tr("Cartridge supply {state}: the reader measures {volts} V behind the BC327.",
                               state=tr("on") if supply else tr("off"), volts=f"{adc * 5 / 1023:.2f}"))
            self.measure_text.setText("<br>".join(text) or tr("All lines released."))

        self.window._run(job, done)

    def _release_lines(self) -> None:
        if self.window.reader is not None and (self.slot.high or self.slot.supply):
            self._apply(set(), False)

    def _confirm_empty_slot(self) -> bool:
        """Step 1 drives the lines with the pull-ups and switches the supply: only with an empty slot."""
        answer = QMessageBox.question(
            self, tr("Board test"),
            tr("Step 1 needs an empty slot. Take the cartridge out of the slot now.\n\nIs the slot empty?"),
            QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        return answer == QMessageBox.Yes

    def run(self, stage: int) -> None:
        reader = self.window.reader
        if reader is None:
            return
        if stage == selftest.EMPTY_SLOT and not self._confirm_empty_slot():
            return
        for b in (self.step1, self.step2):
            b.setEnabled(False)
        self.result.setHtml(tr("Testing..."))

        def failed(_message: str) -> None:
            for b in (self.step1, self.step2):
                b.setEnabled(True)

        self.window._run(lambda _w: reader.selftest(stage), lambda lines: self.show_result(stage, lines))
        self.window._threads[-1][1].failed.connect(failed)

    def show_result(self, stage: int, lines: list[str]) -> None:
        for b in (self.step1, self.step2):
            b.setEnabled(True)
        passed, checks = selftest.parse(lines)
        h = self.window.reader.hello if self.window.reader else None
        head = tr("Step {n}", n=stage) + (f" · {board_title(h.board)} · FW {h.version}" if h else "")
        verdict = tr("PASSED") if passed else tr("FAILED")
        html = [f"<h3>{head}: <span style='color:{'#58c43a' if passed else '#e03c28'}'>{verdict}</span></h3>"]
        text = [f"{head}: {verdict}"]
        for c in checks:
            mark, colour = self.MARKS.get(c.result, ("?", "#8a8a8a"))
            details = " ".join(c.details)
            html.append(f"<p><span style='color:{colour}'><b>{mark}</b></span> <b>{selftest.title(c.id)}</b> "
                        f"<code>{details}</code>" + (f"<br>{selftest.hint(c)}" if selftest.hint(c) else "") + "</p>")
            text.append(f"[{c.result}] {selftest.title(c.id)} {details}".rstrip())
            if selftest.hint(c):
                text.append("    " + selftest.hint(c))
        if passed and stage == selftest.EMPTY_SLOT:
            html.append("<p>" + tr("Board OK. Next: step 2 with a cartridge.") + "</p>")
        self.result.setHtml("".join(html))
        self.report = "\n".join(text)
        self.copy.setEnabled(True)


class MainWindow(QMainWindow):
    def __init__(self, settings: QSettings, demo: bool = False):
        super().__init__()
        self.settings = settings
        self.reader: Optional[Reader] = None
        self.rom: Optional[bytes] = None
        self.scheme = ""
        self.title = ""
        self.cover: Optional[pathlib.Path] = None
        self.library = Library()
        self.gamedb = GameDatabase()
        self._threads: list[tuple[QThread, Worker]] = []
        self.setWindowTitle("Atari 2600 Cart Reader")
        self.resize(980, 680)

        self._build_menu()
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(Banner("ATARI 2600 CART READER"))
        body = QHBoxLayout()
        body.setContentsMargins(12, 8, 12, 12)
        body.addWidget(self._build_side(), 0)
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_cartridge_tab(), tr("Cartridge"))
        self.hex = HexView()
        self.tabs.addTab(self.hex, tr("Hex"))
        self.tabs.addTab(self._build_library_tab(), tr("Library"))
        body.addWidget(self.tabs, 1)
        root.addLayout(body)
        self.setCentralWidget(central)
        self.progress = QProgressBar()
        self.progress.setMaximumWidth(280)
        self.progress.hide()
        self.statusBar().addPermanentWidget(self.progress)

        self._user_disconnected = False  # a reader that appears is connected by itself until the user disconnects
        self._found: dict[str, Hello] = {}  # port -> HELLO of the readers found by detect_readers
        self.refresh_ports(select=DEMO_PORT if demo else self.settings.value("port", ""))
        self._port_timer = QTimer(self, interval=2000, timeout=self._watch_ports)
        self._port_timer.start()
        self.refresh_library()
        self._update_buttons()
        if demo:
            self.connect_reader()
        else:
            QTimer.singleShot(0, lambda: self.detect_readers(auto_connect=True))
        if self.settings.value("check_updates", True, type=bool):
            self.check_updates(quiet=True)

    # ------------------------------------------------------------------ layout
    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu(tr("File"))
        self._action(file_menu, tr("Open ROM..."), self.open_rom)
        self.save_action = self._action(file_menu, tr("Save ROM as..."), self.save_rom_as)
        self.split_action = self._action(file_menu, tr("Split multicart into the collection"), self.split_multicart)
        file_menu.addSeparator()
        self._action(file_menu, tr("Quit"), self.close)
        reader_menu = self.menuBar().addMenu(tr("Reader"))
        self.board_test_action = self._action(reader_menu, tr("Board test..."), self.board_test)
        self.measure_action = self._action(reader_menu, tr("Measure lines..."), lambda: self.board_test(tab=1))
        self._action(reader_menu, tr("Update firmware..."), self.update_firmware)
        settings_menu = self.menuBar().addMenu(tr("Settings"))
        self._action(settings_menu, tr("Settings") + "...", self.edit_settings)
        settings_menu.addSeparator()
        self._action(settings_menu, tr("Clear collection..."), self.clear_library)
        help_menu = self.menuBar().addMenu(tr("Help"))
        self._action(help_menu, tr("Project on GitHub"),
                     lambda: QDesktopServices.openUrl(QUrl(f"https://github.com/{updates.REPO}")))
        self._action(help_menu, tr("Check for updates"), lambda: self.check_updates(quiet=False))
        help_menu.addSeparator()
        self._action(help_menu, tr("About"), self.about)

    def _action(self, menu, text: str, slot) -> QAction:
        action = QAction(text, self)
        action.triggered.connect(slot)
        menu.addAction(action)
        return action

    def _build_side(self) -> QWidget:
        side = QWidget()
        side.setFixedWidth(290)
        layout = QVBoxLayout(side)
        layout.setContentsMargins(0, 0, 0, 0)

        box = QGroupBox(tr("Reader"))
        grid = QGridLayout(box)
        self.ports = QComboBox()
        self.ports.view().setMinimumWidth(380)  # board, firmware and port do not fit into the side bar
        self.ports.currentTextChanged.connect(self.ports.setToolTip)
        refresh = QPushButton("↻")
        refresh.setToolTip(tr("Search for the reader"))
        refresh.setFixedWidth(40)
        refresh.clicked.connect(lambda: self.detect_readers(auto_connect=self.reader is None))
        self.connect_button = QPushButton(tr("Connect"))
        self.connect_button.clicked.connect(self.toggle_connection)
        self.reader_light = Light()
        self.reader_light.set("off", tr("not connected"))
        self.reader_light.setWordWrap(True)
        # board and firmware take up to three lines in the narrow side bar
        self.reader_light.setMinimumHeight(self.reader_light.fontMetrics().lineSpacing() * 3 + 6)
        grid.addWidget(QLabel(tr("Port")), 0, 0)
        grid.addWidget(self.ports, 0, 1)
        grid.addWidget(refresh, 0, 2)
        grid.addWidget(self.connect_button, 1, 0, 1, 3)
        grid.addWidget(self.reader_light, 2, 0, 1, 3)
        layout.addWidget(box)

        box = QGroupBox(tr("Cartridge"))
        grid = QGridLayout(box)
        self.orientation_light = Light()
        self.supply_light = Light()
        self.orientation_light.set("off", tr("Orientation"))
        self.supply_light.set("off", tr("Supply"))
        self.check_button = QPushButton(tr("Check"))
        self.check_button.clicked.connect(self.check_cartridge)
        self.schemes = QComboBox()
        self.schemes.addItem(tr("Auto (2K/4K/F8/F6/F4)"), AUTO)
        self.schemes.addItem(tr("Multicart (next game at power-on)"), MULTICART)
        for name in romlib.SCHEMES:
            self.schemes.addItem(name, name)
        self.read_button = QPushButton(tr("READ"), objectName="primary")
        self.read_button.setMinimumHeight(48)
        self.read_button.clicked.connect(self.read_cartridge)
        self.save_button = QPushButton(tr("SAVE"))
        self.save_button.clicked.connect(self.save_to_library)
        self.play_button = QPushButton(tr("PLAY"))
        self.play_button.clicked.connect(self.play_current)
        grid.addWidget(self.orientation_light, 0, 0, 1, 2)
        grid.addWidget(self.supply_light, 1, 0, 1, 2)
        grid.addWidget(self.check_button, 2, 0, 1, 2)
        grid.addWidget(QLabel(tr("Scheme")), 3, 0, 1, 2)
        grid.addWidget(self.schemes, 4, 0, 1, 2)
        grid.addWidget(self.read_button, 5, 0, 1, 2)
        grid.addWidget(self.save_button, 6, 0)
        grid.addWidget(self.play_button, 6, 1)
        layout.addWidget(box)
        layout.addStretch(1)
        return side

    def _build_cartridge_tab(self) -> QWidget:
        tab = QWidget()
        layout = QHBoxLayout(tab)
        self.cover_label = QLabel(alignment=Qt.AlignCenter)
        self.cover_label.setFixedSize(260, 340)
        self.cover_label.setStyleSheet("background:#1d1510; border:2px solid #2a1a0c;")
        info = QVBoxLayout()
        self.title_label = QLabel(tr("No ROM read yet."), objectName="title", wordWrap=True)
        self.facts = QLabel(objectName="dim", wordWrap=True)
        self.facts.setTextInteractionFlags(Qt.TextSelectableByMouse)
        info.addWidget(self.title_label)
        info.addWidget(self.facts)
        info.addStretch(1)
        layout.addWidget(self.cover_label)
        layout.addLayout(info, 1)
        return tab

    def _build_library_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        self.games = QListWidget()
        self.games.setViewMode(QListWidget.IconMode)
        self.games.setIconSize(QSize(120, 156))
        self.games.setGridSize(QSize(150, 210))
        self.games.setResizeMode(QListWidget.Adjust)
        self.games.setWordWrap(True)
        self.games.itemDoubleClicked.connect(lambda item: self.play_game(item.data(Qt.UserRole)))
        buttons = QHBoxLayout()
        play = QPushButton(tr("Play"))
        play.clicked.connect(lambda: self._with_selected(self.play_game))
        show = QPushButton(tr("Hex"))
        show.clicked.connect(lambda: self._with_selected(self.load_game))
        remove = QPushButton(tr("Remove"))
        remove.clicked.connect(lambda: self._with_selected(self.remove_game))
        for b in (play, show, remove):
            buttons.addWidget(b)
        buttons.addStretch(1)
        layout.addWidget(self.games)
        layout.addLayout(buttons)
        return tab

    # ------------------------------------------------------------------ helpers
    def _run(self, job: Callable[[Worker], object], done: Callable[[object], None], busy: bool = True) -> None:
        thread = QThread()
        worker = Worker(job, done)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.progress.connect(self._on_progress)
        if busy:
            for signal in (worker.done, worker.failed):
                signal.connect(self._end_busy)
            self._set_busy(True)
        worker.done.connect(self._dispatch)
        worker.failed.connect(self._on_error)
        for signal in (worker.done, worker.failed):
            signal.connect(thread.quit)
        thread.finished.connect(self._cleanup)
        self._threads.append((thread, worker))
        thread.start()

    def _dispatch(self, payload: tuple) -> None:
        callback, result = payload
        callback(result)

    def _cleanup(self) -> None:
        thread = self.sender()
        thread.wait()  # "finished" arrives before the thread has fully stopped; dropping it earlier aborts Qt
        self._threads = [(t, w) for t, w in self._threads if t is not thread]

    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        if busy:  # running at once, even before the first progress step arrives: 0/0 = moving bar
            self.progress.setRange(0, 0)
            self.progress.show()
        else:
            self.progress.hide()
        self._update_buttons()

    def _end_busy(self, *_):
        self._progress_text = None
        self._set_busy(False)

    def _on_progress(self, done: int, total: int) -> None:
        self.progress.show()
        self.progress.setMaximum(total)
        self.progress.setValue(done)
        text = getattr(self, "_progress_text", None)
        if text == MULTICART:
            text = tr("Reading game {n}...", n=done)
        self.statusBar().showMessage(text or tr("Reading {done} of {total} bytes", done=done, total=total))

    def _on_error(self, message: str) -> None:
        message = tr(message)
        self.statusBar().showMessage(message)
        QMessageBox.warning(self, tr("Error"), message)

    def _update_buttons(self) -> None:
        busy = getattr(self, "busy", False)
        connected = self.reader is not None
        for b in (self.check_button, self.read_button):
            b.setEnabled(connected and not busy)
        for b in (self.save_button, self.play_button):
            b.setEnabled(self.rom is not None and not busy)
        self.save_action.setEnabled(self.rom is not None)
        self.split_action.setEnabled(self.rom is not None and (self.scheme or "").endswith("IN1") and not busy)
        self.connect_button.setEnabled(not busy)
        self.board_test_action.setEnabled(self.reader is not None and not busy)
        self.measure_action.setEnabled(self.reader is not None and not busy)
        self.connect_button.setText(tr("Disconnect") if connected else tr("Connect"))

    # ------------------------------------------------------------------ reader
    def refresh_ports(self, select: str = "") -> None:
        """Fills the port list: readers found by detect_readers first, then other USB serial ports, then the demo."""
        try:
            ports = list_ports()
        except Exception:  # serial.tools may fail on exotic systems; the demo port still works
            ports = []
        self._port_list = ports
        show_all = self.settings.value("show_all_ports", False, type=bool)
        found = [p for p in ports if p.device in self._found]
        others = [p for p in ports if p.device not in self._found and (p.key or show_all)]
        self.ports.clear()
        for port in found:
            h = self._found[port.device]
            self.ports.addItem(f"{board_title(h.board)} · FW {h.version} – {port.device}", port.device)
        for port in others:
            label = port.device if port.description == port.device else f"{port.device} – {port.description}"
            self.ports.addItem(label, port.device)
        self.ports.addItem(tr("Demo cartridge"), DEMO_PORT)
        index = self.ports.findData(select)
        if index < 0:  # renamed after a reset (ttyUSB0 -> ttyUSB1): find the same reader by its USB id
            key = self.settings.value("port_key", "")
            same = [p.device for p in ports if key and p.key == key]
            index = self.ports.findData(same[0]) if same else 0
        self.ports.setCurrentIndex(index)

    def detect_readers(self, auto_connect: bool) -> None:
        """Asks every USB serial port for HELLO; connects by itself when one reader answers (or the last one used)."""
        if getattr(self, "busy", False):
            return
        try:
            ports = list_ports()
        except Exception:
            ports = []
        connected = self.settings.value("port", "") if self.reader else None
        ports = [p for p in ports if p.device != connected]  # the open port cannot be opened a second time
        if not any(p.key for p in ports):
            self._detected([], auto_connect)
            return
        if self.reader is None:
            self.reader_light.set("off", tr("searching for the reader..."))
        self._progress_text = tr("Searching for the reader...")
        self._run(lambda _w: detect(ports), lambda found: self._detected(found, auto_connect))

    def _detected(self, found: list, auto_connect: bool) -> None:
        connected = self.settings.value("port", "") if self.reader else None
        self._found = {d: h for d, h in self._found.items() if d == connected}
        self._found.update({f.port.device: f.reader.hello for f in found})
        key = self.settings.value("port_key", "")
        chosen = [f for f in found if key and f.port.key == key] or (found if len(found) == 1 else [])
        adopt = chosen[0] if auto_connect and self.reader is None and chosen else None
        for f in found:
            if f is not adopt:
                f.reader.close()
        self.refresh_ports(adopt.port.device if adopt else (connected or self.ports.currentData()))
        if adopt:
            self._connected(adopt.reader, adopt.port.device)
        elif self.reader is None:
            if found:
                self.reader_light.set("off", tr("{count} readers found: choose one and connect", count=len(found)))
            else:
                self.reader_light.set("bad", tr("no reader found: plug it in and press ↻"))
        self._update_buttons()

    def _watch_ports(self) -> None:
        """Every 2 s: notice a reader that vanished, and look for one when a serial port appears."""
        if getattr(self, "busy", False):
            return
        try:
            ports = list_ports()
        except Exception:
            return
        before = [p.device for p in getattr(self, "_port_list", [])]
        if [p.device for p in ports] == before:
            return
        current = self.settings.value("port", "")
        if self.reader is not None and current != DEMO_PORT and current not in [p.device for p in ports]:
            self.reader.close()
            self.reader = None
            self.reader_light.set("off", tr("not connected"))
        self._found = {d: h for d, h in self._found.items() if d in [p.device for p in ports]}
        self.refresh_ports(current if self.reader else self.ports.currentData())
        if self.reader is None and any(p.device not in before for p in ports):
            self.detect_readers(auto_connect=not self._user_disconnected)
        self._update_buttons()

    def toggle_connection(self) -> None:
        if self.reader:
            self._user_disconnected = True
            self.reader.close()
            self.reader = None
            self.reader_light.set("off", tr("not connected"))
            self._update_buttons()
        else:
            self.connect_reader()

    def connect_reader(self) -> None:
        port = self.ports.currentData()

        def job(_w: Worker) -> Reader:
            if port == DEMO_PORT:
                reader = Reader(SimulatedSerial(SimulatedCartridge(build_demo_rom())))
                reader.connect()
                return reader
            return Reader.open(port)

        self._run(job, lambda reader: self._connected(reader, port))

    def _connected(self, reader: Reader, port: str) -> None:
        self.reader = reader
        self._user_disconnected = False
        self.settings.setValue("port", port)
        key = [p.key for p in getattr(self, "_port_list", []) if p.device == port]
        if key and key[0]:
            self.settings.setValue("port_key", key[0])
        h = reader.hello
        if port != DEMO_PORT and port not in self._found:
            self._found[port] = h
            self.refresh_ports(port)
        self.reader_light.set("ok", tr("connected: {board}, firmware {version}", board=board_title(h.board),
                                       version=h.version))
        names = [s.name for s in reader.schemes()]
        current = self.schemes.currentData()
        self.schemes.clear()
        self.schemes.addItem(tr("Auto (2K/4K/F8/F6/F4)"), AUTO)
        self.schemes.addItem(tr("Multicart (next game at power-on)"), MULTICART)
        for n in names:
            self.schemes.addItem(n, n)
        self.schemes.setCurrentIndex(max(0, self.schemes.findData(current)))
        if port == DEMO_PORT:
            self.statusBar().showMessage(tr("Demo mode: simulated reader with a demo cartridge"))
        self._update_buttons()
        self.check_cartridge()
        if port != DEMO_PORT and self.settings.value("check_updates", True, type=bool):
            self.check_updates(quiet=True, firmware_only=True)  # now the firmware version is known
        self._offer_board_test(f"{key[0]}|{h.board}" if key and key[0] else "")

    def _offer_board_test(self, key: str) -> None:
        """Once per Arduino (USB id) and board type: offers the board test, without blocking the window.

        The board type comes from the firmware, so the same Arduino on another shield (flashed for it) counts as new.
        """
        tested = [k for k in self.settings.value("offered_board_test", "").split(";") if k]
        if not key or key in tested:
            return
        self.settings.setValue("offered_board_test", ";".join(tested + [key]))
        box = QMessageBox(QMessageBox.Question, tr("Board test"),
                          tr("A board this program has not seen before is connected. Run the board test now?"),
                          QMessageBox.Yes | QMessageBox.No, self)
        box.buttonClicked.connect(lambda button: box.standardButton(button) == QMessageBox.Yes and self.board_test())
        box.open()

    def board_test(self, tab: int = 0) -> None:
        if self.reader:
            BoardTestDialog(self, tab).exec()

    def check_cartridge(self) -> None:
        reader = self.reader

        def done(status) -> None:
            if status.orientation_ok:
                self.orientation_light.set("ok", f"{tr('Orientation')}: {tr('ok')}")
                volts = (status.supply or 0) * 5 / 1023
                self.supply_light.set("ok" if (status.supply or 0) >= 900 else "bad",
                                      f"{tr('Supply')}: {volts:.2f} V")
            else:
                self.orientation_light.set("bad", tr("reversed: turn the cartridge round"))
                self.supply_light.set("off", f"{tr('Supply')}: {tr('off')}")

        self._run(lambda w: reader.status(), done)

    def read_cartridge(self) -> None:
        reader = self.reader
        choice = self.schemes.currentData()
        download = self.settings.value("download_titles", True, type=bool)

        def job(w: Worker):
            progress = lambda d, t: w.progress.emit(d, t)
            if choice == MULTICART:
                games = multicart.read_all(reader, progress=lambda n, t: w.progress.emit(n, t))
                try:
                    known = self.gamedb.titles(download)
                except OSError:
                    known = {}
                data, title = multicart.assemble(games, known)
                scheme = multicart.scheme(games)
                cover = self.gamedb.cover(title, download) if title else None
                return data, scheme, title, cover
            if choice == AUTO:
                found = romlib.detect(reader.dump(romlib.PROBE_SCHEME, progress=progress))
                scheme, data = found.scheme, found.rom
            else:
                scheme, data = choice, reader.dump(choice, progress=progress)
            title = self.gamedb.title(romlib.md5(data), download)
            cover = self.gamedb.cover(title, download) if title else None
            return data, scheme, title, cover

        self._progress_text = MULTICART if choice == MULTICART else None
        def done(result) -> None:
            self.show_rom(*result)
            data, title = result[0], result[2]
            if choice != MULTICART and not title and len(data) <= 0x1000 and download:
                self._suggest_multicart()

        self._run(job, done)

    def _suggest_multicart(self) -> None:
        """An unknown 2K/4K game is often one game of a multicart that switches games at every power-on."""
        box = QMessageBox(QMessageBox.Question, tr("unknown game"),
                          tr("The game is not in the game list. If this is a multicart (e.g. 32 in 1), the reader "
                             "only sees the game that is active right now. Read all games of the multicart?"),
                          parent=self)
        read_all = box.addButton(tr("Read as multicart"), QMessageBox.AcceptRole)
        box.addButton(QMessageBox.Close)
        box.exec()
        if box.clickedButton() is read_all:
            self.schemes.setCurrentIndex(self.schemes.findData(MULTICART))
            self.read_cartridge()

    def show_rom(self, data: bytes, scheme: str, title: Optional[str], cover: Optional[pathlib.Path]) -> None:
        self.rom, self.scheme, self.cover = data, scheme, cover
        if not title and self.ports.currentData() == DEMO_PORT and data == build_demo_rom():
            title = tr("Demo cartridge")
        self.title = title or tr("unknown game")
        self.title_label.setText(self.title)
        md5 = romlib.md5(data)
        self.facts.setText(
            f"{tr('Scheme')}: {scheme}<br>{tr('Size')}: {len(data)} bytes ({len(data) // 1024}K)<br>"
            f"MD5: {md5}<br>Reset: ${romlib.reset_vector(data):04X}"
            + (f"<br><br><b>{tr('Multicart: in Stella, Ctrl+R starts the next game.')}</b>"
               if scheme.endswith("IN1") else ""))
        pixmap = QPixmap(str(cover)) if cover else QPixmap()
        if pixmap.isNull():
            self.cover_label.setPixmap(QPixmap())
            self.cover_label.setText("🕹")
            self.cover_label.setStyleSheet("background:#1d1510; border:2px solid #2a1a0c; font-size:72pt;")
        else:
            self.cover_label.setPixmap(pixmap.scaled(self.cover_label.size(), Qt.KeepAspectRatio,
                                                     Qt.SmoothTransformation))
        self.hex.set_data(data)
        self.statusBar().showMessage(tr("Read {size} bytes, scheme {scheme}", size=len(data), scheme=scheme))
        self.tabs.setCurrentIndex(0)
        self._update_buttons()

    # ------------------------------------------------------------------ files, library, emulator
    def open_rom(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("Open ROM..."), "", "ROM (*.a26 *.bin);;* (*)")
        if not path:
            return
        data = pathlib.Path(path).read_bytes()
        scheme = {2048: "2K", 4096: "4K", 8192: "F8", 16384: "F6", 32768: "F4", 65536: "32IN1"}.get(len(data), "4K")
        title = self.gamedb.title(romlib.md5(data), download=False) or pathlib.Path(path).stem
        self.show_rom(data, scheme, title, self.gamedb.cover(title, download=False))

    def save_rom_as(self) -> None:
        if self.rom is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("Save ROM as..."), f"{self.title}.a26", "ROM (*.a26 *.bin)")
        if path:
            pathlib.Path(path).write_bytes(self.rom)

    def save_to_library(self) -> None:
        if self.rom is None:
            return
        self.library.add(self.rom, self.title, self.scheme, self.cover)
        self.refresh_library()
        self.statusBar().showMessage(tr("Saved to the collection: {title}", title=self.title))

    def split_multicart(self) -> None:
        """Saves every game of a multicart on its own, named from the game list where its MD5 is listed."""
        if self.rom is None or not (self.scheme or "").endswith("IN1"):
            return
        image, image_scheme, image_title = self.rom, self.scheme, self.title
        download = self.settings.value("download_titles", True, type=bool)

        def job(w: Worker):
            try:
                known = self.gamedb.titles(download)
            except OSError:
                known = {}
            games = multicart.split(image, image_scheme)
            found = []
            for n, (game, title) in enumerate(multicart.identify(games, known), 1):
                name = title or tr("{title}, game {n}", title=image_title, n=n)
                cover = self.gamedb.cover(title, download) if title else None
                found.append((game, name, "2K" if len(game) == 0x800 else "4K", cover, bool(title)))
                w.progress.emit(n, len(games))
            return found

        self._progress_text = tr("Splitting the multicart...")
        def done(found) -> None:
            for game, name, scheme, cover, _ in found:
                self.library.add(game, name, scheme, cover)
            self.refresh_library()
            self.statusBar().showMessage(tr("{count} games saved, {known} of them found in the game list",
                                            count=len(found), known=sum(1 for f in found if f[4])))

        self._run(job, done)

    def refresh_library(self) -> None:
        self.games.clear()
        for game in self.library.games():
            cover = game.cover or self.gamedb.cover(game.title, download=False)  # found after saving
            pixmap = QPixmap(str(cover)) if cover else QPixmap()
            item = QListWidgetItem(QIcon(pixmap) if not pixmap.isNull() else QIcon(), game.title)
            item.setData(Qt.UserRole, game)
            item.setToolTip(f"{game.title}\n{game.scheme}, {game.saved}")
            self.games.addItem(item)

    def _with_selected(self, action: Callable[[Game], None]) -> None:
        item = self.games.currentItem()
        if item:
            action(item.data(Qt.UserRole))

    def load_game(self, game: Game) -> None:
        cover = pathlib.Path(game.cover) if game.cover else None
        self.show_rom(self.library.rom(game), game.scheme, game.title, cover)
        self.tabs.setCurrentWidget(self.hex)

    def remove_game(self, game: Game) -> None:
        if QMessageBox.question(self, tr("Remove"), tr("Remove {title} from the collection?", title=game.title)) \
                == QMessageBox.Yes:
            self.library.remove(game)
            self.refresh_library()

    def play_game(self, game: Game) -> None:
        self._play(self.library.rom(game), game.scheme, game.title)

    def play_current(self) -> None:
        if self.rom is not None:
            self._play(self.rom, self.scheme, self.title)

    def _play(self, data: bytes, scheme: str, title: str) -> None:
        stella = emulator.find_stella(self.settings.value("stella", ""))
        if not stella:
            self._on_error(tr("Stella not found: set its path in the settings."))
            return
        try:
            emulator.launch(data, scheme, title, stella)
            if scheme.endswith("IN1"):
                self.statusBar().showMessage(tr("Multicart: in Stella, Ctrl+R starts the next game."))
        except (OSError, RuntimeError) as e:
            self._on_error(str(e))

    # ------------------------------------------------------------------ settings, updates
    def clear_library(self) -> None:
        count = len(self.library.games())
        if not count:
            QMessageBox.information(self, tr("Clear collection"), tr("The collection is empty."))
            return
        answer = QMessageBox.warning(
            self, tr("Clear collection"),
            tr("Delete all {count} games and their ROM files from the collection? This cannot be undone.",
               count=count),
            QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        if answer == QMessageBox.Yes:
            self.library.clear()
            self.refresh_library()

    def edit_settings(self) -> None:
        if SettingsDialog(self.settings, self).exec():
            self.refresh_ports(self.ports.currentData())

    def check_updates(self, quiet: bool, firmware_only: bool = False) -> None:
        board = self.reader.hello.board if self.reader else None
        firmware = self.reader.hello.version if self.reader else None
        port = self.settings.value("port", "")

        def done(release) -> None:
            if release is None:
                if not quiet:
                    QMessageBox.information(self, tr("Check for updates"), tr("No release found on GitHub."))
                return
            notes = []
            if not firmware_only and updates.newer(release.version, __version__):
                notes.append(tr("Version {version} is available.", version=release.version))
            if board and firmware and updates.firmware_asset(release, board) and \
                    updates.newer(release.version, firmware):
                notes.append(tr("Firmware {version} is available for your reader.", version=release.version))
            if not notes:
                if not quiet:
                    QMessageBox.information(self, tr("Check for updates"), tr("Everything is up to date."))
                return
            box = QMessageBox(QMessageBox.Information, tr("Check for updates"), "\n".join(notes), parent=self)
            flash_now = None
            if board and firmware and updates.firmware_asset(release, board) and \
                    updates.newer(release.version, firmware):
                flash_now = box.addButton(tr("Update firmware now"), QMessageBox.AcceptRole)
            open_page = box.addButton(tr("Open download page"), QMessageBox.AcceptRole)
            box.addButton(QMessageBox.Close)
            box.exec()
            if flash_now is not None and box.clickedButton() is flash_now:
                self._flash(port, board, "")
            elif box.clickedButton() is open_page:
                QDesktopServices.openUrl(QUrl(release.url))

        self._run(lambda w: updates.latest_release(), done, busy=False)

    def update_firmware(self) -> None:
        port = self.ports.currentData()
        if port == DEMO_PORT:
            return
        board = self.reader.hello.board if self.reader else None
        boards = list(bootloader.TARGETS)
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("Update firmware..."))
        form = QFormLayout(dialog)
        board_box = QComboBox()
        board_box.addItems(boards)
        if board in boards:
            board_box.setCurrentText(board)
        hex_path = QLineEdit(placeholderText=tr("empty = latest firmware from GitHub"))
        browse = QPushButton("...")
        browse.clicked.connect(lambda: hex_path.setText(
            QFileDialog.getOpenFileName(dialog, tr("Firmware file (.hex)"), "", "HEX (*.hex)")[0] or hex_path.text()))
        row = QHBoxLayout()
        row.addWidget(hex_path)
        row.addWidget(browse)
        form.addRow(tr("Board"), board_box)
        form.addRow(tr("Firmware file (.hex)"), row)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec() != QDialog.Accepted:
            return
        self._flash(port, board_box.currentText(), hex_path.text())

    def _flash(self, port: str, board: str, hex_file: str) -> None:
        if self.reader:
            self.toggle_connection()  # the upload needs the port; it resets the board into its bootloader

        def job(w: Worker) -> str:
            path = pathlib.Path(hex_file) if hex_file else None
            if path is None:
                release = updates.latest_release()
                url = updates.firmware_asset(release, board) if release else None
                if not url:
                    raise RuntimeError(tr("No firmware for {board} in the latest GitHub release.", board=board))
                path = updates.download(url)
            bootloader.flash(path.read_text(), port, board,
                             lambda phase, done, total: w.progress.emit(done, total))
            return ""

        def done(_log: str) -> None:
            self.statusBar().showMessage(tr("Firmware uploaded."))
            self.connect_reader()

        self._progress_text = tr("Uploading firmware...")
        self._run(job, done)

    def about(self) -> None:
        url = f"https://github.com/{updates.REPO}"
        if self.reader:
            h = self.reader.hello
            firmware = tr("{version} on {board}", version=h.version, board=board_title(h.board))
        else:
            firmware = tr("not connected")
        QMessageBox.about(self, tr("About"),
                          "<b>Atari 2600 Cart Reader</b><br>"
                          + tr("Reads Atari 2600 cartridges with an Arduino shield, including bankswitched games "
                               "and multicarts, keeps them in a collection and plays them in Stella.") + "<br><br>"
                          + f"{tr('Program')}: {__version__}<br>{tr('Firmware')}: {firmware}<br><br>"
                          f"GitHub: <a href='{url}'>{url}</a><br>"
                          "Stefan Fambach (SteFam), <a href='https://www.fambach.net'>www.fambach.net</a><br>"
                          "GPLv3 · Press Start 2P font: SIL OFL 1.1<br>"
                          "Game titles and covers: libretro-database / libretro-thumbnails")

    def closeEvent(self, event) -> None:
        for thread, _worker in list(self._threads):
            thread.wait(10000)  # a running search holds ports open; a QThread destroyed while running aborts Qt
        if self.reader:
            self.reader.close()
        super().closeEvent(event)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="acr")
    parser.add_argument("--demo", action="store_true", help="simulated reader with a demo cartridge")
    parser.add_argument("--screenshot", help=argparse.SUPPRESS)
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    app = QApplication(sys.argv[:1])
    app.setOrganizationName("SteFam")
    app.setApplicationName("AtariCartReader")
    settings = QSettings()
    set_language(settings.value("language", "en"))
    load_fonts()
    app.setStyleSheet(QSS)
    window = MainWindow(settings, demo=args.demo)
    window.show()
    if args.screenshot:
        from PySide6.QtCore import QTimer

        def shoot() -> None:
            if window.rom is None and window.reader is not None and not getattr(window, "busy", False):
                window.read_cartridge()
            if window.rom is not None and not getattr(window, "busy", False):
                window.grab().save(args.screenshot)
                app.quit()
            else:
                QTimer.singleShot(300, shoot)

        QTimer.singleShot(500, shoot)
    return app.exec()
