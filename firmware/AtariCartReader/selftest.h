#pragma once
// Board self-test, commands "T 1" (empty slot, before the first cartridge) and "T 2" (known good cartridge).
// Answer: one line per check, then "END PASS" or "END FAIL":
//   TEST <id> <OK|FAIL|SKIP|NOTE> [details]
// Details name lines as <line>/<slot pin>, e.g. A3/5 or D2/11; a pair "A3/5-D4/14" is a short between them.
// The PC program turns the ids into hints (software/acr/selftest.py); the same checks as the sketches in test/.
#include "config.h"
#include "hal.h"

const uint16_t SELFTEST_LIMIT = 0x0FE0;  // $1FE0-$1FFF switch banks (E0, E7, Fx): left out of the checks

uint8_t selftestFails;

// ---------------------------------------------------------------- lines with pull-ups, per board variant
#if defined(ADDR_MCP23017)
const bool ADDR_READABLE = true;
uint16_t mcpRead(uint8_t reg) {
  Wire.beginTransmission(MCP_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return 0xFFFF;
  if (Wire.requestFrom(MCP_ADDR, (uint8_t)2) != 2) return 0xFFFF;
  uint8_t a = Wire.read();
  return a | (Wire.read() << 8);
}
void stAddrPullups() { mcpWrite(0x00, 0xFF, 0xFF); mcpWrite(0x0C, 0xFF, 0x1F); mcpWrite(0x14, 0, 0); }
void stAddrNoPullups() { mcpWrite(0x0C, 0, 0); }
uint16_t stAddrRead() { return mcpRead(0x12) & 0x1FFF; }
void stAddrPullLow(uint8_t line) { uint16_t dir = ~(1 << line); mcpWrite(0x00, dir & 0xFF, dir >> 8); }
#elif defined(ADDR_DIRECT)
const bool ADDR_READABLE = true;
void stAddrPullups() { for (uint8_t i = 0; i < ADDR_LINES; i++) pinMode(ADDR_ARDUINO_PIN[i], INPUT_PULLUP); }
void stAddrNoPullups() { for (uint8_t i = 0; i < ADDR_LINES; i++) pinMode(ADDR_ARDUINO_PIN[i], INPUT); }
uint16_t stAddrRead() {
  uint16_t v = 0;
  for (uint8_t i = 0; i < ADDR_LINES; i++) if (digitalRead(ADDR_ARDUINO_PIN[i])) v |= 1 << i;
  return v;
}
void stAddrPullLow(uint8_t line) { pinMode(ADDR_ARDUINO_PIN[line], OUTPUT); digitalWrite(ADDR_ARDUINO_PIN[line], LOW); }
#else  // 74HC595: outputs only, they cannot be read back
const bool ADDR_READABLE = false;
void stAddrPullups() { halSetAddr(0x1FFF); }
void stAddrNoPullups() {}
uint16_t stAddrRead() { return 0x1FFF; }
void stAddrPullLow(uint8_t line) { halSetAddr(0x1FFF & ~(1 << line)); }
#endif

void stDataPullups() { for (uint8_t i = 0; i < DATA_LINES; i++) pinMode(DATA_ARDUINO_PIN[i], INPUT_PULLUP); }
uint8_t stDataRead() {
  uint8_t v = 0;
  for (uint8_t i = 0; i < DATA_LINES; i++) if (digitalRead(DATA_ARDUINO_PIN[i])) v |= 1 << i;
  return v;
}
void stRelease() {
  stAddrPullups();
  stAddrNoPullups();
  halRelease();
}

// ---------------------------------------------------------------- output
void stLine(bool addr, uint8_t i) {
  Serial.print(addr ? 'A' : 'D');
  Serial.print(i);
  Serial.print('/');
  Serial.print(addr ? ADDR_SLOT_PIN[i] : DATA_SLOT_PIN[i]);
}
void stBegin(const __FlashStringHelper *id, const __FlashStringHelper *result) {
  Serial.print(F("TEST "));
  Serial.print(id);
  Serial.print(' ');
  Serial.print(result);
}
void stResult(const __FlashStringHelper *id, bool ok) {
  stBegin(id, ok ? F("OK") : F("FAIL"));
  if (!ok) selftestFails++;
}
void stEnd() { Serial.println(selftestFails ? F("END FAIL") : F("END PASS")); }

// ---------------------------------------------------------------- stage 1: empty slot
// Compares the lines read with the lines expected low; with print, names each one that differs
// (" A3/5" = low although it should be high; with a driver: " D0/9-A3/5" = short, " A3/5=1" = driver stays high).
bool stCompare(uint16_t addr, uint8_t data, uint16_t wantLowAddr, uint8_t wantLowData, bool driverAddr,
               int8_t driver, bool print) {
  bool ok = true;
  for (uint8_t j = 0; j < ADDR_LINES + DATA_LINES; j++) {
    bool isAddr = j < ADDR_LINES;
    uint8_t k = isAddr ? j : j - ADDR_LINES;
    if (isAddr && !ADDR_READABLE) continue;
    bool low = isAddr ? !(addr >> k & 1) : !(data >> k & 1);
    bool want = isAddr ? (wantLowAddr >> k & 1) : (wantLowData >> k & 1);
    if (low == want) continue;
    ok = false;
    if (!print) continue;
    Serial.print(' ');
    if (driver >= 0 && isAddr == driverAddr && k == driver) { stLine(isAddr, k); Serial.print(F("=1")); continue; }
    if (driver >= 0) { stLine(driverAddr, driver); Serial.print('-'); }
    stLine(isAddr, k);
  }
  return ok;
}

void selftestBoard() {
  digitalWrite(CART_PWR, HIGH);
  stRelease();
#if defined(ADDR_MCP23017)
  Wire.beginTransmission(MCP_ADDR);
  bool present = Wire.endTransmission() == 0;
  bool readback = present;
  if (present) {
    const uint8_t pattern[] = {0x55, 0xAA, 0x00, 0xFF};
    for (uint8_t p : pattern) {
      mcpWrite(0x14, p, p);
      if (mcpRead(0x14) != (uint16_t)(p | (p << 8))) readback = false;
    }
    mcpWrite(0x14, 0, 0);
  }
  stResult(F("mcp"), readback);
  if (!present) Serial.print(F(" absent"));
  else if (!readback) Serial.print(F(" readback"));
  Serial.println();
  if (!readback) { stEnd(); return; }
#else
  stBegin(F("mcp"), F("SKIP"));
  Serial.println();
#endif

  // all lines high with pull-ups: a low line is tied to GND (or a cartridge is in the slot)
  stAddrPullups();
  stDataPullups();
  delay(5);
  uint16_t a = stAddrRead();
  uint8_t d = stDataRead();
  bool idleOk = ADDR_READABLE ? (a == 0x1FFF && d == 0xFF) : d == 0xFF;
  stResult(F("idle"), idleOk);
  if (!idleOk) stCompare(a, d, 0, 0, false, -1, true);
  Serial.println();

  // walking low: one line low, every other must stay high; on the 74HC595 boards the address outputs
  // drive and only the data lines are read, so address-to-data shorts are found but no address-to-address ones
  bool shortsOk = true;
  for (uint8_t i = 0; i < ADDR_LINES + DATA_LINES; i++) {
    bool isAddr = i < ADDR_LINES;
    uint8_t k = isAddr ? i : i - ADDR_LINES;
    stAddrPullups();
    stDataPullups();
    if (isAddr) stAddrPullLow(k);
    else { pinMode(DATA_ARDUINO_PIN[k], OUTPUT); digitalWrite(DATA_ARDUINO_PIN[k], LOW); }
    delay(2);
    uint16_t ra = stAddrRead();
    uint8_t rd = stDataRead();
    stAddrPullups();
    stDataPullups();
    uint16_t wantA = (isAddr && ADDR_READABLE ? 1 << k : 0) | (ADDR_READABLE ? ~a & 0x1FFF : 0);
    uint8_t wantD = (isAddr ? 0 : 1 << k) | (uint8_t)~d;  // lines already low in "idle" are not shorts
    if (stCompare(ra, rd, wantA, wantD, isAddr, k, false)) continue;
    shortsOk = false;
    stResult(F("short"), false);
    stCompare(ra, rd, wantA, wantD, isAddr, k, true);
    Serial.println();
  }
  if (shortsOk) { stResult(F("short"), true); Serial.println(); }
  if (!ADDR_READABLE) { stBegin(F("addr_readback"), F("NOTE")); Serial.println(); }
  stRelease();

  // switched supply: off, on (no load), off again within OFF_TIMEOUT_MS
  int v = analogRead(CART_SENSE);
  stResult(F("supply_off"), v < SENSE_OFF);
  Serial.print(' '); Serial.println(v);
  digitalWrite(CART_PWR, LOW);
  delay(20);
  v = analogRead(CART_SENSE);
  stResult(F("supply_on"), v >= SENSE_POWERED);
  Serial.print(' '); Serial.println(v);
  digitalWrite(CART_PWR, HIGH);
  unsigned long t0 = millis();
  while ((v = analogRead(CART_SENSE)) >= SENSE_OFF && millis() - t0 < OFF_TIMEOUT_MS) {}
  stResult(F("supply_fall"), v < SENSE_OFF);
  Serial.print(' '); Serial.println(millis() - t0);
  stEnd();
}

// ---------------------------------------------------------------- stage 2: known good cartridge
uint16_t stChecksum() {
  uint16_t sum = 0;
  for (uint16_t a = 0; a < SELFTEST_LIMIT; a++) sum = (sum << 1 | sum >> 15) ^ peek(ROM + a);
  return sum;
}

void selftestCartridge() {
  uint8_t o = readOrientation();
  stResult(F("orientation"), o & 0x04);
  Serial.println();
  if (!(o & 0x04)) { stEnd(); return; }
  halDrive();
  digitalWrite(CART_PWR, LOW);
  delay(20);
  int v = analogRead(CART_SENSE);
  stResult(F("supply_load"), v >= SENSE_POWERED);
  Serial.print(' '); Serial.println(v);
  if (v < SENSE_POWERED) { cartOff(); stEnd(); return; }

  uint8_t lo = peek(ROM + 0xFFC), hi = peek(ROM + 0xFFD);
  stResult(F("vector"), (hi & 0xF0) == 0x10 || (hi & 0xF0) == 0xF0);
  Serial.print(' '); Serial.println((uint16_t)hi << 8 | lo, HEX);

  uint8_t orAll = 0, andAll = 0xFF;
  for (uint16_t a = 0; a < SELFTEST_LIMIT; a++) { uint8_t b = peek(ROM + a); orAll |= b; andAll &= b; }
  stResult(F("databits"), orAll == 0xFF && andAll == 0);
  for (uint8_t b = 0; b < DATA_LINES; b++) {
    if (!(orAll >> b & 1)) { Serial.print(' '); stLine(false, b); Serial.print(F("=0")); }
    if (andAll >> b & 1) { Serial.print(' '); stLine(false, b); Serial.print(F("=1")); }
  }
  Serial.println();

  // flipping A_k must change the data somewhere; A11 without effect = 2K cartridge
  uint16_t dead = 0;
  for (uint8_t k = 0; k < 12; k++) {
    bool differs = false;
    for (uint16_t a = 0; a < SELFTEST_LIMIT && !differs; a++) {
      uint16_t b = a ^ (1 << k);
      if (b < SELFTEST_LIMIT && peek(ROM + a) != peek(ROM + b)) differs = true;
    }
    if (!differs) dead |= 1 << k;
  }
  stResult(F("addrbits"), !(dead & 0x07FF));
  for (uint8_t k = 0; k < 11; k++) if (dead >> k & 1) { Serial.print(' '); stLine(true, k); }
  Serial.println();
  if (dead & 0x0800) { stBegin(F("mirror_2k"), F("NOTE")); Serial.println(); }

  uint16_t c1 = stChecksum(), c2 = stChecksum();
  stResult(F("stable"), c1 == c2);
  Serial.print(' '); Serial.print(c1, HEX); Serial.print(' '); Serial.println(c2, HEX);
  cartOff();
  stEnd();
}

// ---------------------------------------------------------------- measuring by hand
// For measuring at an EMPTY slot (an unpowered cartridge would be fed through its inputs, a powered one would
// drive the data lines against the Arduino):
//   "M <addr hex> <data hex>"  the address / data lines whose bit is set HIGH, all others LOW; "M 0 0" releases
//                               all lines. Answer "LINES <addr hex> <data hex>". Data lines only with the
//                               supply off and an empty slot (checked with the pull-ups), else "ERR data lines ...".
//                               With A12 set or the supply on the data lines are released and read back:
//                               "... READ <byte hex>".
//   "V 1" / "V 0"              cartridge supply on (only if the orientation check passes) / off, the lines keep
//                               their state. Answer "SUPPLY ON <adc>" / "SUPPLY OFF <adc>".
uint16_t stAddrHigh = 0;
uint8_t stDataHigh = 0;

bool stSupplyOn() { return digitalRead(CART_PWR) == LOW; }

// Supply on or A12 high (selects the ROM): the cartridge may drive D0-D7, so the data lines are released and read
// back instead of driven.
bool stReading() { return (stAddrHigh & 0x1000) || stSupplyOn(); }

void stApplyLines() {
  if (!stAddrHigh && !stDataHigh) { halRelease(); return; }
  halDrive();
  halSetAddr(stAddrHigh);
  if (stReading()) halReleaseData();
  else halWriteData(stDataHigh);
}

// Driving a data line high against a cartridge output can destroy it (Bobby, 30.11.2026). An empty slot reads
// 0xFF with the pull-ups; an inserted cartridge, even unpowered, pulls lines low.
bool stSlotEmpty() {
  halReleaseData();
  halPullupData(true);
  delay(2);
  bool empty = halReadData() == 0xFF;
  halPullupData(false);
  return empty;
}

void selftestLines(const String &arg) {
  int sp = arg.indexOf(' ');
  uint16_t addr = strtol(arg.substring(0, sp < 0 ? arg.length() : sp).c_str(), nullptr, 16) & 0x1FFF;
  uint8_t data = sp < 0 ? 0 : strtol(arg.substring(sp + 1).c_str(), nullptr, 16) & 0xFF;
  if (addr & 0x1000) data = 0;
  if (data && (stSupplyOn() || !stSlotEmpty())) {
    stApplyLines();
    Serial.println(F("ERR data lines only with an empty slot and the supply off"));
    return;
  }
  stAddrHigh = addr;
  stDataHigh = data;
  stApplyLines();
  Serial.print(F("LINES "));
  Serial.print(stAddrHigh, HEX);
  Serial.print(' ');
  Serial.print(stDataHigh, HEX);
  if (stReading()) {
    delayMicroseconds(5);
    Serial.print(F(" READ "));
    Serial.print(halReadData(), HEX);
  }
  Serial.println();
}

void selftestSupply(bool on) {
  if (on && !(readOrientation() & 0x04)) {  // readOrientation releases the lines and switches the supply off
    stApplyLines();
    Serial.println(F("ERR cartridge inserted the wrong way round"));
    return;
  }
  if (on) stDataHigh = 0;  // never drive data lines into a powered cartridge
  digitalWrite(CART_PWR, on ? LOW : HIGH);
  stApplyLines();
  delay(20);
  Serial.print(on ? F("SUPPLY ON ") : F("SUPPLY OFF "));
  Serial.println(analogRead(CART_SENSE));
}
