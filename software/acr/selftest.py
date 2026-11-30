"""Board self-test of the firmware (commands T 1 / T 2, see firmware/AtariCartReader/selftest.h) and the hints
shown when a check fails."""
from __future__ import annotations

from dataclasses import dataclass, field

from .i18n import tr

EMPTY_SLOT = 1
CARTRIDGE = 2

# Signal of every slot pin (same as hardware/pinout/pinout.py; pin k sits opposite pin 25 - k)
SLOT_SIGNALS = {1: "A7", 2: "A6", 3: "A5", 4: "A4", 5: "A3", 6: "A2", 7: "A1", 8: "A0", 9: "D0", 10: "D1", 11: "D2",
                12: "GND", 13: "D3", 14: "D4", 15: "D5", 16: "D6", 17: "D7", 18: "A12", 19: "A10", 20: "A11",
                21: "A9", 22: "A8", 23: "+5V", 24: "GND"}


@dataclass
class Check:
    id: str
    result: str  # OK, FAIL, SKIP, NOTE
    details: list[str] = field(default_factory=list)

    @property
    def failed(self) -> bool:
        return self.result == "FAIL"


def parse(lines: list[str]) -> tuple[bool, list[Check]]:
    """TEST lines up to END; several FAIL lines of one id (one per short) are joined into one check."""
    checks: dict[str, Check] = {}
    passed = False
    for line in lines:
        parts = line.split()
        if parts and parts[0] == "END":
            passed = len(parts) > 1 and parts[1] == "PASS"
            break
        if len(parts) < 3 or parts[0] != "TEST":
            continue
        check = checks.setdefault(parts[1], Check(parts[1], parts[2]))
        if parts[2] == "FAIL":
            check.result = "FAIL"
        check.details += parts[3:]
    return passed, _no_cartridge(list(checks.values()))


def _no_cartridge(checks: list[Check]) -> list[Check]:
    """All eight data lines always 1 = the bus only sees the pull-ups: no cartridge, or it gets no contact or
    no supply. Then the address, vector and read checks fail only as a consequence; one check replaces them."""
    data = next((c for c in checks if c.id == "databits"), None)
    if data is None or sorted(d for d in data.details if d.endswith("=1")) != sorted(data.details) \
            or len(data.details) < 8:
        return checks
    result = []
    for c in checks:
        if c is data:
            result.append(Check("no_cartridge", "FAIL"))
        elif c.id in ("vector", "addrbits", "mirror_2k", "stable"):
            result.append(Check(c.id, "SKIP"))
        else:
            result.append(c)
    return result


def title(check_id: str) -> str:
    return {
        "mcp": tr("MCP23017 (address bus chip)"),
        "idle": tr("All lines high with pull-ups"),
        "short": tr("Shorts between lines"),
        "addr_readback": tr("Address lines (74HC595)"),
        "supply_off": tr("Cartridge supply off"),
        "supply_on": tr("Cartridge supply on"),
        "supply_fall": tr("Cartridge supply switches off"),
        "orientation": tr("Cartridge orientation"),
        "supply_load": tr("Supply with cartridge"),
        "vector": tr("Reset vector"),
        "databits": tr("Data lines"),
        "addrbits": tr("Address lines"),
        "mirror_2k": tr("2K cartridge"),
        "stable": tr("Reading twice"),
        "no_cartridge": tr("Cartridge answers"),
    }.get(check_id, check_id)


CONTACT_CHECKS = ("vector", "databits", "addrbits", "stable", "no_cartridge")  # failures a bad slot contact causes


def hint(check: Check) -> str:
    """What is probably broken; empty for a check that passed."""
    if check.result in ("OK", "SKIP"):
        return ""
    if check.id == "mcp":
        if "absent" in check.details:
            return tr("No answer at I2C address 0x20. Check: MCP23017 turned round (notch), A0-A2 to GND, RESET to "
                      "+5 V, VDD/VSS, SDA = A4 and SCL = A5, the two I2C pull-up resistors.")
        return tr("The MCP23017 answers but does not keep its registers: bad joint on SDA/SCL, missing I2C pull-up "
                  "or missing decoupling capacitor.")
    text = {
        "idle": tr("These lines are low with only the pull-ups on. Remove any cartridge first. Otherwise: solder "
                   "bridge to GND (slot pins 12 and 24) or to a GND track at the named slot pins."),
        "short": tr("X-Y: solder bridge between these two lines, mostly neighbouring slot pins or pins of the "
                    "Arduino / MCP23017. X=1: the line does not go low: open joint at the Arduino or MCP23017 pin, "
                    "or a short to +5 V (slot pin 23)."),
        "addr_readback": tr("Information, not a fault: the outputs of the 74HC595 cannot be read back, so this test "
                            "cannot find shorts between two address lines. Step 2 with a cartridge covers them; to "
                            "check by hand, click A0-A12 one by one in the tab Measure lines and measure with a "
                            "multimeter."),
        "supply_off": tr("The cartridge supply is on although switched off: BC327 shorted or turned round (check the "
                         "footprint), control line (D10, Mega D8) tied low."),
        "supply_on": tr("The cartridge supply does not come on: BC327 turned round or not soldered, base resistor "
                        "missing, PTC fuse open, 10 kOhm sense resistor to A0 open."),
        "supply_fall": tr("The supply does not fall after switching off: BC327 shorted (collector-emitter), or no "
                          "discharge path on the sense input."),
        "orientation": tr("D2 (slot pin 11) reads low: cartridge turned round (label towards pins 13-24), or slot "
                          "pin 11 shorted to GND."),
        "supply_load": tr("The supply breaks down with the cartridge: short in the cartridge, PTC fuse trips, or the "
                          "BC327 gets too little base current."),
        "vector": tr("The reset vector does not point into the cartridge: no valid data. Clean the cartridge "
                     "contacts, check A12 (slot pin 18) and the data bus."),
        "databits": tr("These data lines never change (=0 always low, =1 always high or open): joint at the named "
                       "slot pin, or a short to a neighbour."),
        "addrbits": tr("Switching these address lines changes nothing: open joint between Arduino / MCP23017 / "
                       "74HC595 and the named slot pin, or bad cartridge contact."),
        "mirror_2k": tr("A11 has no effect: a 2K cartridge, not a fault. Use a 4K or bigger cartridge to test A11."),
        "stable": tr("Two reads differ: loose contact. Reseat and clean the cartridge, check the slot joints."),
        "no_cartridge": tr("Every data line reads 1: the cartridge does not answer at all. Is a cartridge inserted, "
                           "pushed all the way in? Otherwise: no +5 V at slot pin 23 under load (measure while the "
                           "test runs), GND missing at slot pins 12/24, or A12 (slot pin 18) never goes high."),
    }.get(check.id, "")
    if check.id in CONTACT_CHECKS:
        text += " " + tr("Slot plugged into a socket header? Its thin pins often make poor contact there (Mega shield, "
                         "29.11.2026): tin the slot pins lightly and plug it in again. Wiggling the slot while "
                         "measuring shows a loose pin.")
    return text
