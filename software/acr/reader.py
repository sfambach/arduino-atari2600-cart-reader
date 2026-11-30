"""Serial protocol 1 of the AtariCartReader firmware (see firmware/AtariCartReader/AtariCartReader.ino)."""
from __future__ import annotations

import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Callable, Optional, Protocol

BAUD = 115200  # must match SERIAL_BAUD in firmware/AtariCartReader/config.h
PROTOCOL = 1
CHUNK = 256

# BOARD_NAME of firmware/AtariCartReader/config.h -> board as printed on the PCB
BOARDS = {
    "MEGA": "Mega 2560 shield",
    "UNO": "Uno shield (74HC595)",
    "UNO_MCP23017": "Uno shield (MCP23017)",
    "NANO": "Nano carrier (74HC595)",
    "NANO_MCP23017": "Nano carrier (MCP23017)",
}


def board_title(board: str) -> str:
    return BOARDS.get(board, board)


class ReaderError(Exception):
    """The reader answered with an error, did not answer, or sent damaged data."""


class SerialLike(Protocol):
    timeout: Optional[float]

    def write(self, data: bytes) -> int: ...
    def readline(self) -> bytes: ...
    def read(self, size: int) -> bytes: ...
    def close(self) -> None: ...
    def reset_input_buffer(self) -> None: ...


@dataclass
class Hello:
    version: str
    board: str
    protocol: int


@dataclass
class Status:
    data_bits: int
    orientation_ok: bool
    supply: Optional[int]  # ADC counts (0-1023), None when the supply stayed off


@dataclass
class Scheme:
    name: str
    kb: int


@dataclass
class Port:
    device: str
    description: str
    key: str  # USB id + serial number: finds the same reader again when the system renames its port


@dataclass
class Found:
    port: Port
    reader: "Reader"  # still open: connecting again would reset the Arduino a second time


def list_ports() -> list[Port]:
    from serial.tools import list_ports as lp
    result = []
    for p in lp.comports():
        key = f"{p.vid:04X}:{p.pid:04X}:{p.serial_number or ''}" if p.vid is not None else ""
        result.append(Port(p.device, p.description or p.device, key))
    return result


class Reader:
    def __init__(self, port: SerialLike):
        self.port = port
        self.hello: Optional[Hello] = None

    @classmethod
    def open(cls, name: str, baud: int = BAUD) -> "Reader":
        import serial
        reader = cls(serial.Serial(name, baud, timeout=3))
        try:
            reader.connect()
        except BaseException:
            reader.close()
            raise
        return reader

    def connect(self) -> Hello:
        # Opening the port resets most Arduinos; the firmware then prints READY and HELLO by itself.
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            line = self._readline(allow_empty=True)
            if line.startswith("HELLO"):
                self.hello = self._parse_hello(line)
                return self.hello
            if not line:
                break
        self.port.reset_input_buffer()
        self._send("H")
        try:
            self.hello = self._parse_hello(self._expect("HELLO"))
        except ReaderError as e:
            raise ReaderError(f"the reader does not answer HELLO ({e}): firmware older than 0.2.0? "
                              "Upload the current firmware.") from e
        return self.hello

    @staticmethod
    def _parse_hello(line: str) -> Hello:
        parts = line.split()
        if len(parts) < 5:
            raise ReaderError(f"unexpected answer: {line}")
        hello = Hello(version=parts[2], board=parts[3], protocol=int(parts[4]))
        if hello.protocol != PROTOCOL:
            raise ReaderError(f"firmware speaks protocol {hello.protocol}, this program {PROTOCOL}: update the firmware")
        return hello

    def close(self) -> None:
        self.port.close()

    def _send(self, line: str) -> None:
        self.port.write((line + "\n").encode("ascii"))

    def _readline(self, allow_empty: bool = False) -> str:
        raw = self.port.readline()
        if not raw and not allow_empty:
            raise ReaderError("no answer from the reader")
        return raw.decode("ascii", errors="replace").strip()

    def _expect(self, prefix: str) -> str:
        while True:
            line = self._readline()
            if line.startswith("ERR"):
                raise ReaderError(line[3:].strip() or "error")
            if line.startswith(prefix):
                return line

    def status(self) -> Status:
        self._send("S")
        parts = self._expect("STATUS").split()
        supply = int(parts[3])
        return Status(int(parts[1], 16), parts[2] == "ok", None if supply < 0 else supply)

    def selftest(self, stage: int) -> list[str]:
        """Runs the board self-test (1 = empty slot, 2 = cartridge); the raw TEST lines and END, see selftest.py."""
        old, self.port.timeout = self.port.timeout, 15  # the supply test waits up to OFF_TIMEOUT_MS
        try:
            self._send(f"T {stage}")
            lines = []
            while True:
                line = self._readline()
                if line.startswith("ERR"):
                    raise ReaderError(line[3:].strip() + ": firmware older than 0.2.4? Update the firmware.")
                lines.append(line)
                if line.startswith("END"):
                    return lines
        finally:
            self.port.timeout = old

    def set_lines(self, addr: int, data: int) -> Optional[int]:
        """The address / data lines whose bit is set high, all others low; 0, 0 releases them. With A12 high the
        cartridge ROM is selected: the data lines are released and the byte it drives is returned (else None)."""
        self._send(f"M {addr:X} {data:X}")
        try:
            parts = self._expect("LINES").split()
            return int(parts[4], 16) if len(parts) > 4 and parts[3] == "READ" else None
        except ReaderError as e:
            if str(e) == "cmd":
                raise ReaderError("the firmware does not know this command: update it to 0.2.8 or later") from e
            raise

    def supply(self, on: bool) -> int:
        """Cartridge supply on / off by hand (reference for measuring); returns the sense reading (ADC counts)."""
        self._send("V 1" if on else "V 0")
        try:
            return int(self._expect("SUPPLY").split()[2])
        except ReaderError as e:
            if str(e) == "cmd":
                raise ReaderError("the firmware does not know this command: update it to 0.2.8 or later") from e
            raise

    def schemes(self) -> list[Scheme]:
        self._send("L")
        result = []
        while True:
            line = self._readline()
            if line == "END":
                return result
            if line.startswith("ERR"):
                raise ReaderError(line[3:].strip())
            name, size = line.split()
            result.append(Scheme(name, int(size.rstrip("K"))))

    def dump(self, scheme: str, kb: Optional[int] = None,
             progress: Optional[Callable[[int, int], None]] = None) -> bytes:
        self._send(f"D {scheme} {kb}" if kb else f"D {scheme}")
        size = int(self._expect("OK").split()[1])
        data = bytearray()
        while len(data) < size:
            chunk = self.port.read(min(CHUNK, size - len(data)))
            if not chunk:
                raise ReaderError(f"only {len(data)} of {size} bytes received")
            data += chunk
            if progress:
                progress(len(data), size)
        crc = int(self._expect("CRC").split()[1], 16)
        if crc != zlib.crc32(data):
            raise ReaderError("checksum wrong, please read again")
        return bytes(data)


def detect(ports: list[Port], opener: Optional[Callable[[str], "Reader"]] = None) -> list[Found]:
    """Asks every USB serial port at the same time for HELLO; returns the readers that answered, still open.

    Ports without a USB id (/dev/ttyS*, built-in COM ports) are skipped: a reader always sits behind USB.
    """
    opener = opener or Reader.open
    candidates = [p for p in ports if p.key]

    def probe(port: Port) -> Optional[Found]:
        try:
            return Found(port, opener(port.device))
        except Exception:  # busy, no permission, another device, old firmware: not a reader we can use
            return None

    if not candidates:
        return []
    with ThreadPoolExecutor(max_workers=len(candidates)) as pool:
        return [f for f in pool.map(probe, candidates) if f]
