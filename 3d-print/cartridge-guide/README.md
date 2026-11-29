# Cartridge guide (3D print)

A cap that sits on cartridge slot B (on pin headers; cavity 25 mm high since 2026-11-29, see below)
and guides the cartridge onto the slot. Drawing and assumptions: [`drawing/`](drawing/).

| File | What |
|---|---|
| `cartridge_guide.scad` | OpenSCAD source (parameters at the top) |
| `cartridge_guide.py` | Same geometry built with `manifold3d`, writes the STL |
| `cartridge_guide.stl` | Tapered ends, feet on the PCB |
| `cartridge_guide_gerade.stl` | Variant 2 (`--straight`): ends straight down to the PCB, no step, no gap |

- Sleeve, PCB slit (2.1 mm off centre), key holes and door openers are taken from
  `vcsslot.stl` by RabbitEngineering (Thingiverse 618065, CC BY-NC).
- Print upright, feet on the bed, no supports (slopes 25° from vertical, feet 60 mm). The top over the
  slot is a 37.6 mm bridge on side B.
- Fixed with two M2.5 screws from below through the PCB. The feet now sit on the PCB (no gap left);
  if the slot is taller than 25 mm, the cap rests on the slot and the feet stay slightly above the PCB.
- The STL was generated with `python3 cartridge_guide.py`; the `.scad` file has not been
  rendered in OpenSCAD yet.
- Variant 2 covers the full 74.2 × 15.2 mm on the PCB. Only 61 × 17 mm around the slot was checked to be free of parts.

## Mounting direction

Checked by Stefan on the test print (2026-11-15): side A (closed) sits over pins 13–24, the cartridge label side. Side B (open) sits over pins 1–12.

## Changes after the first test print (2026-11-15)

- Slope-to-side corner on both ends rounded (r = 6 mm), so the overhang fades out instead of ending in a sharp edge; feet and top stay square.
- Opener tips chamfered by 0.5 mm.
- The openers are small (6.6 × 1.9 mm): set a minimum layer time of 15 s in the slicer so they can cool (10 s was not enough on the first print, Stefan 2026-11-15).
- Second print: the lower slope edges looked sunken (2026-11-15). Feet widened from 51 to 60 mm, so the slopes are 25° instead of 38° from vertical; the feet stay inside the 61 mm checked free around the slot.
- `cartridge_guide.scad` has the new foot width, but not the rounding and chamfer yet; the STL comes from `cartridge_guide.py`.

## License

CC BY-NC, like `vcsslot.stl` by RabbitEngineering (Thingiverse 618065) it is derived from: attribution required, no commercial use. This folder is not covered by the repository's GPLv3.

## Changes for board version 2.0 (2026-11-29)

- 2 × 1 mm cut off at the bottom (Stefan, twice on 2026-11-29): cavity height 27 → 25 mm, so the guide sits 2 mm lower on the slot; the tapered variant has no gap under the feet any more. Not printed yet.
