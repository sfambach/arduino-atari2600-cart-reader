"""Writes the DIP-16/SOIC-16 combo footprints into lib/atari.pretty.

The SOIC sits offset over the DIP: one SOIC pad row between the DIP rows, the other outside.
Same pad numbers = same net, so the router joins SOIC pin n with DIP pin n.
Side L: SOIC pins 1-8 outside the DIP pins 1-8; side R: SOIC pins 9-16 outside the DIP pins 9-16.
"""
import os
import re

SRC = os.environ.get('KICAD7_FOOTPRINT_DIR', '/usr/share/kicad/footprints') + '/Package_DIP.pretty/DIP-16_W7.62mm_Socket.kicad_mod'
OUT = os.path.dirname(os.path.abspath(__file__)) + '/../lib/atari.pretty/'
ROW = 7.62
SPAN = 4.95          # SOIC pad centre to pad centre across the body
PAD = (1.95, 0.6)
INNER = 2.2          # inner SOIC pad centre, measured from the DIP row it sits next to
Y0 = 8.89 - 4.445    # SOIC centred on the DIP length


def soic_x(side):
    if side == 'L':
        return INNER - SPAN, INNER
    return ROW - INNER, ROW - INNER + SPAN


def write(side):
    left, right = soic_x(side)
    name = 'DIP-16_SOIC-16_Combo_%s' % side
    text = open(SRC).read()
    text = text.replace('"DIP-16_W7.62mm_Socket"', '"%s"' % name, 1)
    text = text.replace('DIP-16_W7.62mm_Socket', name)
    text = re.sub(r'\(descr "[^"]*"\)', '(descr "74HC595 either as DIP-16 (socket) or SOIC-16, offset overlay; fit one of them")', text)
    text = re.sub(r'\n  \(fp_line[^\n]*F\.CrtYd[^\n]*', '', text)
    # courtyard: DIP rectangle plus a notch only where the SOIC pads stick out
    top, bot = Y0 - PAD[1] / 2 - 0.25, Y0 + 7 * 1.27 + PAD[1] / 2 + 0.25
    if side == 'L':
        e = left - PAD[0] / 2 - 0.25
        pts = [(-1.55, -1.6), (9.15, -1.6), (9.15, 19.4), (-1.55, 19.4), (-1.55, bot), (e, bot), (e, top), (-1.55, top)]
    else:
        e = right + PAD[0] / 2 + 0.25
        pts = [(-1.55, -1.6), (9.15, -1.6), (9.15, top), (e, top), (e, bot), (9.15, bot), (9.15, 19.4), (-1.55, 19.4)]
    extra = ['  (fp_poly (pts %s) (layer "F.CrtYd") (width 0.05) (fill none))' % ' '.join('(xy %.3f %.3f)' % p for p in pts)]
    for i in range(8):
        y = Y0 + i * 1.27
        extra.append('  (pad "%d" smd roundrect (at %.3f %.3f) (size %.2f %.2f) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))'
                     % (i + 1, left, y, *PAD))
        extra.append('  (pad "%d" smd roundrect (at %.3f %.3f) (size %.2f %.2f) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))'
                     % (16 - i, right, y, *PAD))
    # SOIC pin-1 mark
    extra.append('  (fp_circle (center %.3f %.3f) (end %.3f %.3f) (layer "F.SilkS") (width 0.12) (fill solid))'
                 % (left - 1.5, Y0 - 1.0, left - 1.35, Y0 - 1.0))
    text = text.rstrip().rstrip(')') + '\n' + '\n'.join(extra) + '\n)\n'
    open(OUT + name + '.kicad_mod', 'w').write(text)


for s in 'LR':
    write(s)
