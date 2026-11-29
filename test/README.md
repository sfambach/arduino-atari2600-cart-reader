# Board tests

The quickest check of a new board is the board test in the PC program (*Reader → Board test...*, firmware 0.2.4 or later): the same checks as these sketches, with hints. Use the sketches when the firmware does not run yet or for measuring by hand (`w`, `a`, `1`/`0`).

Run these in order (01, 02, 03) before using a freshly built board. **01 and the first part of 02 run without a cartridge.**

## Settings

All sketches (firmware and tests) share one `config.h`. Edit only the master copy `firmware/AtariCartReader/config.h` (select the board at the top: `BOARD_MEGA`, `BOARD_UNO`, `BOARD_UNO_MCP23017`, `BOARD_NANO`, `BOARD_NANO_MCP23017`), then run

```
python3 tools/sync_config.py
```

to copy it into every test sketch; `--check` only reports copies that differ. The Arduino IDE cannot include files from outside a sketch folder, hence the copies.

## 01_bus_test

Address and data bus of all five boards. Upload, open the serial monitor (baud rate from `config.h`, line ending "Newline").

1. MCP23017 boards only: I2C scan (MCP23017 at `MCP_ADDR`) and register write / read back.
2. All lines high with pull-ups: a low line is shorted to GND.
3. Walking low: one line pulled low, all others must stay high. Reports the shorted pair with slot pin numbers.

On the 74HC595 boards the address outputs cannot be read back, so only the data lines are checked automatically; check A0-A12 with `w` and a multimeter.

The cartridge supply stays off the whole time. A short to +5 V is not detected; check slot pin 23 against the address and data pins with a multimeter.

Commands after the run:

| Command | Action |
|---|---|
| `t` | run the tests again |
| `w` | walking one: each address line HIGH in turn (`WALK_STEP_MS`), for measuring at the slot |
| `a1FFF` | put a fixed address (hex) on A0-A12 |
| `r` | release all lines |

## 02_supply_test

Switched cartridge supply and orientation check (all five boards).

Without cartridge (runs at start, `t` repeats):

1. Supply off: A0 below `SENSE_OFF`.
2. Orientation check on an empty slot: all data lines high with pull-ups.
3. Supply on: A0 above the powered threshold (BC327 and fuse work).
4. Supply off again: the rail falls back, time is printed.

With a cartridge: `o` runs the orientation check as in the firmware (D2 low = reversed), `p` switches on only if the cartridge sits the right way round and checks the voltage under load, then switches off, `1` / `0` switch the supply on / off by hand (reading printed every second).

## 03_read_test

Third test (run after 02): reads the first 4K bank of a cartridge (all five boards). Insert the cartridge the right way round before uploading; the test checks the orientation (D2) and the supply first.

1. Orientation and supply as in the firmware.
2. Hex dump of the first 64 bytes.
3. Reset vector (0x1FFC/0x1FFD) points into the cartridge.
4. Every data bit is 0 somewhere and 1 somewhere (stuck data line).
5. Flipping each address line A0–A11 changes the data somewhere (open or stuck address line); A11 without effect is reported as a 2K cartridge.
6. Two reads give the same checksum (contacts, timing).

The bank-switching area 0x1FF0–0x1FFB is skipped in the checks. Commands afterwards: `t` runs again, `P1FFC` reads one byte, `h` prints a hex dump of 4K (may switch banks on bank-switched cartridges).

All tests: syntax-checked for all five boards against stub headers; not built with the Arduino toolchain or run on hardware yet.
