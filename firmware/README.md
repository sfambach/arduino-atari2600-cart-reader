# Firmware

`AtariCartReader/` is the Arduino sketch. Board type and version end up in the firmware and are reported to the
PC program in the `HELLO` line (`HELLO AtariCartReader <version> <board> 1`); the program shows them and picks
the matching firmware for updates.

| Setting | Where |
|---|---|
| Board | Arduino IDE: one `#define BOARD_...` at the top of `AtariCartReader/config.h`. Makefile: `BOARD=...` (overrides config.h) |
| Version | `AtariCartReader/version.h` (`FW_VERSION`, same as `__version__` of the PC program). Makefile: `VERSION=...` |

Board self-test: `T 1` (empty slot) and `T 2` (known good cartridge), `M <addr> <data>` / `V 1|0` for measuring lines and the supply by hand (with A12 set in `<addr>` the data lines are released and the byte the ROM drives comes back as `LINES <addr> 0 READ <byte>`), see `AtariCartReader/selftest.h`; the
PC program shows it under *Reader → Board test...* with the probable cause of each failure.

Boards: `MEGA`, `UNO`, `UNO_MCP23017`, `NANO`, `NANO_MCP23017` (see `config.h`).

## Flashing

**Easiest:** PC program, menu *Reader → Update firmware...*: takes the `.hex` for the connected board from the
latest [release](https://github.com/sfambach/arduino-atari2600-cart-reader/releases) (or a local `.hex`) and
uploads it through the Arduino bootloader. After connecting, a newer firmware is offered by itself.

**Arduino IDE:** open `AtariCartReader/AtariCartReader.ino`, select the board in `config.h`, choose the IDE
board (Uno, Nano or Mega 2560) and upload.

**Console / Makefile** (Linux, macOS; needs `make` and [arduino-cli](https://arduino.github.io/arduino-cli/) with `arduino-cli core install arduino:avr`; `make` says how to install them if they are missing). `make upload` shows the avrdude progress bars (writing, reading), verifies the upload, prints «Upload OK» and then asks the reader for its `HELLO` (`tools/hello.py`, needs pyserial; the venv in `software/` is used if it exists):

```
cd firmware
make                                             # help
make hex BOARD=UNO_MCP23017                      # -> build/AtariCartReader-UNO_MCP23017.hex
make upload BOARD=UNO_MCP23017 PORT=/dev/ttyUSB0 # build, upload, verify, then ask the reader (HELLO)
make all                                         # every board
make hex BOARD=NANO VERSION=0.2.4                # other version than version.h
make upload BOARD=NANO PORT=/dev/ttyUSB0 SKETCH=01_bus_test   # a test sketch from ../test
make ports                                       # serial ports and recognised boards
make check PORT=/dev/ttyUSB0                     # which firmware and board answer (HELLO)
```

Nano clones with the old bootloader: `make upload` tries the new bootloader first and, if that fails, the old
one (57600 baud, `cpu=atmega328old`) by itself. In the IDE choose "Nano (Old Bootloader)".
