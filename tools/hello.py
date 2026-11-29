#!/usr/bin/env python3
"""Ask a reader for its HELLO line (firmware version and board), e.g. right after flashing.

usage: hello.py <port>      exit 0 = firmware answered, 1 = no answer
"""
import sys
import time

BAUD = 115200  # must match SERIAL_BAUD in firmware/AtariCartReader/config.h


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        import serial
    except ImportError:
        print("pyserial missing (pip install pyserial): cannot ask the reader")
        return 1
    try:
        port = serial.Serial(sys.argv[1], BAUD, timeout=1)  # opening resets the Arduino
    except serial.SerialException as e:
        print(f'Cannot open {sys.argv[1]}: {e}')
        return 1
    with port:
        deadline = time.monotonic() + 5
        asked = False
        while time.monotonic() < deadline:
            line = port.readline().decode('ascii', errors='replace').strip()
            if line.startswith('HELLO'):
                parts = line.split()
                print(f'Reader answers: firmware {parts[2]}, board {parts[3]}, protocol {parts[4]}')
                return 0
            if not line and not asked and time.monotonic() > deadline - 3:
                port.write(b'H\n')
                asked = True
    print('No HELLO from the reader (test sketch flashed, wrong port, or firmware not running)')
    return 1


if __name__ == '__main__':
    sys.exit(main())
