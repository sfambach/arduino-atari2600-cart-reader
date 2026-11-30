#pragma once

// Firmware version, reported in HELLO. The Makefile (firmware/Makefile) and the release workflow pass the
// release version with -DFW_VERSION; this value is used by a build from the Arduino IDE.
// Must match __version__ in software/acr/__init__.py (checked by software/tests/test_core.py).
#if !defined(FW_VERSION)
#define FW_VERSION "0.2.11"
#endif
