# Builds and uploads the firmware with arduino-cli; board and version are set here instead of in config.h.
#   make                                    help
#   make hex BOARD=UNO_MCP23017             build one board -> build/AtariCartReader-UNO_MCP23017.hex
#   make all                                build every board
#   make upload BOARD=NANO PORT=/dev/ttyUSB0
#   make hex BOARD=MEGA VERSION=0.2.4           version other than the one in AtariCartReader/version.h
#   make upload BOARD=NANO PORT=/dev/ttyUSB0 SKETCH=01_bus_test   a board test sketch from ../test instead
#   make ports                              list serial ports with the boards arduino-cli recognises
BOARDS := MEGA UNO UNO_MCP23017 NANO NANO_MCP23017
BOARD ?= UNO_MCP23017
VERSION ?= $(shell sed -n 's/^\#define FW_VERSION "\(.*\)"/\1/p' AtariCartReader/version.h)
ARDUINO_CLI ?= arduino-cli
PORT ?=
PYTHON ?= $(firstword $(wildcard ../software/.venv/bin/python ../software/.venv/Scripts/python.exe) python3)
SKETCH ?= AtariCartReader
SKETCH_DIR = $(if $(filter AtariCartReader,$(SKETCH)),AtariCartReader,../test/$(SKETCH))

FQBN_MEGA := arduino:avr:mega
FQBN_UNO := arduino:avr:uno
FQBN_UNO_MCP23017 := arduino:avr:uno
FQBN_NANO := arduino:avr:nano
FQBN_NANO_MCP23017 := arduino:avr:nano
FQBN = $(FQBN_$(BOARD))
FLAGS = -DBOARD_SET_BY_BUILD -DBOARD_$(BOARD) -DFW_VERSION="$(VERSION)"
HEX = build/$(SKETCH)-$(BOARD).hex

.DEFAULT_GOAL := help
.PHONY: help hex all upload check ports clean cli

# arduino-cli and the AVR core are needed for hex, all, upload and ports
cli:
	@command -v $(ARDUINO_CLI) >/dev/null 2>&1 || { \
	  echo "arduino-cli not found. Install it:"; \
	  echo "  curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | BINDIR=~/.local/bin sh"; \
	  echo "  (or see https://arduino.github.io/arduino-cli/latest/installation/), then:"; \
	  echo "  arduino-cli core install arduino:avr"; \
	  echo "Already installed elsewhere: make ... ARDUINO_CLI=/path/to/arduino-cli"; exit 1; }
	@$(ARDUINO_CLI) core list 2>/dev/null | grep -q '^arduino:avr' || { \
	  echo "Arduino AVR core missing. Install it once with:"; \
	  echo "  $(ARDUINO_CLI) core update-index && $(ARDUINO_CLI) core install arduino:avr"; exit 1; }
help:
	@echo "Atari 2600 Cart Reader firmware (arduino-cli)"
	@echo ""
	@echo "  make hex BOARD=<board>                 build -> build/<sketch>-<board>.hex"
	@echo "  make upload BOARD=<board> PORT=<port>  build and flash"
	@echo "  make all                               build every board"
	@echo "  make check PORT=<port>                 ask the reader for firmware version and board"
	@echo "  make ports                             list serial ports and recognised boards"
	@echo "  make clean                             delete build/"
	@echo ""
	@echo "Options:"
	@echo "  BOARD=   $(BOARDS)   (now: $(BOARD))"
	@echo "  PORT=    e.g. /dev/ttyUSB0, /dev/ttyACM0, COM3"
	@echo "  VERSION= firmware version (now: $(VERSION), from AtariCartReader/version.h)"
	@echo "  SKETCH=  AtariCartReader (default) or a test sketch: $(notdir $(wildcard ../test/0*))"
	@echo ""
	@echo "Example: make upload BOARD=UNO_MCP23017 PORT=/dev/ttyUSB0"
	@echo "Once: install arduino-cli, then: arduino-cli core install arduino:avr"

hex: cli
	@test -n "$(FQBN)" || { echo "unknown BOARD=$(BOARD), one of: $(BOARDS)"; exit 1; }
	$(ARDUINO_CLI) compile --fqbn $(FQBN) --build-property 'compiler.cpp.extra_flags=$(FLAGS)' \
		--output-dir build/$(SKETCH)/$(BOARD) $(SKETCH_DIR)
	cp build/$(SKETCH)/$(BOARD)/$(SKETCH).ino.hex $(HEX)
	@echo "$(HEX): board $(BOARD), firmware $(VERSION)"

all: cli
	@for b in $(BOARDS); do $(MAKE) --no-print-directory hex BOARD=$$b || exit 1; done

upload: hex
	@test -n "$(PORT)" || { echo "PORT=... missing, e.g. PORT=/dev/ttyUSB0"; exit 1; }
	@case "$(BOARD)" in \
	 NANO*) $(ARDUINO_CLI) upload --verbose --verify --fqbn arduino:avr:nano:cpu=atmega328old --port $(PORT) --input-file $(HEX) || \
	        { echo "Old Nano bootloader (57600) does not answer - trying the new one (115200)"; \
	          $(ARDUINO_CLI) upload --verbose --verify --fqbn arduino:avr:nano --port $(PORT) --input-file $(HEX); };; \
	 *) $(ARDUINO_CLI) upload --verbose --verify --fqbn $(FQBN) --port $(PORT) --input-file $(HEX);; esac
	@echo "Upload OK (verified): $(SKETCH) $(VERSION) for $(BOARD) on $(PORT)"
	@if [ "$(SKETCH)" = AtariCartReader ]; then $(PYTHON) ../tools/hello.py $(PORT); \
	 else echo "Test sketch: open the serial monitor, e.g. arduino-cli monitor -p $(PORT) -c baudrate=115200"; fi

check:
	@test -n "$(PORT)" || { echo "PORT=... missing, e.g. PORT=/dev/ttyUSB0"; exit 1; }
	@$(PYTHON) ../tools/hello.py $(PORT)

ports: cli
	$(ARDUINO_CLI) board list

clean:
	rm -rf build
