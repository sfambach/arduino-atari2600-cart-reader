# Atari 2600 Cartridge Reader

Arduino firmware and a PC program (Windows, Linux) for dumping Atari 2600 cartridges, including bankswitched games, and playing them in Stella.

Project page: https://www.fambach.net/ (Retro Projekt – Atari 2600 ROM einlesen)

## Repository layout

| Folder | Content |
|---|---|
| [`firmware/`](firmware/) | Arduino firmware (`AtariCartReader`) |
| [`hardware/`](hardware/) | boards (KiCad, Gerber, BOM), drawings, generator, wish list for the next revision |
| [`3d-print/`](3d-print/) | 3D-printed parts (cartridge guide) |
| [`test/`](test/) | test sketches for a freshly built board |
| [`software/`](software/) | PC program with GUI: read, save, hex view, game collection, Stella start, updates |
| [`tools/`](tools/) | small PC tools (`dump.py`, `sync_config.py`) |

## Boards

| Board | Address bus | Data bus |
|---|---|---|
| Arduino Mega 2560 | A0-A7 = PA0-PA7, A8-A12 = PC0-PC4 | D0-D7 = PL0-PL7 |
| Arduino Uno / Nano | 2 × 74HC595 on SPI (MOSI D11, SCK D13, latch A2): U1 = A0-A7, U2 = A8-A12 | D0-D7 = D2-D9 |
| Uno / Nano, MCP23017 boards | MCP23017 (I2C 0x20): GPA0-7 = A0-A7, GPB0-4 = A8-A12; `#define BOARD_UNO_MCP23017` / `BOARD_NANO_MCP23017` in `config.h` | D0-D7 = D2-D9 |

Cartridge slot: pin 23 = switched +5 V (BC327, LOW on D10 for Uno/Nano, D8 for Mega; sense on A0), pins 12 and 24 = GND. Read button on A1; reset button on the Arduino RESET line (Uno and Mega shields).

Boards (THT, KiCad) for Uno, Mega and Nano, plus MCP23017 variants for Uno and Nano: [`hardware/`](hardware/).

| Board | Status |
|---|---|
| Uno shield MCP23017, revision 1.2 | **tested** (2026-11-15): bus, supply, orientation check, reading 2K/4K/F8 and a 32-in-1 multicart, firmware upload from the PC program |
| Mega shield | **tested** (2026-11-29): board test steps 1 and 2, measuring lines, reading (after tinning the slot pins, see below) |
| Nano carrier (74HC595) | **tested** (2026-11-30): board test steps 1 and 2, reading (after turning the BC327 round, see below) |
| Nano carrier MCP23017 | **tested** (2026-11-30): reading 4K (Bobby Is Going Home) |
| Uno shield (74HC595) | **tested** (2026-11-30): board test steps 1 and 2, reading (D4/D7 always 1 came from a poor socket-header contact, see below) |

Firmware: select the board at the top of `firmware/AtariCartReader/config.h` (one `#define BOARD_...`); the same file is copied into the test sketches with `tools/sync_config.py`. Board type and firmware version can also be set at build time, see [`firmware/README.md`](firmware/README.md); the firmware reports both to the PC program (`HELLO`).

## Bankswitching

| Scheme | Size | Status |
|---|---|---|
| 2K, 4K | 2/4 KB | |
| F8, F6, F4 (+SC) | 8/16/32 KB | |
| E0 (Parker Bros.) | 8 KB | |
| E7 (M-Network) | 16 KB | |
| FA (CBS RAM+) | 12 KB | |
| FE (Activision) | 8 KB | experimental |
| 3F (Tigervision) | 8 KB+ (`D 3F <kb>`) | experimental |

Tested on hardware: 2K, 4K, F8 and the 32-in-1 multicart (Uno shield MCP23017). The other schemes are untested. Board tests to run first: [`test/`](test/).

## Usage

PC program: see [`software/`](software/) (`python -m acr`, or the ready-made program from the releases).

![PC program](docs/software.png)

Serial protocol 1, 115200 baud (`SERIAL_BAUD` in `config.h`), one command per line:

| Command | Answer |
|---|---|
| `H` | `HELLO AtariCartReader <version> <board> 1` (also sent after reset) |
| `L` | one `<scheme> <kb>K` per line, then `END` |
| `D <scheme> [kb]` | `OK <bytes>`, the raw bytes, `CRC <crc32 hex>` |
| `S` | `STATUS <data bits hex> <ok\|reversed> <supply ADC or -1>` |
| `P <hexaddr>` | one byte (debug) |

Errors are `ERR <text>`. The read button (A1) repeats the last `D` command (4K until one was given); `dump.py <port> listen <prefix>` saves those dumps. The cartridge is powered only during `D`, `P`, `S` and a button read, and only after the orientation check passed (a reversed cartridge pulls D2 low, see [`hardware/`](hardware/)).

A 4K game detected as F6/F4, or an unknown MD5, usually means a bad contact: re-seat the cartridge and read again (see [`software/`](software/#troubleshooting)).

**Only `FF` read, board test step 2 «cartridge does not answer», step 1 passes:** the slot plugged into a socket header makes poor contact, its pins are thin (found on the Mega shield, 29.11.2026: the reading came and went when the slot was wiggled while measuring with *Measure lines*). Fix: tin every slot pin lightly and plug the slot in again; it stays in place, so this holds. Check the other boards the same way. The same fault showed on the Uno shield (74HC595) as data lines D4/D7 always 1 (2026-11-30). Better: a cartridge slot with long pins, soldered in directly or into a good turned-pin socket, instead of a cheap socket header.

**Board test step 2 stops after «Supply with cartridge»** (hint: too little base current) **or the supply does not come on:** the BC327 is in the wrong way round (found on the Nano carrier, 30.11.2026). Check its orientation against the footprint (flat side) and turn it round; afterwards step 2 passes.

**Cartridge without a firm contact although the slot is fine:** check that the cartridge guide sits on the slot without a gap. Pin socket headers differ in height by 1–2 mm; a guide that is too high keeps the cartridge from going all the way in. Fix: shorten the guide at the bottom on a hot surface (e.g. the warm print bed) or with a cutter until it sits on the slot, or set `slot_top` in [`3d-print/cartridge-guide/cartridge_guide.py`](3d-print/cartridge-guide/) to the measured height and print it again.

```
pip install pyserial
python3 tools/dump.py /dev/ttyACM0 F8 game.bin
```

## Credits

- [Stella](https://stella-emu.github.io/) (GPL-2), started as an external program
- game titles and covers: [libretro-database](https://github.com/libretro/libretro-database), [Stella's game properties](https://github.com/stella-emu/stella), [libretro-thumbnails](https://github.com/libretro-thumbnails/Atari_-_2600), downloaded on demand
- font [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) (SIL OFL 1.1)

- [retrocartdumper](https://github.com/SvOlli/retrocartdumper) by Sven Oliver Moll (GPLv3)
- [Cart Reader](https://github.com/sanni/cartreader) by sanni (GPLv3)
- [vcsreaderfw](https://github.com/keoni29/vcsreaderfw) by Koen van Vliet (MIT)

## Authors

- **Stefan Fambach** (SteFam) – idea and concept, review and testing – https://www.fambach.net
- **Claude** (Anthropic AI) – implementation, via Claude Code

## AI disclosure

This project is built with AI assistance. Stefan Fambach had the idea, wrote the concept and reviews and tests every change; the implementation (schematics, PCB design files, firmware, PC program and documentation) is written largely by Claude (Anthropic) via Claude Code.

## License

GPLv3 (firmware, PC program, tools, boards), except the cartridge guide in [`3d-print/cartridge-guide/`](3d-print/cartridge-guide/): it is derived from `vcsslot.stl` (CC BY-NC) and therefore CC BY-NC as well (non-commercial use only).

Atari and Arduino are trademarks of their respective owners; this project is not affiliated with them.
