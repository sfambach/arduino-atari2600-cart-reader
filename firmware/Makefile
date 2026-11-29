# Builds and uploads the firmware with arduino-cli; board and version are set here instead of in config.h.
#   make BOARD=UNO_MCP23017                 build one board -> build/AtariCartReader-UNO_MCP23017.hex
#   make all                                build every board
#   make upload BOARD=NANO PORT=/dev/ttyUSB0
#   make BOARD=MEGA VERSION=0.2.4           version other than the one in AtariCartReader/version.h
#   make upload BOARD=NANO PORT=/dev/ttyUSB0 SKETCH=01_bus_test   a board test sketch from ../test instead
#   make ports                              list serial ports with the boards arduino-cli recognises
BOARDS := MEGA UNO UNO_MCP23017 NANO NANO_MCP23017
BOARD ?= UNO_MCP23017
VERSION ?= $(shell sed -n 's/^\#define FW_VERSION "\(.*\)"/\1/p' AtariCartReader/version.h)
ARDUINO_CLI ?= arduino-cli
PORT ?=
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

.PHONY: hex all upload ports clean
hex:
	@test -n "$(FQBN)" || { echo "unknown BOARD=$(BOARD), one of: $(BOARDS)"; exit 1; }
	$(ARDUINO_CLI) compile --fqbn $(FQBN) --build-property 'compiler.cpp.extra_flags=$(FLAGS)' \
		--output-dir build/$(SKETCH)/$(BOARD) $(SKETCH_DIR)
	cp build/$(SKETCH)/$(BOARD)/$(SKETCH).ino.hex $(HEX)
	@echo "$(HEX): board $(BOARD), firmware $(VERSION)"

all:
	@for b in $(BOARDS); do $(MAKE) --no-print-directory hex BOARD=$$b || exit 1; done

upload: hex
	@test -n "$(PORT)" || { echo "PORT=... missing, e.g. PORT=/dev/ttyUSB0"; exit 1; }
	$(ARDUINO_CLI) upload --fqbn $(FQBN) --port $(PORT) --input-file $(HEX)

ports:
	$(ARDUINO_CLI) board list

clean:
	rm -rf build
