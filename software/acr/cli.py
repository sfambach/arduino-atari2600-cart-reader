"""Command line: python -m acr.cli <port|auto> status | list | read <file> [scheme] [kb]"""
from __future__ import annotations

import argparse
import sys

from . import rom
from .reader import Reader, ReaderError, board_title, detect, list_ports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="acr", description="Atari 2600 Cart Reader")
    parser.add_argument("port", help="serial port, or auto to search every USB serial port")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    sub.add_parser("list")
    read = sub.add_parser("read")
    read.add_argument("file")
    read.add_argument("scheme", nargs="?", default="auto")
    read.add_argument("kb", nargs="?", type=int)
    args = parser.parse_args(argv)

    try:
        if args.port.lower() == "auto":
            found = detect(list_ports())
            if len(found) != 1:
                for f in found:
                    f.reader.close()
                raise ReaderError("no reader found" if not found else
                                  "several readers found: " + ", ".join(f.port.device for f in found))
            reader = found[0].reader
            print(f"reader on {found[0].port.device}")
        else:
            reader = Reader.open(args.port)
        print(f"firmware {reader.hello.version}, board {board_title(reader.hello.board)}")
        if args.command == "status":
            s = reader.status()
            print(f"orientation {'ok' if s.orientation_ok else 'reversed'}, supply {s.supply}")
        elif args.command == "list":
            for s in reader.schemes():
                print(f"{s.name} {s.kb}K")
        else:
            progress = lambda done, total: print(f"\r{done}/{total}", end="", file=sys.stderr)
            if args.scheme.lower() == "auto":
                found = rom.detect(reader.dump(rom.PROBE_SCHEME, progress=progress))
                scheme, data = found.scheme, found.rom
            else:
                scheme, data = args.scheme.upper(), reader.dump(args.scheme, args.kb, progress)
            print(file=sys.stderr)
            with open(args.file, "wb") as f:
                f.write(data)
            print(f"{args.file}: {len(data)} bytes, scheme {scheme}, md5 {rom.md5(data)}")
        reader.close()
    except ReaderError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
