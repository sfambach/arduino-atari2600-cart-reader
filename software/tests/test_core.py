
import pytest

from acr import rom, updates
from acr.demo_rom import build
from acr.gamedb import GameDatabase, parse_dat, parse_stella
from acr.library import Library
import pathlib

import acr
from acr.reader import Port, Reader, ReaderError, board_title, detect
from acr.simulator import SimulatedCartridge, SimulatedSerial


def rom_of(kb):
    # every 4K bank different, 2K halves different
    return bytes((i * 7 + (i >> 11) * 13) & 0xFF for i in range(kb * 1024))


def reader_with(data, reversed_=False):
    r = Reader(SimulatedSerial(SimulatedCartridge(data, reversed_)))
    r.connect()
    return r


def test_hello_and_status():
    r = reader_with(rom_of(4))
    assert r.hello.board == "UNO_MCP23017" and r.hello.protocol == 1
    s = r.status()
    assert s.orientation_ok and s.supply == 984


def test_reversed_cartridge_is_refused():
    r = reader_with(rom_of(4), reversed_=True)
    assert not r.status().orientation_ok
    with pytest.raises(ReaderError, match="wrong way round"):
        r.dump("4K")


@pytest.mark.parametrize("kb,scheme", [(2, "2K"), (4, "4K"), (8, "F8"), (16, "F6"), (32, "F4")])
def test_auto_detection(kb, scheme):
    data = rom_of(kb)
    found = rom.detect(reader_with(data).dump(rom.PROBE_SCHEME))
    assert found.scheme == scheme
    # Reading a hotspot switches the bank, so those bytes come from the bank it selects (as on a real 2600)
    hot = {"F8": range(0xFF8, 0xFFA), "F6": range(0xFF6, 0xFFA), "F4": range(0xFF4, 0xFFC)}.get(scheme, ())
    masked = [i for i in range(len(data)) if (i & 0xFFF) not in hot]
    assert len(found.rom) == len(data)
    assert all(found.rom[i] == data[i] for i in masked)


def test_crc_mismatch_is_reported():
    serial = SimulatedSerial(SimulatedCartridge(rom_of(4)))
    r = Reader(serial)
    r.connect()
    original = serial._dump

    def broken(scheme):
        original(scheme)
        serial.out[100] ^= 0xFF
    serial._dump = broken
    with pytest.raises(ReaderError, match="checksum"):
        r.dump("4K")


def test_progress_reaches_total():
    seen = []
    reader_with(rom_of(8)).dump("F8", progress=lambda d, t: seen.append((d, t)))
    assert seen[-1] == (8192, 8192)


def test_schemes_listed():
    names = [s.name for s in reader_with(rom_of(4)).schemes()]
    assert "F8" in names and "3F" in names


def test_demo_rom_vectors():
    data = build()
    assert len(data) == 4096 and rom.reset_vector(data) == 0xF000


def test_differences():
    assert rom.differences(b"abc", b"abd") == [2]
    assert rom.differences(b"ab", b"abcd") == [2, 3]


def test_parse_dat():
    text = 'game (\n\tname "Pitfall! (USA)"\n\tregion "USA"\n\trom ( name "x.a26" size 4096 crc 1 md5 ' \
           '3e90cf23106f2e08b2781e41299de556 sha1 0 )\n)\n'
    assert parse_dat(text) == {"3E90CF23106F2E08B2781E41299DE556": "Pitfall! (USA)"}


STELLA = ('"Cart.MD5" "0123456789abcdef0123456789abcdef"\n"Cart.Name" "Freeway Rabbit (32 in 1) (1988) (Atari) (PAL)"\n'
          '"Bezel.Name" "Freeway (USA)"\n""\n\n'
          '"Cart.MD5" "3e90cf23106f2e08b2781e41299de556"\n"Cart.Name" "Pitfall! (1982) (Activision)"\n""\n')


def test_parse_stella():
    assert parse_stella(STELLA)["0123456789ABCDEF0123456789ABCDEF"] == \
        ("Freeway Rabbit (32 in 1) (1988) (Atari) (PAL)", "Freeway (USA)")


def test_titles_from_both_lists(tmp_path):
    (tmp_path / "atari2600.dat").write_text('game (\n\tname "Pitfall! (USA)"\n\trom ( md5 3e90cf23106f2e08b2781e41299de556 )\n)\n')
    (tmp_path / "stella.pro").write_text(STELLA)
    db = GameDatabase(tmp_path)
    assert db.title("0123456789abcdef0123456789abcdef", download=False) == "Freeway Rabbit (32 in 1) (1988) (Atari) (PAL)"
    assert db.title("3e90cf23106f2e08b2781e41299de556", download=False) == "Pitfall! (USA)"  # No-Intro wins


def test_library_roundtrip(tmp_path):
    lib = Library(tmp_path)
    game = lib.add(rom_of(4), "Test: Game", "4K")
    assert lib.games()[0].md5 == game.md5
    assert lib.rom(game) == rom_of(4)
    lib.add(rom_of(4), "Test: Game", "4K")
    assert len(lib.games()) == 1
    lib.remove(game)
    assert lib.games() == []


def test_versions():
    assert updates.newer("v0.2.1", "0.2.0")
    assert not updates.newer("0.2.0", "0.2.0")


def test_program_and_firmware_version_match():
    header = pathlib.Path(__file__).resolve().parents[2] / "firmware" / "AtariCartReader" / "version.h"
    assert f'#define FW_VERSION "{acr.__version__}"' in header.read_text()


def test_detect_finds_only_the_reader():
    ports = [Port("/dev/ttyS0", "ttyS0", ""), Port("/dev/ttyUSB0", "USB Serial", "1A86:7523:"),
             Port("/dev/ttyACM0", "Printer", "2341:0043:1")]
    opened = []

    def opener(device):
        opened.append(device)
        if device != "/dev/ttyUSB0":
            raise ReaderError("no answer from the reader")
        return reader_with(rom_of(4))

    found = detect(ports, opener)
    assert sorted(opened) == ["/dev/ttyACM0", "/dev/ttyUSB0"]  # no USB id: never opened
    assert [f.port.device for f in found] == ["/dev/ttyUSB0"]
    assert board_title(found[0].reader.hello.board) == "Uno shield (MCP23017)"


def test_cover_names():
    from acr.gamedb import cover_names
    names = cover_names("RealSports Tennis (USA, Europe) (En,Fr,De,Es,It)")
    assert names[0] == "RealSports Tennis (USA, Europe) (En,Fr,De,Es,It)"
    assert "RealSports Tennis (USA)" in names and names[-1] == "RealSports Tennis"


def test_multicart_read_and_order():
    from acr import multicart
    from acr.simulator import SimulatedMulticart
    games = [bytes([i]) * 2048 for i in range(32)]
    reader = Reader(SimulatedSerial(SimulatedMulticart(games, start=5)))
    reader.connect()
    read = multicart.read_all(reader, pause=0)
    assert len(read) == 32 and multicart.scheme(read) == "32IN1"
    reference = b"".join(games)
    image, title = multicart.assemble(read, {rom.md5(reference): "32 in 1"})
    assert image == reference and title == "32 in 1"


def test_single_game_is_not_a_multicart():
    from acr import multicart
    with pytest.raises(ReaderError, match="not a power-on multicart"):
        multicart.read_all(reader_with(rom_of(4)), pause=0)


def test_multicart_split_and_identify():
    from acr import multicart
    games = [rom_of(2) for _ in range(4)]
    games = [bytes([i]) + g[1:] for i, g in enumerate(games)]
    image = b"".join(games)
    assert multicart.split(image, "4IN1") == games
    found = multicart.identify(games, {rom.md5(games[1]): "Known"})
    assert [t for _, t in found] == [None, "Known", None, None]
    with pytest.raises(ValueError):
        multicart.split(image, "F8")


def test_selftest_parse_joins_shorts():
    from acr import selftest
    passed, checks = selftest.parse(["TEST mcp SKIP", "TEST idle OK", "TEST short FAIL D0/9-D1/10",
                                     "TEST short FAIL D1/10-D0/9", "TEST supply_off OK 3", "END FAIL"])
    assert not passed
    short = [c for c in checks if c.id == "short"][0]
    assert short.failed and short.details == ["D0/9-D1/10", "D1/10-D0/9"]
    assert selftest.hint(short) and not selftest.hint(checks[0])


def test_selftest_through_the_reader():
    from acr import selftest
    r = reader_with(rom_of(4))
    passed, checks = selftest.parse(r.selftest(selftest.EMPTY_SLOT))
    assert passed and {c.id for c in checks} >= {"mcp", "idle", "short", "supply_on"}
    r.port.faults["supply_on"] = "FAIL 12"
    passed, checks = selftest.parse(r.selftest(selftest.EMPTY_SLOT))
    assert not passed and "BC327" in selftest.hint([c for c in checks if c.failed][0])
    passed, _ = selftest.parse(reader_with(rom_of(4), reversed_=True).selftest(selftest.CARTRIDGE))
    assert not passed


def test_every_selftest_text_is_translated():
    import re
    from acr import i18n
    source = (pathlib.Path(acr.__file__).parent / "selftest.py").read_text()
    texts = re.findall(r'tr\(((?:"[^"]*"\s*)+)\)', source)
    assert texts
    for t in texts:
        key = "".join(re.findall(r'"([^"]*)"', t))
        assert key in i18n._DE, key


def test_selftest_no_cartridge_replaces_the_follow_up_errors():
    from acr import selftest
    lines = ["TEST orientation OK", "TEST supply_load OK 990", "TEST vector FAIL FFFF",
             "TEST databits FAIL " + " ".join(f"D{i}/{p}=1" for i, p in enumerate([9, 10, 11, 13, 14, 15, 16, 17])),
             "TEST addrbits FAIL A0/8 A1/7", "TEST stable OK FFFF FFFF", "END FAIL"]
    passed, checks = selftest.parse(lines)
    assert not passed
    assert [c.id for c in checks if c.failed] == ["no_cartridge"]
    assert "slot pin 23" in selftest.hint([c for c in checks if c.failed][0])


def test_simulator_refuses_data_lines_with_supply():
    reader = reader_with(bytes(range(256)) * 16)
    reader.supply(True)
    with pytest.raises(ReaderError, match="empty slot"):
        reader.set_lines(0, 1)
    assert reader.set_lines(0x1001, 0) == 1
