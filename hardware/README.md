# Boards

Through-hole (THT) boards that carry the 24-pin cartridge slot. Pinout matches `firmware/AtariCartReader/hal.h`. Version 2.0 (layout revision, not built yet; 1.2 is the built and tested one).

| Variant | Board | Size | Notes |
|---|---|---|---|
| [`uno/`](uno/) | Arduino Uno R3 shield | 68.6 × 53.3 mm | address bus via 2 × 74HC595 (SPI) |
| [`mega/`](mega/) | Arduino Mega 2560 shield | 101.6 × 53.3 mm | direct port wiring (PA, PC, PL) |
| [`nano/`](nano/) | carrier for a plugged-in Arduino Nano | 80 × 62 mm | same circuit and firmware as the Uno, 2 × M3 holes |
| [`uno-mcp23017/`](uno-mcp23017/) | Uno shield, alternative | 68.6 × 53.3 mm | address bus via MCP23017 (I²C), firmware with `#define BOARD_UNO_MCP23017` in `config.h` |
| [`nano-mcp23017/`](nano-mcp23017/) | Nano carrier, alternative | 80 × 62 mm | address bus via MCP23017 (I²C), firmware with `#define BOARD_NANO_MCP23017` in `config.h` |

Each folder: KiCad 7 project, schematic PDF, Gerber + drill ZIP, render, DRC report (0 errors, 0 unconnected; remaining warnings are silkscreen near the board edge and, on the shields, the modified shield footprint).

Changes in 2.0 (Stefan's notes on the built 1.2 boards, 2026-11-29, plus the wish list in [`NEXT-REVISION.md`](NEXT-REVISION.md)):

- Every IC has its own 100 nF right at its supply pin: 74HC595 boards C1 left of U1 next to pin 16, C4 right of U2 next to pin 16 (U2 turned by 180°), placed upright; MCP23017 boards turned so VDD/VSS (pins 9/10) face the free strip above, C1 sits right there.
- Mega: slot in the middle of the board; parts above and below the guide.
- Uno shields: reset and read as right-angle tactile switches (PTS645, plunger 5.85 mm, Vx58) at the right board edge, outside the guide, plunger over the edge; labels beside them, readable with the guide fitted.
- Nano boards: read button (SW2) in the bottom left corner, left of the Nano.
- Addressable RGB LED D1 (PL9823 / APA106, 5 mm THT) on D12 with its own 100 nF (C5), for orientation warning and status. **The firmware does not drive it yet.**
- PROG header J2 (1 × 3, 2.54 mm: 1 GND, 2 /OE, 3 /WE) for writing the own EEPROM cartridge (AT28C64/AT28C256, repo `8bit-cardridges`), which has no /WE on the slot: cable to the same 1 × 3 header on the cartridge; pull-ups/-downs sit on the cartridge. /OE and /WE on A3/A4 (Uno, Nano), A3/A2 (MCP23017 boards, A4 is SDA there), D30/D31 (Mega). **The firmware does not write yet.**
- Fuse F1 at the board edge (Uno, Mega top left; Nano bottom edge), Q1 BC327 on the wide TO-92 footprint (2.54 mm pitch).
- Guide footprint now taken as the full 74.2 × 15.2 mm of the printed guide: no part under it on any board.

Changes in 1.2: Uno and Nano address bus via two 74HC595 on SPI (MOSI D11, SCK D13, latch A2) instead of the MCP23017, which costs about 1.75 € (Reichelt); the MCP23017 boards stay as `-mcp23017` variants. Read button (SW2, A1 to GND) on all boards, reset button (SW1, on the Arduino RESET line) on the Uno and Mega shields (the Nano's own reset button stays reachable), 6 × 6 mm tactile switches; Uno: C1 moved right to make room.

Changes in 1.1: switched cartridge supply with polyfuse and orientation check, mounting holes for the slot flanges (M2.5) as fixing points for the 3D-printed guide, ICSP header removed from the shields (firmware goes over USB), Uno: the mounting hole next to the ICSP header removed, Mega: slot moved to the middle of the board. Silkscreen: each part shows reference and value ("R4 10k"), "fambach.net" in the front title.

## Why 74HC595 / MCP23017 for the address bus

Only the 13 address lines need an expander; the data bus D0–D7 is wired straight to the Arduino and is already bidirectional (the firmware writes over it for 3F bank switching). Alternatives checked on 2026-11-30:

| Part | Price, DIP, single unit | Verdict | Reason |
|---|---|---|---|
| 74HC595 (2 ×, SPI) | ≈ 1.40–2.20 € (2 ×) | **used** (Uno, Nano) | cheapest, fastest (SPI), latched outputs change all at once |
| MCP23017 (I²C) | ≈ 1.78 € | **used** (`-mcp23017` variants) | one DIP-28 for all 13 lines, push-pull outputs, runs at 400 kHz here (up to 1.7 MHz) |
| MCP23S17 (SPI) | ≈ MCP23017 | possible | same chip and pinout family as the MCP23017 but on SPI (10 MHz), so faster; brings nothing the 74HC595 boards don't already have |
| MCP23018 (I²C) | not checked | wish list | open-drain outputs, needs pull-ups on A0–A12; see `NEXT-REVISION.md` |
| PCF8574 (I²C) | ≈ 4.60 € (2 × 2.32 €) | not used | max. 100 kHz I²C (about 4 × slower than our MCP23017), 8 bits only, so 2 chips for A0–A12, "high" is just a weak 30–310 µA pull-up (slow edges); two PCF8574 cost more than one MCP23017 (TI datasheet) |
| 74HC299 | not checked | not used | bidirectional shift register for the data bus; would only save Arduino pins we don't need and makes reading slower |
| 74HC164 | not checked | not used | no output latch: the address ripples while shifting and can hit bank-switch hotspots (`$1FF4`–`$1FFB`) by accident |
| PCA9555 / TCA9555 (I²C) | not checked | not used | like the MCP23017, but no DIP package |

Prices as found on 2026-11-30, incl. VAT where shown: MCP23017-E/SP at Reichelt 1.78 €; PCF8574N at DigiKey (AT) 2.32 €; SN74HC595N at Bürklin 0.73 € and BerryBase 1.10 €. Cheapest build is therefore the 74HC595 board; the MCP23017 as SMD (SOIC-28, wish list) would be cheaper than the DIP, but that price was not checked.

## Switched cartridge supply

[`switch/schalter.png`](switch/schalter.png): the cartridge is only powered while the firmware reads it. A BC327 (PNP) switches pin 23, a 200 mA polyfuse limits a short, and A0 measures the switched rail.

- Before switching on, the firmware checks the orientation with the supply off: pull-ups on D0–D7; a reversed cartridge puts its own +5V pin (cartridge pin 23) on slot pin 11 (D2), and its unpowered circuit pulls D2 low, which keeps the supply off (measured 2026-11-15 on the Uno MCP23017 board with three cartridges, including a 32-in-1 multicart: reversed always D2 low, right way round always D2 high). Other data lines can read low on a correct cartridge (a 32-in-1 multicart: D4) and are ignored. An empty slot reads high and may be powered, which is harmless.
- The first approach (pull-up on D2 back-feeding the ROM's VCC through its protection diode) did not work: the tested cartridge's ROM has no such diode path (D2 stayed at 5 V, A0 at 0).
- `SKIP_ORIENTATION_CHECK` in `config.h` switches the check off. The printed cartridge guide also prevents reversed insertion mechanically.

| Signal | Uno / Nano | Mega |
|---|---|---|
| Switch (LOW = on) | D10 | D8 |
| Sense (via 10 kΩ) | A0 | A0 |

## Wiring

| Cartridge pin | Signal | Uno shield / Nano board | Mega shield |
|---|---|---|---|
| 8 … 1 | A0 … A7 | U1 QA … QH (74HC595) | D22 … D29 (PA0 … PA7) |
| 22, 21, 19, 20, 18 | A8, A9, A10, A11, A12 | U2 QA … QE (74HC595) | D37 … D33 (PC0 … PC4) |
| 9, 10, 11, 13 … 17 | D0 … D7 | D2 … D9 | D49 … D42 (PL0 … PL7) |
| 23 | +5 V (switched) | BC327 collector | BC327 collector |
| 12, 24 | GND | GND | GND |

Uno / Nano: U1 SER = MOSI (D11), U1 QH' → U2 SER, SRCLK = SCK (D13), RCLK = latch (A2), OE to GND, SRCLR to +5 V; U2 QF–QH unused. The firmware shifts A8–A12 first, then A0–A7.

MCP23017 variants: MCP23017 at I2C 0x20 (A0–A2 to GND, RESET to +5 V), SDA = A4, SCL = A5 with 4k7 pull-ups; GPA0–7 = A0–A7, GPB0–4 = A8–A12.

## Bill of materials

| Ref | Part | Uno | Mega | Nano |
|---|---|---|---|---|
| J1 | Atari 2600 cartridge slot, 2 × 12, 2.54 mm | 1 | 1 | 1 |
| U1, U2 | 74HC595 (DIP-16) + DIP-16 socket | 2 | – | 2 |
| R3 | 1 kΩ, axial | 1 | 1 | 1 |
| R4, R5 | 10 kΩ, axial | 2 | 2 | 2 |
| R6 | 100 kΩ, axial | 1 | 1 | 1 |
| Q1 | BC327 (PNP, TO-92) | 1 | 1 | 1 |
| F1 | Polyfuse 200 mA radial, 5.08 mm (MF-R020, RXEF020) | 1 | 1 | 1 |
| C1, C2, C4, C5 | 100 nF ceramic, 5 mm pitch | 4 | 2 (C2, C5) | 4 |
| J2 | Pin header 1 × 3, 2.54 mm (PROG), from the 1 × 40 | 1 | 1 | 1 |
| D1 | RGB LED addressable, 5 mm THT, PL9823 / APA106 (check pin order against the flat side) | 1 | 1 | 1 |
| C3 | 10 µF electrolytic, 5 mm, 2 mm pitch | 1 | 1 | 1 |
| SW1, SW2 | Tactile switch 6 × 6 mm THT (SW1 reset, SW2 read); Uno: right-angle PTS645VH58-2LFS or similar | 2 | 2 | 1 (SW2) |
| – | Pin headers, cut from 1 × 40 (Uno: 6, 8, 8, 10; Mega: 8 × 5, 10 and 2 × 18 from a 2 × 40), or 2 × 15 female headers as socket (Nano) | 1 set | 1 set | 2 |
| J1 | Slot extension: 2 × 12-pin header (male pins), 2.54 mm, cut from one 1 × 40 single-row pin header | 2 | 2 | 2 |
| – | M2.5 screws for the slot flanges / guide (small wood/Spax screws work too) | 2 | 2 | 2 |
| – | Rubber feet, self-adhesive, optional | – | – | 4 |

MCP23017 variants instead of U1/U2 and C4 (so C5 stays): U1 MCP23017-E/SP (DIP-28) + DIP-28 socket, R1/R2 4.7 kΩ axial, C1 100 nF.

## Assumptions

- **Slot row spacing 5.5 mm** centre to centre, pitch 2.54 mm, flange holes 45.5 mm apart. Footprint: `lib/atari.pretty`.
- **Guide base plate 61 × 17 mm** around the slot (dashed on F.Fab): no other parts there; `generator/plate.py` checks this on every build. The guide itself is not designed yet.
- The pin 13–24 row is the cartridge's label side (silkscreen "Etikettseite").
- Not built or tested yet.

## Cartridge orientation

[`pinout/pinout.png`](pinout/pinout.png) shows the cartridge contacts seen from below with the label up: pins 13–24 (D3 … +5V, GND) are on the label side, pins 1–12 (A7 … GND) on the back. Pin k sits opposite pin 25 − k, so a cartridge inserted the wrong way round puts +5V on D2. Sources: [WiringVCS](https://github.com/drzaiusx11/WiringVCS) and [The Hardware Book](https://isa.umh.es/temas/micros/doc/hwb/co_CartridgeAtari2600.html); quick check: pin 23 has continuity to the ROM's VCC pin.

## Cartridge slot drawing

[`slot-drawing/slot-masse.png`](slot-drawing/slot-masse.png) is a 2D dimension sketch of the 24-pin cartridge slot (top, front, side and bottom views), measured by hand; `zeichnung.py` regenerates it. It is the basis for the planned 3D-printed cartridge guide. A slot from another source may differ, so check these values first:

- Pins 2×12, pitch 2.54 mm, rows 5.5 mm apart (centre to centre).
- Overall length 51.3 mm, width 9 mm, height 16.1 mm above the board (6 mm lower part + 10.1 mm upper part).
- Lower part below the flanges: 35 mm long, 6 mm high, 7.4 mm wide.
- Body between the flanges 36.8 mm. Mounting flanges 7.2 mm long, 7.1 mm wide (across the pin rows), 6.5 mm high, with a Ø2.8 mm hole centred 2.9 mm from the outer edge.
- Flange underside flush with the top of the lower part (6 mm above the board), flange top at 12.5 mm. That leaves 3.6 mm to the slot top (confirmed).
- Card slot opening: 33.3 mm long, 2.2 mm wide; the spring contacts close to about 1.4 mm (estimated), which suits a 1.6 mm cartridge PCB. Slot depth 9 mm.

### Slot B (without flanges)

[`slot-drawing/slot-b-masse.png`](slot-drawing/slot-b-masse.png) (`zeichnung_b.py`) is a second slot type, measured by hand on 2026-11-14: no mounting flanges, upper part 37 × 9.5 mm and 10 mm high, lower part 7.5 mm wide, 15.5 mm high in total. Pins are the same (2×12, pitch 2.54 mm, rows 5.5 mm), so it fits the same footprint; the M2.5 holes on the board stay free and can hold the guide directly. Not measured yet (taken from slot A): card slot opening 33.3 × 2.2 mm, depth 9 mm, length of the lower part.

The measured slot sat on round-pin socket strips for extra height. They are not needed and are left out; the guide sets the cartridge height instead.

## Rebuild

Needs KiCad 7 (pcbnew Python), `xvfb-run`, Java and [Freerouting 1.9.0](https://github.com/freerouting/freerouting) at `/opt/tools/freerouting.jar` (or `FREEROUTING=`).

```
sh generator/build.sh uno|mega|nano     # schematic, board, routing, DRC, guide-plate check
sh generator/outputs.sh uno|mega|nano   # Gerber ZIP, schematic PDF, render
```

`generator/boards.py` holds netlist and placement.

## Credits

Arduino shield symbols and footprints: [arduino-kicad-library](https://github.com/Alarm-Siren/arduino-kicad-library) by Alarm-Siren, CC BY-SA 4.0 (`lib/LICENSE-arduino-library.txt`).
