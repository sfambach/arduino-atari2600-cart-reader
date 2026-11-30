# Netzlisten und Platzierung der beiden Aufsteckplatinen fuer den Atari-2600-Cartridge-Reader.
# Belegung wie Firmware hal.h (sfambach/arduino-atari2600-cart-reader).
NC = None
CART = {1: 'A7', 2: 'A6', 3: 'A5', 4: 'A4', 5: 'A3', 6: 'A2', 7: 'A1', 8: 'A0', 9: 'D0', 10: 'D1', 11: 'D2', 12: 'GND',
        13: 'D3', 14: 'D4', 15: 'D5', 16: 'D6', 17: 'D7', 18: 'A12', 19: 'A10', 20: 'A11', 21: 'A9', 22: 'A8', 23: 'CART_5V', 24: 'GND'}
SLOT = ('Connector_Generic:Conn_02x12_Top_Bottom', 'Atari 2600 Cartridge-Slot', 'atari:Atari2600_Cart_Slot_2x12_P2.54mm_Row5.50mm_Guide')
C100N = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
C10U = 'Capacitor_THT:CP_Radial_D5.0mm_P2.00mm'
R = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'
FUSE = 'atari:Fuse_PTC_Radial_P5.08mm'
TO92 = 'Package_TO_SOT_THT:TO-92_Inline_Wide'  # 2.54 mm pitch, easier to solder (v2.0)
BUTTON = 'Button_Switch_THT:SW_PUSH_6mm'
BUTTON_ANGLED = 'Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx58-2LFS'  # right-angle, plunger over the board edge
LED_FP = 'LED_THT:LED_D5.0mm-4_RGB_Wide_Pins'
PROG_FP = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'
POWER = {'+5V', 'GND'}


def cart_power(sch_x, sch_y):
    # Switched cartridge supply: polyfuse, PNP high-side switch (LOW = on), voltage sense for the orientation check.
    return {
        'F1': ('Device:Polyfuse', 'MF-R020 (200 mA)', FUSE, (sch_x, sch_y), {'1': '+5V', '2': '+5V_F'}),
        'Q1': ('Transistor_BJT:BC327', 'BC327', TO92, (sch_x + 20, sch_y), {'1': 'CART_5V', '2': 'Q_BASE', '3': '+5V_F'}),
        'R3': ('Device:R', '1k', R, (sch_x + 35, sch_y), {'1': 'CART_PWR', '2': 'Q_BASE'}),
        'R4': ('Device:R', '10k', R, (sch_x + 50, sch_y), {'1': '+5V_F', '2': 'Q_BASE'}),
        'R5': ('Device:R', '10k', R, (sch_x + 65, sch_y), {'1': 'CART_5V', '2': 'CART_SENSE'}),
        'R6': ('Device:R', '100k', R, (sch_x + 80, sch_y), {'1': 'CART_5V', '2': 'GND'}),
    }


def buttons(sch_x, sch_y, fp=BUTTON):
    # Reset on the Arduino's RESET line, read button on A1 (internal pull-up, LOW = pressed).
    return {
        'SW1': ('Switch:SW_Push', 'Reset', fp, (sch_x, sch_y), {'1': 'RESET', '2': 'GND'}),
        'SW2': ('Switch:SW_Push', 'Read', fp, (sch_x + 20, sch_y), {'1': 'READ', '2': 'GND'}),
    }


def status_led(sch_x, sch_y):
    # Addressable RGB LED (5 mm THT, PL9823 / APA106) on D12: orientation warning and status (v2.0), with its own 100 nF.
    return {
        'D1': ('LED:APA-106-F5', 'PL9823', LED_FP, (sch_x, sch_y), {'1': NC, '2': 'GND', '3': '+5V', '4': 'LED'}),
        'C5': ('Device:C', '100n', C100N, (sch_x + 20, sch_y), {'1': '+5V', '2': 'GND'}),
    }


def prog_header(sch_x, sch_y):
    # PROG: cable to the own EEPROM cartridge (AT28C64/256), which has no /WE on the slot (v2.0).
    # Pin order fixed with the cartridge: 1 GND, 2 /OE, 3 /WE; pull-ups/-downs sit on the cartridge.
    return {'J2': ('Connector_Generic:Conn_01x03', 'PROG', PROG_FP, (sch_x, sch_y), {'1': 'GND', '2': 'PROG_OE', '3': 'PROG_WE'})}
X0, Y0 = 100, 153.34  # Ursprung der Shield-Footprints = linke untere Ecke des Arduino


def shield_pins(names, conn):
    return {n: conn.get(n) for n in names}


UNO_PINS = ['3V3', '5V1', '5V2', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'AREF', 'D0', 'D1', 'D10', 'D11', 'D12', 'D13', 'D2', 'D3',
            'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'GND1', 'GND2', 'GND3', 'GND4', 'IORF', 'MISO', 'MOSI', 'RST1', 'RST2', 'SCK',
            'SCL', 'SDA', 'VIN']
MEGA_PINS = UNO_PINS + ['5V3', '5V4', 'A6', 'A7', 'A8', 'A9', 'A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'GND5', 'GND6'] + \
    ['D%d' % i for i in range(14, 54)]

uno_conn = {'5V1': '+5V', 'GND1': 'GND', 'GND2': 'GND', 'GND3': 'GND', 'D11': 'MOSI', 'D13': 'SCK', 'A2': 'LATCH', 'D10': 'CART_PWR', 'A0': 'CART_SENSE',
            'RST1': 'RESET', 'A1': 'READ', 'D12': 'LED', 'A3': 'PROG_OE', 'A4': 'PROG_WE'}
for i in range(8):
    uno_conn['D%d' % (i + 2)] = 'D%d' % i
# Address bus: two 74HC595 on SPI (MOSI D11, SCK D13, latch A2); U1 = A0-A7, U2 = A8-A12 (QF-QH unused).
SR = 'Package_DIP:DIP-16_W7.62mm_Socket'
SR_PINS = ['15', '1', '2', '3', '4', '5', '6', '7']  # QA-QH
sr_common = {'16': '+5V', '8': 'GND', '10': '+5V', '13': 'GND', '11': 'SCK', '12': 'LATCH'}
sr_low = dict(sr_common, **{'14': 'MOSI', '9': 'SR_CHAIN'}, **{p: 'A%d' % i for i, p in enumerate(SR_PINS)})
sr_high = dict(sr_common, **{'14': 'SR_CHAIN', '9': NC}, **{p: ('A%d' % (8 + i) if i < 5 else NC) for i, p in enumerate(SR_PINS)})


def shift_registers(sch_x, sch_y):
    return {
        'U1': ('74xx:74HC595', '74HC595', SR, (sch_x, sch_y), sr_low),
        'U2': ('74xx:74HC595', '74HC595', SR, (sch_x + 40, sch_y), sr_high),
        # one 100 nF per IC, placed right at its VCC pin (v2.0)
        'C1': ('Device:C', '100n', C100N, (sch_x + 20, sch_y - 40), {'1': '+5V', '2': 'GND'}),
        'C4': ('Device:C', '100n', C100N, (sch_x + 60, sch_y - 40), {'1': '+5V', '2': 'GND'}),
    }

UNO = dict(
    name='atari2600-cart-reader-uno',
    title='Atari 2600 Cart Reader - Uno-Shield',
    note='Aufsteckplatine fuer Arduino Uno R3. Adressbus A0-A12 ueber 2x 74HC595 (SPI: D11, D13, Latch A2), Datenbus D0-D7 an Uno D2-D9.\n'
         'Firmware: github.com/sfambach/arduino-atari2600-cart-reader - fambach.net',
    board=(X0, Y0 - 53.34, X0 + 68.58, Y0),
    parts={
        'A1': ('arduino-library:Arduino_Uno_R3_Shield', 'Arduino Uno R3', 'arduino-library:Arduino_Uno_R3_Shield', (60, 100),
               shield_pins(UNO_PINS, uno_conn)),
        'J1': (*SLOT, (215, 100), {str(k): v for k, v in CART.items()}),
        **shift_registers(150, 100),
        'C2': ('Device:C', '100n', C100N, (250, 150), {'1': 'CART_5V', '2': 'GND'}),
        'C3': ('Device:C_Polarized', '10u', C10U, (265, 150), {'1': '+5V', '2': 'GND'}),
        **cart_power(150, 175),
        **buttons(150, 200, BUTTON_ANGLED),
        **status_led(210, 200),
        **prog_header(250, 200),
    },
    drop={'A1': ['MISO', 'MOSI', 'SCK', 'RST2', '5V2', 'GND4'], 'A1_holes': [(66.04, -35.56)]},
    # v2.0: buttons right-angle at the right edge, outside the guide (y 118.3-133.5); caps at the VCC pins; fuse at the edge
    place={
        'A1': ('origin', (X0, Y0), 0),
        'J1': ('at', (120.32, 126.54), 0),
        'F1': ('pads', (102.5, 106), (107.58, 106)),
        'Q1': ('at', (111.5, 108.9), 0),
        'C2': ('pads', (120, 108.5), (125, 108.5)),
        'C3': ('pads', (128.5, 108.5), (130.5, 108.5)),
        'D1': ('at', (137, 108), 0),
        'C5': ('pads', (147.5, 105.8), (147.5, 110.8)),
        'J2': ('at', (152, 107.5), 90),
        'SW1': ('at', (165.99, 106.5), 270),
        'SW2': ('at', (165.99, 135.0), 270),  # body edge = guide edge (y 133.5)
        'R3': ('pads', (102, 135), (102, 142.62)),
        'R4': ('pads', (105.2, 135), (105.2, 142.62)),
        'R5': ('pads', (108.4, 135), (108.4, 142.62)),
        'R6': ('pads', (111.6, 135), (111.6, 142.62)),
        'U1': ('at', (117.8, 146.1), 90),
        'U2': ('at', (157.48, 138.48), 270),
        'C1': ('pads', (114.6, 138.5), (114.6, 143.5)),
        'C4': ('pads', (160.6, 148.7), (160.6, 143.7)),
    },
    labels={'SW1': (160.3, 109.0, 90), 'SW2': (157.0, 135.0, 0), 'C1': (114.6, 148.5, 0), 'C4': (163.0, 146.2, 90),
            'C5': (149.6, 108.3, 90)},
    texts=[('Atari 2600 Cart Reader - Uno v2.0 - fambach.net', 133, 113.3, 1.0)],
    btexts=[('fambach.net', 134.3, 113.5, 1.0), ('github.com/sfambach/arduino-atari2600-cart-reader', 134.3, 115.5, 0.8)],
)

mega_conn = {'5V1': '+5V', '5V3': '+5V', '5V4': '+5V', 'GND1': 'GND', 'GND2': 'GND', 'GND3': 'GND', 'GND5': 'GND',
             'GND6': 'GND', 'D8': 'CART_PWR', 'A0': 'CART_SENSE', 'RST1': 'RESET', 'A1': 'READ', 'D12': 'LED', 'D30': 'PROG_OE', 'D31': 'PROG_WE'}
for i in range(8):
    mega_conn['D%d' % (22 + i)] = 'A%d' % i      # PA0-PA7
    mega_conn['D%d' % (49 - i)] = 'D%d' % i      # PL0-PL7
for i in range(5):
    mega_conn['D%d' % (37 - i)] = 'A%d' % (8 + i)  # PC0-PC4

MEGA = dict(
    name='atari2600-cart-reader-mega',
    title='Atari 2600 Cart Reader - Mega-Shield',
    note='Aufsteckplatine fuer Arduino Mega 2560. A0-A7 = PA0-PA7 (D22-D29), A8-A12 = PC0-PC4 (D37-D33), D0-D7 = PL0-PL7 (D49-D42).\n'
         'Firmware: github.com/sfambach/arduino-atari2600-cart-reader - fambach.net',
    board=(X0, Y0 - 53.34, X0 + 101.6, Y0),
    parts={
        'A1': ('arduino-library:Arduino_Mega2560_R3_Shield', 'Arduino Mega 2560 R3', 'arduino-library:Arduino_Mega2560_R3_Shield',
               (60, 100), shield_pins(MEGA_PINS, mega_conn)),
        'J1': (*SLOT, (215, 100), {str(k): v for k, v in CART.items()}),
        'C2': ('Device:C', '100n', C100N, (250, 150), {'1': 'CART_5V', '2': 'GND'}),
        'C3': ('Device:C_Polarized', '10u', C10U, (265, 150), {'1': '+5V', '2': 'GND'}),
        **cart_power(150, 175),
        **buttons(150, 200),
        **status_led(210, 200),
        **prog_header(250, 200),
    },
    drop={'A1': ['MISO', 'MOSI', 'SCK', 'RST2', '5V2', 'GND4']},
    # v2.0: slot centred on the board (Stefan 29.11.2026), parts above and below the guide (y 122.5-137.7)
    place={
        'A1': ('origin', (X0, Y0), 0),
        'J1': ('at', (136.83, 130.75), 0),
        'F1': ('pads', (103, 110), (108.08, 110)),
        'Q1': ('at', (111.5, 110), 0),
        'R3': ('pads', (121, 105), (121, 112.62)),
        'R4': ('pads', (124.2, 105), (124.2, 112.62)),
        'R5': ('pads', (142, 139.5), (142, 147.12)),  # sense divider near A0, below the guide
        'R6': ('pads', (145.2, 139.5), (145.2, 147.12)),
        'C2': ('pads', (135, 110), (140, 110)),
        'C3': ('pads', (143.5, 110), (145.5, 110)),
        'D1': ('at', (151, 110), 0),
        'C5': ('pads', (161, 107.5), (161, 112.5)),
        'J2': ('at', (166, 108.5), 90),
        'SW1': ('at', (177.5, 140.5), 0),  # 'at' takes the first pad 1, which is the right-hand one
        'SW2': ('at', (187.5, 140.5), 0),
    },
    labels={'C5': (158.6, 110, 90)},
    texts=[('Atari 2600 Cart Reader - Mega v2.0 - fambach.net', 150.8, 115.7, 1.2)],
    btexts=[('fambach.net', 122, 128, 1.0), ('github.com/sfambach/arduino-atari2600-cart-reader', 122, 130, 0.8)],
)

NANO_PINS = {'1': 'D1/TX', '2': 'D0/RX', '3': 'RESET1', '4': 'GND', '5': 'D2', '6': 'D3', '7': 'D4', '8': 'D5', '9': 'D6',
             '10': 'D7', '11': 'D8', '12': 'D9', '13': 'D10', '14': 'D11', '15': 'D12', '16': 'D13', '17': '3V3', '18': 'AREF',
             '19': 'A0', '20': 'A1', '21': 'A2', '22': 'A3', '23': 'A4', '24': 'A5', '25': 'A6', '26': 'A7', '27': '+5V',
             '28': 'RESET2', '29': 'GND', '30': 'VIN'}
nano_by_name = dict(uno_conn, **{'+5V': '+5V', 'GND': 'GND'})
nano_conn = {num: nano_by_name.get(name) for num, name in NANO_PINS.items()}
NX, NY = 100, 100  # linke obere Ecke der Nano-Platine

NANO = dict(
    name='atari2600-cart-reader-nano',
    title='Atari 2600 Cart Reader - Nano-Platine',
    note='Traegerplatine fuer Arduino Nano (ATmega328P, gesteckt). Gleiche Belegung und Firmware wie die Uno-Variante:\n'
         'Adressbus A0-A12 ueber 2x 74HC595 (SPI: D11, D13, Latch A2), Datenbus D0-D7 an Nano D2-D9, Versorgung Cartridge D10, Messung A0.\n'
         'Firmware: github.com/sfambach/arduino-atari2600-cart-reader - fambach.net',
    board=(NX, NY, NX + 80, NY + 62),
    parts={
        'A1': ('MCU_Module:Arduino_Nano_v3.x', 'Arduino Nano v3', 'Module:Arduino_Nano', (60, 100), nano_conn),
        'J1': (*SLOT, (215, 100), {str(k): v for k, v in CART.items()}),
        **shift_registers(150, 100),
        'C2': ('Device:C', '100n', C100N, (250, 150), {'1': 'CART_5V', '2': 'GND'}),
        'C3': ('Device:C_Polarized', '10u', C10U, (265, 150), {'1': '+5V', '2': 'GND'}),
        'H1': ('Mechanical:MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3', (280, 60), {}),
        'H2': ('Mechanical:MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3', (290, 60), {}),
        **cart_power(150, 175),
        'SW2': buttons(150, 200)['SW2'],  # the Nano's own reset button stays reachable
        **status_led(210, 200),
        **prog_header(250, 200),
    },
    # v2.0: read button bottom left, left of the Nano (Stefan 29.11.2026); caps at the VCC pins; guide covers y 109-124.2
    place={
        'A1': ('at', (NX + 37.5, NY + 58.24), 90),
        'J1': ('at', (NX + 40 - 13.97, NY + 14.5 + 2.75), 0),
        'U1': ('at', (NX + 13, NY + 35.6), 90),
        'U2': ('at', (NX + 52.68, NY + 27.98), 270),
        'C1': ('pads', (NX + 9.6, NY + 28), (NX + 9.6, NY + 33)),
        'C4': ('pads', (NX + 55.9, NY + 35.6), (NX + 55.9, NY + 30.6)),
        'R3': ('pads', (NX + 60.5, NY + 25.5), (NX + 60.5, NY + 33.12)),
        'R4': ('pads', (NX + 63.7, NY + 25.5), (NX + 63.7, NY + 33.12)),
        'R5': ('pads', (NX + 66.9, NY + 25.5), (NX + 66.9, NY + 33.12)),
        'R6': ('pads', (NX + 70.1, NY + 25.5), (NX + 70.1, NY + 33.12)),
        'Q1': ('at', (NX + 59, NY + 38.5), 0),
        'SW2': ('at', (NX + 10, NY + 54), 0),  # first pad 1 is the right-hand one: pads x 3.5-10
        'D1': ('at', (NX + 13.5, NY + 45), 0),
        'C5': ('pads', (NX + 24, NY + 43), (NX + 24, NY + 48)),
        'C2': ('pads', (NX + 15, NY + 51.5), (NX + 20, NY + 51.5)),
        'F1': ('pads', (NX + 15, NY + 59), (NX + 20.08, NY + 59)),
        'C3': ('pads', (NX + 24, NY + 59), (NX + 26, NY + 59)),
        'J2': ('at', (NX + 73, NY + 4), 90),
        'H1': ('pos', (NX + 3.5, NY + 31), 0),
        'H2': ('pos', (NX + 76.5, NY + 31), 0),
    },
    labels={'SW2': (NX + 6.75, NY + 51.6, 0), 'F1': (NX + 17.5, NY + 56.6, 0), 'C3': (NX + 30, NY + 59, 0),
            'C1': (NX + 7.4, NY + 30.5, 90), 'C4': (NX + 58.1, NY + 33.1, 90), 'C5': (NX + 26.2, NY + 45.5, 90), 'Q1': (NX + 69.5, NY + 38.5, 0)},
    texts=[('Atari 2600 Cart Reader - Nano v2.0 - fambach.net', NX + 40, NY + 3.5, 1.2)],
    btexts=[('fambach.net', NX + 40, NY + 37.5, 1.0), ('github.com/sfambach/arduino-atari2600-cart-reader', NX + 40, NY + 39.5, 0.8)],
)


# Alternative address bus: MCP23017 on I2C (SDA A4, SCL A5, 4k7 pull-ups) instead of the two 74HC595.
# Firmware: #define ADDR_MCP23017 in hal.h.
mcp = {'9': '+5V', '10': 'GND', '11': NC, '12': 'SCL', '13': 'SDA', '14': NC, '15': 'GND', '16': 'GND', '17': 'GND',
       '18': '+5V', '19': NC, '20': NC, '6': NC, '7': NC, '8': NC}
for i in range(8):
    mcp[str(21 + i)] = 'A%d' % i
for i in range(5):
    mcp[str(1 + i)] = 'A%d' % (8 + i)
SR_NETS = {'MOSI', 'SCK', 'LATCH'}


def mcp_variant(base, suffix, u1, r1, r2, c1, c1_label):
    parts = {k: v for k, v in base['parts'].items() if k not in ('U1', 'U2', 'C1', 'C4')}
    a1 = parts['A1']
    parts['A1'] = (*a1[:4], {pin: (None if net in SR_NETS else net) for pin, net in a1[4].items()})
    for pin in ('A2', '21'):  # latch pin is free on the MCP boards: /WE moves there, A4 becomes SDA
        if pin in parts['A1'][4]:
            parts['A1'][4][pin] = 'PROG_WE'
    for pin, net in (('A4', 'SDA'), ('A5', 'SCL'), ('23', 'SDA'), ('24', 'SCL')):
        if pin in parts['A1'][4]:
            parts['A1'][4][pin] = net
    parts.update({
        'U1': ('Interface_Expansion:MCP23017_SP', 'MCP23017-E/SP', 'Package_DIP:DIP-28_W7.62mm_Socket', (150, 100), mcp),
        'R1': ('Device:R', '4k7', R, (250, 60), {'1': '+5V', '2': 'SDA'}),
        'R2': ('Device:R', '4k7', R, (265, 60), {'1': '+5V', '2': 'SCL'}),
        'C1': ('Device:C', '100n', C100N, (185, 60), {'1': '+5V', '2': 'GND'}),
    })
    place = {k: v for k, v in base['place'].items() if k not in ('U1', 'U2', 'C1', 'C4')}
    place.update({'U1': u1, 'R1': r1, 'R2': r2, 'C1': c1})
    labels = {k: v for k, v in base.get('labels', {}).items() if k not in ('C1', 'C4')}
    labels['C1'] = c1_label
    return dict(base, name=base['name'] + '-mcp23017', title=base['title'] + ' (MCP23017)',
                note=base['note'].replace('2x 74HC595 (SPI: D11, D13, Latch A2)', 'MCP23017 (I2C 0x20, SDA A4, SCL A5)'),
                parts=parts, place=place, labels=labels,
                texts=[(t.replace(' v2.0', ' MCP v2.0'), x, y, sz) for t, x, y, sz in base['texts']])


# MCP23017 turned (pin 1 top right) so that VDD/VSS (pins 9/10) face the free strip above it; C1 sits right there (v2.0).
UNO_MCP = mcp_variant(UNO, 'mcp', ('at', (150.82, 138.48), 270), ('pads', (154.2, 140.5), (154.2, 148.12)),
                      ('pads', (157.4, 140.5), (157.4, 148.12)), ('pads', (127.96, 135.3), (132.96, 135.3)), (123.5, 135.3, 0))
NANO_MCP = mcp_variant(NANO, 'mcp', ('at', (NX + 46.02, NY + 29.98), 270), ('pads', (NX + 50, NY + 28), (NX + 57.62, NY + 28)),
                       ('pads', (NX + 50, NY + 32), (NX + 57.62, NY + 32)), ('pads', (NX + 23.16, NY + 26.3), (NX + 28.16, NY + 26.3)),
                       (NX + 19.4, NY + 26.3, 0))

BOARDS = {'uno': UNO, 'mega': MEGA, 'nano': NANO, 'uno-mcp23017': UNO_MCP, 'nano-mcp23017': NANO_MCP}
