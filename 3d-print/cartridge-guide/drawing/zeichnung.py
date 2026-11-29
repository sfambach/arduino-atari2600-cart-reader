# 2D-Massskizze der Cartridge-Fuehrung (3D-Druck), Entwurf 5: Kappe ueber Slot B (Stefan 15.11.2026)
import sys
# --- gemessen (Stefan 14.11.2026) ---
SLOT_TOP = 25.0                          # Hoehe Hohlraum = Slot-Oberkante ueber Platine; 29.11.2026 unten 2 x 1 mm weg (vorher 27, davor 25)
SHELL_IN_L, SHELL_IN_W = 75.0, 15.5      # Cartridge innen
SL_L, SL_W, SL_UP = 37.0, 9.5, 10.0      # Slot B, Oberteil 10 hoch
SL_LOW_W, SL_H = 7.5, 15.5
# --- aus vcsslot.stl (Thingiverse 618065) ---
CAP_L, CAP_W = 74.2, 15.2                # Huelse
OFF = 2.1                                # Platinenschlitz neben der Huelsenmitte (Seite B), gemessen 2,06
OPN_X0, OPN_X1, OPN_T, PIN_H = 21.4, 28.0, 1.9, 6.0   # Klappen-Oeffner (Laschen), in der Platinenebene
NUB_X0, NUB_X1, NUB_W = 28.3, 36.1, 2.7  # Loecher fuer die Nasen der Cartridge, in der Platinenebene
PIN_X = (OPN_X0 + OPN_X1) / 2
# --- Entwurf ---
PLATE = 2.0                              # geschlossene Deckflaeche, liegt auf dem Slot auf (Stefan 15.11.2026)
GAP = 0.0                                # Spalt unter dem Fuss: Schrauben ziehen die Kappe auf den Slot
TOP = SLOT_TOP + PLATE
CLR = 0.3                                # Luft um den Slot
CAV_L, CAV_W = SL_L + 2 * CLR, SL_W + 2 * CLR
SLIT_L, SLIT_W = 35.1, 2.5               # Schlitz fuer die Cartridge-Platine (vcsslot)
HOLE_X, SCREW_D, SCREW_DEPTH = 22.75, 2.2, 10.0   # M2,5 von unten durch die Platine
FOOT_X = 30.0                            # Fuss 60 breit: Schraegen 25 Grad statt 38 (Stefan 15.11.2026, Kanten druckten unsauber)
FULL_Z = 17.0                            # darueber volle Laenge (Fuehrung in der Cartridge)
NUB_DEPTH = 12.0                         # Tiefe der Nasen-Loecher, unten geschlossen (Stefan 15.11.2026)
BAND = 8.5                               # unten max. 8,5 neben der Slotmitte (freie Flaeche 61 x 17)
STEP_Z = SLOT_TOP + PLATE - 18.5         # Unterkante Cartridge (Slot ragt 18,5 ins Gehaeuse, gemessen 14.11.)
S = 9
RED, DIM, PIN, ADPC = '#c0392b', '#1f5fbf', '#c47a00', '#d9c7a0'
out = []
def f(v): return f'{v:.1f}'.replace('.', ',').replace(',0', '') if abs(v - round(v)) < 1e-6 else f'{v:.1f}'.replace('.', ',')
def ln(x1, y1, x2, y2, c='#222', w=1.6, dash=None):
    out.append(f'<line x1="{x1*S:.1f}" y1="{y1*S:.1f}" x2="{x2*S:.1f}" y2="{y2*S:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def rect(x, y, w, h, fill='#e8e8e8', c='#222', dash=None):
    out.append(f'<rect x="{x*S:.1f}" y="{y*S:.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{fill}" stroke="{c}" stroke-width="1.6"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def circ(x, y, d, fill='white', c='#222'):
    out.append(f'<circle cx="{x*S:.1f}" cy="{y*S:.1f}" r="{d/2*S:.1f}" fill="{fill}" stroke="{c}" stroke-width="1.4"/>')
def txt(x, y, t, size=13, c='#222', anchor='middle', rot=0, bold=False):
    tr = f' transform="rotate({rot} {x*S:.1f} {y*S:.1f})"' if rot else ''
    out.append(f'<text x="{x*S:.1f}" y="{y*S:.1f}" font-family="DejaVu Sans, sans-serif" font-size="{size}" fill="{c}" text-anchor="{anchor}"' + (' font-weight="bold"' if bold else '') + f'{tr}>{t}</text>')
def dimh(x1, x2, y, t, c=DIM):
    ln(x1, y, x2, y, c, 1.1); ln(x1, y - .8, x1, y + .8, c, 1.1); ln(x2, y - .8, x2, y + .8, c, 1.1)
    txt((x1 + x2) / 2, y - .5, t, 12, c)
def dimv(x, y1, y2, t, c=DIM, left=True):
    ln(x, y1, x, y2, c, 1.1); ln(x - .8, y1, x + .8, y1, c, 1.1); ln(x - .8, y2, x + .8, y2, c, 1.1)
    txt(x - .6 if left else x + .6, (y1 + y2) / 2, t, 12, c, 'middle', -90 if left else 90)

def hline(y, x0, x1, c='#999'): ln(x0, y, x1, y, c, 1, '4,3')
def poly(pts, fill='#dfe9f7', c='#222'):
    out.append('<polygon points="' + ' '.join(f'{x*S},{y*S}' for x, y in pts) + f'" fill="{fill}" stroke="{c}" stroke-width="1.6"/>')

# --- Draufsicht (Deckflaeche) ---
ox, oy = 16, 24
cx, cy = ox + CAP_L / 2, oy + CAP_W / 2
sy = cy + OFF
txt(cx, oy - 10, 'Draufsicht', 15, bold=True)
rect(ox, oy, CAP_L, CAP_W, fill='#dfe9f7')
rect(cx - CAV_L / 2, sy - CAV_W / 2, CAV_L, CAV_W, fill='none', c='#888', dash='4,3')
rect(cx - SLIT_L / 2, sy - SLIT_W / 2, SLIT_L, SLIT_W, fill='white')
for s in (-1, 1):
    rect(cx + s * (OPN_X0 + OPN_X1) / 2 - (OPN_X1 - OPN_X0) / 2, sy - OPN_T / 2, OPN_X1 - OPN_X0, OPN_T, fill='#7aa0d8')
    rect(cx + s * (NUB_X0 + NUB_X1) / 2 - (NUB_X1 - NUB_X0) / 2, sy - NUB_W / 2, NUB_X1 - NUB_X0, NUB_W, fill='white')
    circ(cx + s * HOLE_X, sy, SCREW_D, 'none', '#999')
hline(cy, ox - 2, ox + CAP_L + 2)
dimh(ox, ox + CAP_L, oy - 3, f(CAP_L))
dimh(cx - SLIT_L / 2, cx + SLIT_L / 2, oy + CAP_W + 3.5, f(SLIT_L) + ' × ' + f(SLIT_W) + ' Schlitz')
dimh(cx - OPN_X1, cx + OPN_X1, oy + CAP_W + 7, f(2 * OPN_X1) + ' Öffner (6,6 × 1,9)')
dimh(cx - NUB_X1, cx + NUB_X1, oy - 6.5, f(2 * NUB_X1) + ' Löcher für die Nasen (7,8 × 2,7)')
dimh(cx - HOLE_X, cx + HOLE_X, oy + CAP_W + 10.5, f(2 * HOLE_X) + ' Schrauben M2,5 (von unten)')
dimv(ox + CAP_L + 3, oy, oy + CAP_W, f(CAP_W), left=False)
dimv(ox - 2.5, cy, sy, f(OFF), RED)
txt(ox + 1, oy + 1.8, 'Seite A = Pins 13–24 (Etikett)', 11, '#555', 'start')
txt(ox + 1, oy + CAP_W - .8, 'Seite B = Pins 1–12', 11, '#555', 'start')
txt(cx, sy - 3.2, 'Slot B darunter (gestrichelt)', 10, '#888')

# --- Ansicht laengs ---
lx, base = 16, 100
lcx = lx + CAP_L / 2
txt(lcx, base - TOP - PIN_H - 6, 'Ansicht von Seite A (verdeckte Kanten gestrichelt)', 15, bold=True)
ln(lx - 4, base, lx + CAP_L + 4, base, '#2e7d32', 2.2)
poly([(lcx - FOOT_X, base - GAP), (lcx - CAP_L / 2, base - FULL_Z), (lcx - CAP_L / 2, base - TOP),
      (lcx + CAP_L / 2, base - TOP), (lcx + CAP_L / 2, base - FULL_Z), (lcx + FOOT_X, base - GAP)])
# Ansicht: Seite A ist eine durchgehende Wand, verdeckte Kanten gestrichelt
rect(lcx - CAV_L / 2, base - SLOT_TOP, CAV_L, SLOT_TOP - GAP, fill='none', c='#777', dash='4,3')
rect(lcx - SLIT_L / 2, base - TOP, SLIT_L, PLATE, fill='none', c='#777', dash='2,2')
rect(lcx - SL_L / 2 + .4, base - SLOT_TOP + .4, SL_L - .8, SL_H - .8, fill='none', c='#aaa', dash='2,3')
for s in (-1, 1):
    rect(lcx + OPN_X0 if s > 0 else lcx - OPN_X1, base - TOP - PIN_H, OPN_X1 - OPN_X0, PIN_H, fill='#7aa0d8')
    rect(lcx + s * NUB_X0 if s > 0 else lcx - NUB_X1, base - TOP, NUB_X1 - NUB_X0, NUB_DEPTH, fill='none', c='#777', dash='4,3')
    rect(lcx + s * HOLE_X - SCREW_D / 2, base - GAP - SCREW_DEPTH, SCREW_D, SCREW_DEPTH, fill='white', c='#999', dash='3,2')
    ln(lcx + s * HOLE_X, base + 4, lcx + s * HOLE_X, base - SCREW_DEPTH + 1, '#555', 1.2, '2,2')
txt(lcx, base - SLOT_TOP + 7, 'Slot B (verdeckt)', 11, '#777')
dimv(lx - 9, base - TOP, base, f(TOP))
dimv(lx - 13, base - SLOT_TOP, base, f(SLOT_TOP) + ' Slot')
dimv(lx - 5, base - FULL_Z, base, f(FULL_Z))
dimv(lx + CAP_L + 4, base - TOP - PIN_H, base - TOP, f(PIN_H), left=False)
dimv(lx + CAP_L + 4, base - TOP, base - SLOT_TOP, f(PLATE), RED, left=False)
dimh(lcx - FOOT_X, lcx + FOOT_X, base + 6, f(2 * FOOT_X) + ' Fuß')
dimv(lcx + FOOT_X + 1, base - GAP, base, f(GAP) + ' Spalt', RED, left=False)
txt(lcx + OPN_X1 + .5, base - TOP - 3, 'Öffner', 10, '#555', 'start')
dimv(lx + CAP_L + 9, base - TOP, base - TOP + NUB_DEPTH, f(NUB_DEPTH), RED, left=False)
txt(lcx + HOLE_X + 2.5, base + 3.5, 'Schraube', 10, '#555', 'start')

# --- Schnitt quer ---
qx, qb = 26, 160
qcx = qx + CAP_W / 2
qsy = qcx + OFF
txt(qcx + 14, qb - TOP - 15, 'Schnitt quer', 15, bold=True)
ln(qx - 12, qb, qx + CAP_W + 12, qb, '#2e7d32', 2.2)
# Seite A massiv, Deckflaeche, Seite B offen
poly([(qcx - CAP_W / 2, qb - GAP), (qcx - CAP_W / 2, qb - TOP),
      (qsy - SLIT_W / 2, qb - TOP), (qsy - SLIT_W / 2, qb - SLOT_TOP), (qsy - CAV_W / 2, qb - SLOT_TOP), (qsy - CAV_W / 2, qb - GAP)])
poly([(qsy + SLIT_W / 2, qb - TOP), (qcx + CAP_W / 2, qb - TOP), (qcx + CAP_W / 2, qb - SLOT_TOP), (qsy + SLIT_W / 2, qb - SLOT_TOP)])
rect(qsy - SL_W / 2, qb - SLOT_TOP, SL_W, SL_UP, fill='#e8e8e8', c='#777')
rect(qsy - SL_LOW_W / 2, qb - SLOT_TOP + SL_UP, SL_LOW_W, SL_H - SL_UP, fill='#e8e8e8', c='#777')
rect(qsy - 2.5 - 1.27, qb - (SLOT_TOP - SL_H), 7.62 - 1.27, SLOT_TOP - SL_H, fill='#555', c='#333')
rect(qcx - SHELL_IN_W / 2, qb - TOP - 10, SHELL_IN_W, TOP + 10 - STEP_Z, fill='none', c='#aaa', dash='4,3')
dimh(qcx - CAP_W / 2, qcx + CAP_W / 2, qb - TOP - 3, f(CAP_W))
dimv(qx - 8, qb - STEP_Z, qb, f(STEP_Z) + ' Cartridge-Unterkante')
dimv(qx - 12, qb - TOP, qb, f(TOP))
txt(qcx + CAP_W / 2 + 1.5, qb - 18, 'Seite B neben dem', 10, RED, 'start')
txt(qcx + CAP_W / 2 + 1.5, qb - 16, 'Slot offen (0,4 Wand)', 10, RED, 'start')
txt(qcx - SHELL_IN_W / 2, qb - TOP - 11, 'Cartridge innen', 10, '#888', 'start')

# --- Hinweise ---
nx, ny = 62, 124
notes = [('Prinzip (Stefan 15.11.2026):', '#222', True),
         ('Kappe wird über Slot B gesteckt, oben geschlossen.', '#222', False),
         ('Deckfläche 2 liegt auf dem Slot auf (25 über Platine).', '#222', False),
         ('Unten 2 Spalt: Schrauben ziehen die Kappe auf den Slot.', '#222', False),
         ('Volle Länge 74,2 nur oben, seitlich schräg zum Fuß 60.', '#222', False),
         ('2 Schrauben M2,5 von unten durch die Platine.', '#222', False),
         ('Aus vcsslot.stl übernommen:', '#222', True),
         ('Schlitz 35,1 × 2,5, Versatz 2,1 zu Seite B.', '#222', False),
         ('Öffner 6,6 × 1,9, 6 hoch; Nasen-Löcher 7,8 × 2,7.', '#222', False),
         ('Druck von unten nach oben, Öffner mitgedruckt.', '#222', False),
         ('Schrägen 25° zur Senkrechten, ohne Stützen.', '#222', False),
         ('Offen (rot):', RED, True),
         ('Nasen-Löcher 12 tief, unten geschlossen.', RED, False),
         ('Seite A ohne Absatz bis zum Fuß.', '#222', False)]
for i, (t, c, b) in enumerate(notes):
    txt(nx, ny + i * 2.3, t, 12, c, 'start', bold=b)
w, h = 112 * S, 166 * S
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/>' + \
      f'<text x="{w/2}" y="30" font-family="DejaVu Sans, sans-serif" font-size="20" font-weight="bold" text-anchor="middle">Cartridge-Führung für Slot B – Entwurf 5 (Kappe)</text>' + \
      f'<text x="{w/2}" y="54" font-family="DejaVu Sans, sans-serif" font-size="13" fill="#555" text-anchor="middle">Maße in mm. Idee Stefan 15.11.2026, Hülse nach vcsslot.stl (Thingiverse 618065). Rot = Annahme/offen.</text>' + ''.join(out) + '</svg>'
open(sys.argv[1], 'w').write(svg)
