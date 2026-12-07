#!/usr/bin/env python3
"""Check the meter clock's board against its schematic's netlist and against what the design is meant to be.
Writes nothing; prints the report that is kept in docs/CHECKS.txt.

Run it with KiCad's own Python (it needs the pcbnew module), from the repository's top folder:

  KCLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
  KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
  $KCLI sch export netlist --format kicadsexpr -o /tmp/mc.net kicad/meter-clock.kicad_sch
  $KCLI sch erc --severity-all --format json -o /tmp/mc-erc.json kicad/meter-clock.kicad_sch
  $KCLI pcb drc --schematic-parity --severity-all --format json -o /tmp/mc-drc.json kicad/meter-clock.kicad_pcb
  $KPY tools/check_board.py kicad/meter-clock.kicad_pcb /tmp/mc.net /tmp/mc-drc.json /tmp/mc-erc.json

The footprints copied from KiCad's libraries are compared with KiCad's own, which are looked for in KiCad's usual
folder (or in KICAD10_FOOTPRINT_DIR).

The last two arguments may be left out. "ok" lines are facts that hold; a "WRONG" line is one that does not, and the
script then ends with a non-zero status. The numbers under WANT are the design's own: change them when the design
is changed on purpose.
"""
import collections
import json
import math
import os
import re
import sys

import pcbnew

mm = pcbnew.ToMM

# ---- what the design is meant to be --------------------------------------------------------------------------
PARTS = {            # reference: (value, footprint)
    'BAT1': ('CR1220', 'CR1220-THM'), 'C1': ('20p', 'C025-024X044'), 'C2': ('20p', 'C025-024X044'),
    'C3': ('100n', 'C025-024X044'), 'C4': ('100n', 'C025-024X044'), 'C5': ('100n', 'C025-024X044'),
    'D1': ('PWR red', 'LED3MM'), 'J3': ('USB mini-B', 'USB_Mini-B_Molex_54819-0519_Horizontal'),
    'JP1': ('FTDI', 'FTDI_DEVICE_SIDE'), 'JP2': ('FTDI 5V', 'PinHeader_1x02_P2.54mm_Vertical'),
    'JP3': ('METERS', 'PinHeader_2x05_P2.54mm_Vertical_Pad1.52mm'), 'R1': ('10k', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal_Drill0.81mm'), 'R2': ('330', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal_Drill0.81mm'), 'R7': ('2.2k', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal_Drill0.81mm'),
    'R10': ('2.2k', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal_Drill0.81mm'), 'S2': ('UP', 'TACTILE-PTH-SIDEEZ'), 'S3': ('DOWN', 'TACTILE-PTH-SIDEEZ'),
    'U1': ('ATmega328P', 'DIL28-3'), 'U2': ('DS1307', 'DIL08'), 'Y1': ('16 MHz', 'Crystal_HC49-4H_Vertical_P4.83mm'),
    'Y2': ('32.768 kHz', 'Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal_P2.54mm')}
HOLES = ('H1', 'H2', 'H3', 'H4')                       # 3.2 mm mounting holes, not plated, not in the schematic
OPTIONAL = ['C3', 'JP1', 'JP2']                        # not fitted as standard (DNP)
HEAD, WASHER = 6.0, 7.0                                # mm across: a screw head and a washer on a mounting hole
PLUG = 11.0                                            # mm across: the body of a USB mini-B plug (a taken figure)
OUTLINE = (68.56, 40.31)                               # mm, between the centres of the outline's lines
POWER = ('GND', 'VCC', 'Net-(JP1-VCC)')                # nets whose tracks are wide
SIGNAL_WIDTH = 0.2032                                  # mm
POWER_MIN = 0.3                                        # mm: no power track narrower than this
TOP_SIDE_NETS = {'VCC', 'Net-(JP1-VCC)'}               # the only nets with track on the top side
NAME_ON_BOARD = ('METER CLOCK', 'rev6-a', 'cottageworker.com')
# pins that must be together on a net, and (True) with nothing else on it
WANT = [
    ('RESET: ATmega pin 1, the pull-up R1 and the optional C3, nothing else',
     {('U1', '1'), ('R1', '2'), ('C3', '2')}, True),
    ('the FTDI header\'s 5 V pin and the jumper JP2 pin 2, nothing else', {('JP1', 'P$4'), ('JP2', '2')}, True),
    ('5 V: USB VBUS, the jumper\'s other pin, ATmega pins 7 and 20, DS1307 pin 8',
     {('J3', '1'), ('JP2', '1'), ('U1', '7'), ('U1', '20'), ('U2', '8')}, False),
    ('ground: USB GND and shell, both buttons, ATmega pins 8 and 22, DS1307 pin 4, FTDI GND',
     {('J3', '5'), ('J3', 'SH'), ('S2', '1'), ('S3', '1'), ('U1', '8'), ('U1', '22'), ('U2', '4'), ('JP1', 'P$6')}, False),
    ('FTDI DTR to the optional C3, nothing else', {('JP1', 'P$1'), ('C3', '1')}, True),
    ('button UP on ATmega pin 4 (PD2), nothing else', {('S2', '2'), ('U1', '4')}, True),
    ('button DOWN on ATmega pin 5 (PD3), nothing else', {('S3', '2'), ('U1', '5')}, True),
    ('FTDI TXO from ATmega pin 3 (TXD), nothing else', {('JP1', 'P$2'), ('U1', '3')}, True),
    ('FTDI RXI to ATmega pin 2 (RXD), nothing else', {('JP1', 'P$3'), ('U1', '2')}, True),
    ('I2C data: ATmega pin 27, DS1307 pin 5, pull-up', {('U1', '27'), ('U2', '5')}, False),
    ('I2C clock: ATmega pin 28, DS1307 pin 6, pull-up', {('U1', '28'), ('U2', '6')}, False),
]
ALONE = [('J3', '2'), ('J3', '3'), ('J3', '4')]        # USB D-, D+, ID: connected to nothing

bad = 0


def say(ok, text):
    global bad
    if not ok:
        bad += 1
    print(('  ok    ' if ok else '  WRONG ') + text)


def xy(v):
    return (round(mm(v.x), 3), round(mm(v.y), 3))


board = pcbnew.LoadBoard(sys.argv[1])
net_text = open(sys.argv[2]).read()
fp = {f.GetReference(): f for f in board.GetFootprints()}
tracks = [t for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK']
vias = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA']

# ---- the netlist ---------------------------------------------------------------------------------------------
pin_net = {}
nets = collections.defaultdict(set)
for m in re.finditer(r'\(net\s*\(code "?\d+"?\)\s*\(name "([^"]*)"\)(.*?)(?=\(net\s*\(code|\Z)',
                     net_text[net_text.index('(nets'):], re.S):
    for r, p in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m.group(2)):
        pin_net[(r, p)] = m.group(1)
        nets[m.group(1)].add((r, p))
sch_parts = {r: (v, f) for r, v, f in re.findall(
    r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*\(footprint "[^:"]*:([^"]*)"\)', net_text)}

print('Schematic (from its netlist)')
say(sch_parts == PARTS, '%d parts, each with the value and footprint the design names%s'
    % (len(sch_parts), '' if sch_parts == PARTS else ': differs for %s' % sorted(
        r for r in set(sch_parts) | set(PARTS) if sch_parts.get(r) != PARTS.get(r))))
for what, pins, only in WANT:
    name = pin_net.get(sorted(pins)[0])
    got = nets.get(name, set())
    say(pins <= got and (not only or pins == got), '%s  [%s, %d pins]' % (what, name, len(got)))
for k in ALONE:
    say(len(nets.get(pin_net.get(k), {k})) == 1, 'USB connector pin %s is connected to nothing' % k[1])
print('  every net and its pins (%d nets, %d pins):' % (len(nets), len(pin_net)))
for name in sorted(nets):
    print('    %-34s %s' % (name, ' '.join('%s.%s' % k for k in sorted(nets[name]))))

# ---- outline, holes, parts -----------------------------------------------------------------------------------
print()
print('Board: outline, holes and parts')
xs, ys = [], []
for d in board.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        for v in (d.GetStart(), d.GetEnd()):
            xs.append(mm(v.x))
            ys.append(mm(v.y))
left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
say(abs(right - left - OUTLINE[0]) < 0.001 and abs(bottom - top - OUTLINE[1]) < 0.001,
    'outline %.2f x %.2f mm, a plain rectangle' % (right - left, bottom - top))
say(not [g for f in fp.values() for g in f.GraphicalItems() if g.GetLayer() == pcbnew.Edge_Cuts],
    'no cut-outs or slots in the board other than drilled holes')
hole_pads = [p for h in HOLES for p in fp[h].Pads()]
say(len(hole_pads) == 4 and all(p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and abs(mm(p.GetDrillSize().x) - 3.2) < 0.001
                                for p in hole_pads),
    'four 3.2 mm mounting holes, not plated; centres from the left and top edges: %s'
    % ', '.join('(%.2f, %.2f)' % (mm(p.GetPosition().x) - left, mm(p.GetPosition().y) - top) for p in hole_pads))
on_board = {r: (f.GetValue(), f.GetFPID().GetUniStringLibItemName()) for r, f in fp.items() if r not in HOLES}
say(on_board == PARTS, '%d parts on the board, the same references, values and footprints as in the schematic' % len(on_board))
dnp = sorted(r for r, f in fp.items() if f.IsDNP())
say(dnp == OPTIONAL, 'not fitted as standard (DNP): %s' % ', '.join(dnp))
say(not [r for r, f in fp.items() if f.IsFlipped()], 'every part is on the top side')
centre = {}
for r in ('S2', 'S3'):
    p = {q.GetNumber(): q for q in fp[r].Pads() if q.GetNumber()}
    centre[r] = (mm(p['1'].GetPosition().x) + mm(p['2'].GetPosition().x)) / 2 - left
    say(True, 'button %s %s: centre %.2f mm from the left edge, its pins %.2f mm from the top edge'
        % (r, fp[r].GetValue(), centre[r], mm(p['1'].GetPosition().y) - top))
say(abs(centre['S3'] - centre['S2'] - 10.16) < 0.001, 'the two buttons are 10.16 mm (0.4 inch) apart')
jp = {p.GetNumber(): p for p in fp['JP2'].Pads()}
jp1_last = max(mm(p.GetPosition().x) for p in fp['JP1'].Pads())
say(jp['1'].GetNetname() == 'VCC' and jp['2'].GetNetname() == 'Net-(JP1-VCC)',
    'jumper JP2: pin 1 on 5 V, pin 2 on the FTDI header\'s 5 V pin; %.2f mm right of the header\'s last pin, '
    'its pins %.2f and %.2f mm from the top edge'
    % (mm(jp['1'].GetPosition().x) - jp1_last, mm(jp['1'].GetPosition().y) - top, mm(jp['2'].GetPosition().y) - top))
# the meter header: where each pin is, as the board is read (buttons and USB at the top)
mh = {p.GetNumber(): p for p in fp['JP3'].Pads()}
x1, y1 = mh['1'].GetPosition().x, mh['1'].GetPosition().y
grid = all(abs(mm(mh[str(n)].GetPosition().x - x1) - 2.54 * ((n - 1) % 2)) < 0.001 and
           abs(mm(mh[str(n)].GetPosition().y - y1) - 2.54 * ((n - 1) // 2)) < 0.001 for n in range(1, 11))
say(grid and mh['1'].GetShape(pcbnew.F_Cu) in (pcbnew.PAD_SHAPE_RECT, pcbnew.PAD_SHAPE_ROUNDRECT),
    'meter header JP3: pin 1 is the square pad at the top left, %.2f mm from the right edge and %.2f mm from the top; '
    'odd pins 1 to 9 run down the left column, even pins 2 to 10 down the right column'
    % (right - mm(x1), mm(y1) - top))
say([mh[n].GetNetname() for n in ('3', '5', '7')] == ['METER1', 'METER2', 'METER3']
    and all(mh[n].GetNetname() == 'GND' for n in ('4', '6', '8'))
    and all(mh[n].GetNetname().startswith('unconnected-') for n in ('1', '2', '9', '10')),
    'meter header JP3: METER1, METER2, METER3 on pins 3, 5, 7 (left column, rows 2 to 4); ground on pins 4, 6, 8 '
    'beside them; pins 1, 2, 9, 10 (first and last row) connected to nothing')

# ---- the USB connector as it stands on the board ---------------------------------------------------------------
print()
print('USB connector J3 on the board, against Molex drawing SD-54819-026 sheet 1 (mm)')
j3 = {}
shell = []
for p in fp['J3'].Pads():
    d = dict(x=mm(p.GetPosition().x), y=mm(p.GetPosition().y) - top, dx=mm(p.GetDrillSize().x), dy=mm(p.GetDrillSize().y),
             sx=mm(p.GetSize().x), sy=mm(p.GetSize().y), net=p.GetNetname())
    (shell.append(d) if p.GetNumber() == 'SH' else j3.__setitem__(p.GetNumber(), d))
shell.sort(key=lambda d: d['x'])
cx = (shell[0]['x'] + shell[1]['x']) / 2


def dim(what, want, got):
    say(abs(want - got) < 0.0005, '%-52s drawing %6.3f   board %6.3f' % (what, want, got))


dim('board edge to the near end of a shell slot', 0.8, shell[0]['y'] - shell[0]['dy'] / 2)
dim('shell slot, length', 1.9, shell[0]['dy'])
dim('shell slot, width', 0.7, shell[0]['dx'])
dim('shell slots, centre to centre', 7.3, shell[1]['x'] - shell[0]['x'])
dim('slot centre to contact row 1 (D-, ID)', 3.85, j3['2']['y'] - shell[0]['y'])
dim('row 1 to row 2 (VBUS, D+, GND)', 1.2, j3['1']['y'] - j3['2']['y'])
dim('VBUS to GND, across', 3.2, j3['1']['x'] - j3['5']['x'])
dim('contact hole', 0.7, j3['3']['dx'])
dim('contact land, length', 1.65, j3['3']['sy'])
dim('contact land, width', 1.1, j3['3']['sx'])
dim('shell land, length', 2.7, shell[0]['sy'])
dim('shell land, width', 1.7, shell[0]['sx'])
say(abs(j3['3']['x'] - cx) < 0.0005, 'D+ on the connector\'s centre line, %.2f mm from the left edge of the board' % (cx - left))
say(j3['1']['x'] > j3['5']['x'], 'seen from the part side with the opening at the top, VBUS is on the right and GND on the left')
say(j3['1']['net'] == 'VCC' and j3['5']['net'] == 'GND' and all(s['net'] == 'GND' for s in shell),
    'VBUS on 5 V, GND and both shell tabs on ground')
corner = max(hole_pads, key=lambda p: mm(p.GetPosition().x) - mm(p.GetPosition().y))
land_right = shell[1]['x'] + shell[1]['sx'] / 2
hole_x = mm(corner.GetPosition().x)
say(hole_x - HEAD / 2 - land_right >= 2.0 and hole_x - WASHER / 2 - land_right >= 2.0,
    'right shell land to the top right mounting hole: %.2f mm to the hole\'s edge, %.2f mm to a %g mm screw head, '
    '%.2f mm to a %g mm washer' % (hole_x - 1.6 - land_right, hole_x - HEAD / 2 - land_right, HEAD,
                                    hole_x - WASHER / 2 - land_right, WASHER))
s3 = fp['S3']
s3_pads = max(mm(p.GetPosition().x) + mm(p.GetSize(pcbnew.F_Cu).x) / 2 for p in s3.Pads())
s3_fab = [g.GetBoundingBox() for g in s3.GraphicalItems() if g.GetClass() == 'PCB_SHAPE' and g.GetLayerName() == 'F.Fab']
s3_body = max(mm(g.GetRight()) for g in s3_fab)
s3_cap = max(mm(g.GetRight()) for g in s3_fab if mm(g.GetTop()) - top < 1.0)
land_left = shell[0]['x'] - shell[0]['sx'] / 2
say(land_left - s3_pads >= 2.0, 'left shell land to the DOWN button\'s nearest pad: %.2f mm' % (land_left - s3_pads))
print('  with a plug body %g mm wide in the connector (a taken figure, not a measured plug): %.2f mm from the DOWN\n'
      '  button\'s body and %.2f mm from its cap; %.2f mm from a %g mm screw head on the top right hole and %.2f mm\n'
      '  from a %g mm washer' % (PLUG, cx - PLUG / 2 - s3_body, cx - PLUG / 2 - s3_cap,
                                hole_x - HEAD / 2 - (cx + PLUG / 2), HEAD, hole_x - WASHER / 2 - (cx + PLUG / 2), WASHER))

# ---- room for a screw head at each mounting hole --------------------------------------------------------------
print()
print('Mounting holes: what lies within %g mm of each centre (a %g mm screw head reaches %g mm, a %g mm washer %g mm)'
      % (WASHER / 2 + 1.0, HEAD, HEAD / 2, WASHER, WASHER / 2))
kept = []                          # shapes are kept alive in Python while they are used


def seg_gap(c, a, b):              # from a point to a line piece
    dx, dy = b.x - a.x, b.y - a.y
    u = 0 if dx == dy == 0 else max(0, min(1, ((c.x - a.x) * dx + (c.y - a.y) * dy) / (dx * dx + dy * dy)))
    return math.hypot(c.x - a.x - u * dx, c.y - a.y - u * dy)


def box_gap(c, box):
    return math.hypot(max(box.GetLeft() - c.x, 0, c.x - box.GetRight()), max(box.GetTop() - c.y, 0, c.y - box.GetBottom()))


def pad_gap(c, pad):               # from a point to a pad's copper, by halving
    shape = pad.GetEffectiveShape(pcbnew.F_Cu)
    kept.append(shape)
    lo, hi = 0, pcbnew.FromMM(20)
    while hi - lo > 1000:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if shape.Collide(pcbnew.VECTOR2I(c.x, c.y), mid) else (mid, hi)
    return hi


all_texts = [(f.GetReference(), t) for f in board.GetFootprints()
             for t in list(f.GetFields()) + [g for g in f.GraphicalItems() if g.GetClass() == 'PCB_TEXT']
             if t.IsVisible() and 'Silk' in t.GetLayerName() and t.GetText().strip()]
all_texts += [('board', d) for d in board.GetDrawings() if d.GetClass() == 'PCB_TEXT']
soldered_near, text_near, outline_near = [], [], []
for h in HOLES:
    c = fp[h].GetPosition()
    seen = {}

    def note(kind, what, d):
        if (kind, what) not in seen or d < seen[(kind, what)]:
            seen[(kind, what)] = d
    for f in board.GetFootprints():
        if f.GetReference() in HOLES:
            continue
        for q in f.Pads():
            note('pad', 'pad %s.%s' % (f.GetReference(), q.GetNumber()), mm(pad_gap(c, q)))
        for g in f.GraphicalItems():
            if g.GetClass() == 'PCB_SHAPE' and (g.GetLayerName() == 'F.Fab' or 'Silk' in g.GetLayerName()):
                d = seg_gap(c, g.GetStart(), g.GetEnd()) if g.GetShape() == pcbnew.SHAPE_T_SEGMENT else box_gap(c, g.GetBoundingBox())
                if g.GetLayerName() == 'F.Fab':
                    note('body', 'drawn body of %s' % f.GetReference(), mm(d))
                else:
                    note('outline', 'printed outline of %s' % f.GetReference(), mm(d))
    for owner, t in all_texts:
        shape = t.GetEffectiveTextShape()
        kept.append(shape)
        note('text', 'text "%s"' % t.GetText(), mm(box_gap(c, shape.BBox())))
    for t in tracks:
        note('track', 'track %s on the %s' % (t.GetNetname(), 'back' if t.GetLayerName() == 'B.Cu' else 'part side'),
             mm(seg_gap(c, t.GetStart(), t.GetEnd()) - t.GetWidth() / 2))
    for v in vias:
        note('pad', 'the via', mm(math.hypot(v.GetPosition().x - c.x, v.GetPosition().y - c.y) - v.GetWidth(pcbnew.F_Cu) / 2))
    near = sorted((d, kind, what) for (kind, what), d in seen.items() if d < WASHER / 2 + 1.0)
    print('  %s: %s' % (h, '; '.join('%s %.2f' % (what, d) for d, kind, what in near) if near else 'nothing'))
    soldered_near += [(h, what, d) for d, kind, what in near if kind in ('pad', 'body') and d < WASHER / 2]
    text_near += [(h, what, d) for d, kind, what in near if kind == 'text' and d < WASHER / 2]
    outline_near += [(h, what, d) for d, kind, what in near if kind == 'outline' and d < WASHER / 2]
    track_near = [(what, d) for d, kind, what in near if kind == 'track' and d < WASHER / 2]
    say(not track_near, '%s: no track within %g mm of the centre' % (h, WASHER / 2))
say(not soldered_near, 'no pad, via or drawn part body within %g mm of a mounting hole\'s centre (the optional FTDI header\'s\n        body is not drawn in its footprint: see the last lines here)' % (WASHER / 2))
print('  printed text within %g mm of a centre (a screw head or washer would cover part of it): %s'
      % (WASHER / 2, ', '.join('%s at %s, %.2f mm' % (what[5:], h, d) for h, what, d in text_near) or 'none'))
print('  printed part outline within %g mm of a centre: %s'
      % (WASHER / 2, ', '.join('%s at %s, %.2f mm' % (what[19:], h, d) for h, what, d in outline_near) or 'none'))
# the optional FTDI header JP1 beside the top left hole: its plastic body ends 1.27 mm beyond its last pin
h1 = min(hole_pads, key=lambda p: mm(p.GetPosition().x) + mm(p.GetPosition().y)).GetPosition()
jp1_end = min(mm(p.GetPosition().x) for p in fp['JP1'].Pads()) - 1.27
jp1_row = mm(fp['JP1'].Pads()[0].GetPosition().y)
side = jp1_end - mm(h1.x)                                           # a right-angle header's body lies beside the hole
corner_gap = math.hypot(side, jp1_row - 1.27 - mm(h1.y))            # a straight header's body lies below it
print('  optional FTDI header JP1, if fitted: the end of its body is %.2f mm from the top left hole\'s centre as a\n'
      '  right-angle header pointing off the board (%.2f mm as a straight header). A %g mm screw head reaches %g mm:\n'
      '  %s. The widest head that clears it is %.2f mm (%.2f mm with a straight header).'
      % (side, corner_gap, HEAD, HEAD / 2,
         'it would overlap the header\'s body by %.2f mm' % (HEAD / 2 - side) if side < HEAD / 2 else 'clear',
         2 * side, 2 * corner_gap))

# ---- copper ----------------------------------------------------------------------------------------------------
print()
print('Copper')
say(board.GetCopperLayerCount() == 2, 'copper layers: %d' % board.GetCopperLayerCount())
fills = [z for z in board.Zones() if not z.GetIsRuleArea()]
say(not fills, 'copper fills: %d (the %d zones in the file are the USB connector\'s keep-clear areas)'
    % (len(fills), len(fp['J3'].Zones())))
say(sum(len(f.Zones()) for f in fp.values()) == len(fp['J3'].Zones()), 'no other part carries a zone or a keep-clear area')
layers = collections.Counter(t.GetLayerName() for t in tracks)
on_top = [t for t in tracks if t.GetLayerName() == 'F.Cu']
say({t.GetNetname() for t in on_top} <= TOP_SIDE_NETS, 'track pieces by side: %s; on the top side only: %s'
    % (', '.join('%s %d' % kv for kv in sorted(layers.items())),
       ', '.join('%s %.1f mm' % (n, sum(mm(t.GetLength()) for t in on_top if t.GetNetname() == n))
                 for n in sorted({t.GetNetname() for t in on_top}))))
say(len(vias) == 1 and vias[0].GetNetname() == 'VCC', 'vias: %d (%s)' % (len(vias), ', '.join(
    '%s, %.2f mm from the left edge and %.2f mm from the top, %.2f mm pad, %.2f mm hole'
    % (v.GetNetname(), mm(v.GetPosition().x) - left, mm(v.GetPosition().y) - top, mm(v.GetWidth(pcbnew.F_Cu)), mm(v.GetDrill()))
    for v in vias)))
def courtyard_gap(f, v):          # mm from the edge of a via's pad to a part's courtyard; negative: under the part
    box = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    x, y, r = v.GetPosition().x, v.GetPosition().y, v.GetWidth(pcbnew.F_Cu) // 2
    dx = max(box.GetLeft() - x, 0, x - box.GetRight())
    dy = max(box.GetTop() - y, 0, y - box.GetBottom())
    inside = min(x - box.GetLeft(), box.GetRight() - x, y - box.GetTop(), box.GetBottom() - y)
    return mm((dx * dx + dy * dy) ** 0.5 - r) if dx or dy else -mm(inside + r)


gaps = {r: min(courtyard_gap(fp[r], v) for v in vias) for r in ('Y1', 'Y2')}
say(all(g > 0 for g in gaps.values()), 'no via under a crystal\'s metal can: the nearest is %s'
    % ', '.join('%.1f mm from %s' % (g, r) for r, g in sorted(gaps.items())))
sig = collections.Counter(round(mm(t.GetWidth()), 4) for t in tracks if t.GetNetname() not in POWER)
say(set(sig) == {SIGNAL_WIDTH}, 'signal tracks: %d pieces, width %s mm' % (sum(sig.values()), ', '.join(str(w) for w in sig)))
for n in POWER:
    w = collections.defaultdict(lambda: [0, 0.0])
    for t in tracks:
        if t.GetNetname() == n:
            w[round(mm(t.GetWidth()), 4)][0] += 1
            w[round(mm(t.GetWidth()), 4)][1] += mm(t.GetLength())
    say(min(w) >= POWER_MIN, '%-14s %s' % (n + ':', '; '.join('%.1f mm wide: %d pieces, %.1f mm' % (k, c, l)
                                                               for k, (c, l) in sorted(w.items(), reverse=True))))

# ---- nets on the board -----------------------------------------------------------------------------------------
print()
print('Nets: every pad on the board against the schematic\'s netlist')
board_pins = {}
loose = []
for r, f in fp.items():
    for p in f.Pads():
        if p.GetNetname():
            board_pins.setdefault((r, p.GetNumber()), set()).add(p.GetNetname())
        elif (r, p.GetNumber()) not in pin_net:
            loose.append('%s.%s' % (r, p.GetNumber() or 'hole'))
wrong = [k for k in set(pin_net) | set(board_pins) if board_pins.get(k) != {pin_net.get(k)}]
say(not wrong, '%d pins in the netlist, %d on the board with a net, %d differ%s'
    % (len(pin_net), len(board_pins), len(wrong), (': ' + str(sorted(wrong)[:6])) if wrong else ''))
print('  pads with no net and no schematic pin (button anchors, mounting holes): %d' % len(loose))
print('  nets on the board: %d' % len({n for v in board_pins.values() for n in v}))

# ---- numbers to hold against a board house's limits --------------------------------------------------------------
print()
print('Numbers for a board house\'s limits (mm)')
rings = []
drills = collections.Counter()
for r, f in fp.items():
    for p in f.Pads():
        dx, dy = mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            rings.append((round(min(mm(p.GetSize().x) - dx, mm(p.GetSize().y) - dy) / 2, 3), r, p.GetNumber()))
        if dx:
            drills[(round(dx, 3), round(dy, 3), 'plated' if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 'not plated')] += 1
for v in vias:
    rings.append((round((mm(v.GetWidth(pcbnew.F_Cu)) - mm(v.GetDrill())) / 2, 3), 'via', v.GetNetname()))
    drills[(round(mm(v.GetDrill()), 3), round(mm(v.GetDrill()), 3), 'plated')] += 1
ring_count = collections.Counter(v for v, _, _ in rings)
print('  copper ring round plated holes (ring: holes): %s' % ', '.join('%.3f: %d' % kv for kv in sorted(ring_count.items())))
print('    under 0.25: %s' % ', '.join('%s.%s %.2f' % (r, n, v) for v, r, n in sorted(rings) if v < 0.25))
print('  holes (size: count): %s' % ', '.join(('%.2f' % k[0] if k[0] == k[1] else '%.2f x %.2f slot' % k[:2]) + ' %s: %d' % (k[2], c)
                                           for k, c in sorted(drills.items())))
holes = [(mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetDrillSize().x), mm(p.GetDrillSize().y), r + '.' + p.GetNumber())
         for r, f in fp.items() for p in f.Pads() if p.GetDrillSize().x]


def hole_gap(a, b):          # a slot is taken as a line of circles of its width
    def pts(h):
        n = max(1, int(round((h[3] - h[2]) / 0.05)))
        return [(h[0], h[1] - (h[3] - h[2]) / 2 + (h[3] - h[2]) * i / n) for i in range(n + 1)] if h[3] > h[2] else [(h[0], h[1])]
    return min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in pts(a) for q in pts(b)) - a[2] / 2 - b[2] / 2


gaps = sorted((hole_gap(a, b), a[4], b[4]) for i, a in enumerate(holes) for b in holes[i + 1:])
print('  nearest two holes, edge to edge: %.3f (%s, %s); next %.3f (%s, %s)' % (gaps[0] + gaps[1]))
edge = []
for r, f in fp.items():
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        b = p.GetBoundingBox()
        edge.append((round(min(mm(b.GetLeft()) - left, right - mm(b.GetRight()), mm(b.GetTop()) - top, bottom - mm(b.GetBottom())), 3),
                     r + '.' + p.GetNumber()))
for t in board.GetTracks():
    b = t.GetBoundingBox()
    edge.append((round(min(mm(b.GetLeft()) - left, right - mm(b.GetRight()), mm(b.GetTop()) - top, bottom - mm(b.GetBottom())), 3),
                 'track ' + t.GetNetname()))
edge.sort()
rest = [e for e in edge if not e[1].startswith('J3')]
print('  copper nearest the board edge: %.2f (%s); next not of that part: %.2f (%s)' % (edge[0][0], edge[0][1], rest[0][0], rest[0][1]))

# ---- silkscreen ------------------------------------------------------------------------------------------------
print()
print('Silkscreen')
texts = []
for r, f in fp.items():
    for t in [f.Reference(), f.Value()] + [g for g in f.GraphicalItems() if g.GetClass() == 'PCB_TEXT']:
        if t.IsVisible() and t.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            texts.append((r, t))
for d in board.GetDrawings():
    if d.GetClass() == 'PCB_TEXT' and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        texts.append(('', d))
both = [r for r, f in fp.items() if r not in HOLES and f.Reference().IsVisible() and f.Value().IsVisible()
        and f.Reference().GetLayer() == pcbnew.F_SilkS and f.Value().GetLayer() == pcbnew.F_SilkS]
say(sorted(both) == sorted(PARTS), '%d of %d parts have their reference and their value on the silkscreen' % (len(both), len(PARTS)))
heights = collections.Counter(round(mm(t.GetTextSize().y), 2) for _, t in texts)
angles = collections.Counter(t.GetTextAngleDegrees() for _, t in texts)
say(set(angles) == {0.0} and min(heights) >= 0.8, '%d texts; heights (mm: texts) %s; line %.2f mm; all at angle %s'
    % (len(texts), dict(sorted(heights.items())), mm(texts[0][1].GetTextThickness()), sorted(angles)))
free = [t.GetText() for r, t in texts if r == '']
print('  besides references and values: %s' % ' | '.join(free))
say(not [t for r, t in texts if t.GetLayer() == pcbnew.B_SilkS], 'nothing is printed on the back')


def text_gap(t, a, b, width):     # mm between a text's drawn shape and a track piece; -1 if they touch
    shape, seg = t.GetEffectiveTextShape(), pcbnew.SHAPE_SEGMENT(a, b, width)
    if shape.Collide(seg, 0):
        return -1.0
    lo, hi = 0.0, 5.0
    if not shape.Collide(seg, pcbnew.FromMM(hi)):
        return hi
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if shape.Collide(seg, pcbnew.FromMM(mid)) else (mid, hi)
    return lo


near = []
for r, t in texts:
    near += [(text_gap(t, k.GetStart(), k.GetEnd(), k.GetWidth()), t.GetText(), 'a track') for k in on_top]
    near += [(text_gap(t, v.GetPosition(), v.GetPosition(), v.GetWidth(pcbnew.F_Cu)), t.GetText(), 'the via') for v in vias]
near.sort()
say(near[0][0] > 0.1, 'no text is printed on a top-side track or on the via: the nearest are %s'
    % ', '.join('"%s" %.2f mm from %s' % (n[1], n[0], n[2]) for n in near[:4]))
say(all(w in ' '.join(free) for w in NAME_ON_BOARD), 'on the board: %s' % ', '.join(NAME_ON_BOARD))

# ---- KiCad's own checks ------------------------------------------------------------------------------------------
# ---- the footprints copied from KiCad's libraries, against KiCad's own ------------------------------------------
print()
print('Footprints copied from KiCad\'s libraries, each against KiCad\'s own (mm)')
KICAD_DIRS = [os.environ.get('KICAD10_FOOTPRINT_DIR', ''),
              '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints',
              '/usr/share/kicad/footprints', 'C:/Program Files/KiCad/10.0/share/kicad/footprints']
kdir = next((d for d in KICAD_DIRS if d and os.path.isdir(d)), None)
mine = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'meter-clock.pretty')


def fp_facts(f):
    pads = {p.GetNumber(): p for p in f.Pads()}
    one, last = pads['1'], pads[max(pads, key=int)]
    two = pads['2']
    lines = set()
    for g in f.GraphicalItems():
        if g.GetClass() == 'PCB_SHAPE':
            a, b = (g.GetStart().x, g.GetStart().y), (g.GetEnd().x, g.GetEnd().y)
            lines.add((g.GetLayerName(), g.GetShape(), min(a, b), max(a, b)))
    return {'apart': round(math.hypot(mm(two.GetPosition().x - one.GetPosition().x), mm(two.GetPosition().y - one.GetPosition().y)), 4),
            'pad': sorted({round(mm(p.GetSize(pcbnew.F_Cu).x), 4) for p in pads.values()}),
            'hole': sorted({round(mm(p.GetDrillSize().x), 4) for p in pads.values()}),
            'pin 1 at': (round(mm(one.GetPosition().x), 4), round(mm(one.GetPosition().y), 4)),
            'pins': len(pads), 'lines': lines}


# footprint here: (KiCad's library, KiCad's footprint, what the copy is meant to change)
COPIES = {
    'PinHeader_1x02_P2.54mm_Vertical': ('Connector_PinHeader_2.54mm', 'PinHeader_1x02_P2.54mm_Vertical', {}),
    'R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal_Drill0.81mm':
        ('Resistor_THT', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal', {'hole': ([0.7], [0.8128])}),
    'Crystal_HC49-4H_Vertical_P4.83mm':
        ('Crystal', 'Crystal_HC49-4H_Vertical', {'apart': (4.88, 4.826), 'hole': ([0.8], [0.8128]),
                                                 'pin 1 at': ((0.0, 0.0), (0.027, 0.0))}),
    'Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal_P2.54mm':
        ('Crystal', 'Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal',
         {'apart': (1.9, 2.54), 'pad': ([1.0], [1.3208]), 'hole': ([0.5], [0.8128]),
          'pin 1 at': ((0.0, 0.0), (2.22, 0.0)), 'lines': (8, 4)}),
    'PinHeader_2x05_P2.54mm_Vertical_Pad1.52mm':
        ('Connector_PinHeader_2.54mm', 'PinHeader_2x05_P2.54mm_Vertical', {'pad': ([1.7], [1.524]), 'hole': ([1.0], [1.016])}),
}
if kdir is None:
    print('  not done: KiCad\'s footprint libraries were not found (set KICAD10_FOOTPRINT_DIR)')
else:
    for name, (lib, kname, meant) in COPIES.items():
        k = fp_facts(pcbnew.FootprintLoad(os.path.join(kdir, lib + '.pretty'), kname))
        c = fp_facts(pcbnew.FootprintLoad(mine, name))
        found, words = {}, []
        for key in ('pins', 'apart', 'pad', 'hole', 'pin 1 at'):
            if k[key] != c[key]:
                found[key] = (k[key], c[key])
                show = (lambda v: ', '.join('%g' % x for x in v) if isinstance(v, (list, tuple)) else '%g' % v)
                words.append({'apart': 'pins 1 and 2 apart', 'pad': 'pad', 'hole': 'hole', 'pin 1 at': 'pin 1 at',
                              'pins': 'pins'}[key] + ' %s -> %s' % (show(k[key]), show(c[key])))
        gone, come = len(k['lines'] - c['lines']), len(c['lines'] - k['lines'])
        if gone or come:
            found['lines'] = (gone, come)
            words.append('drawn lines: %d of KiCad\'s replaced by %d' % (gone, come))
        say(found == meant, '%s\n          KiCad\'s %s:%s; %s' % (name, lib, kname, '; '.join(words) if words else 'no difference'))
    used = {f.GetFPID().GetUniStringLibItemName() for f in board.GetFootprints()}
    say(set(COPIES) <= used, 'all %d are on the board' % len(COPIES))

if len(sys.argv) > 3:
    d = json.load(open(sys.argv[3]))
    print()
    print('KiCad %s design rule check of the board, with schematic parity' % d.get('kicad_version', ''))
    v = collections.Counter((x['severity'], x['type']) for x in d.get('violations', []))
    errors = sum(c for (s, _), c in v.items() if s == 'error')
    say(errors == 0, 'errors: %d' % errors)
    say(not d.get('unconnected_items'), 'unconnected: %d' % len(d.get('unconnected_items', [])))
    say(not d.get('schematic_parity'), 'differences between board and schematic: %d' % len(d.get('schematic_parity', [])))
    for (s, t), c in sorted(v.items()):
        who = collections.Counter(x['items'][0]['description'].split(' on ')[0].replace('Segment of ', '')
                                  for x in d['violations'] if x['type'] == t)
        print('  %s %s: %d (%s)' % (s, t, c, ', '.join('%s %d' % kv for kv in sorted(who.items()))))
if len(sys.argv) > 4:
    d = json.load(open(sys.argv[4]))
    print()
    print('KiCad %s electrical rule check of the schematic' % d.get('kicad_version', ''))
    v = [x for s in d.get('sheets', []) for x in s.get('violations', [])]
    kinds = collections.Counter((x['severity'], x['type']) for x in v)
    known = {('error', 'power_pin_not_driven'): 1, ('warning', 'isolated_pin_label'): 11, ('warning', 'unconnected_wire_endpoint'): 16}
    say(dict(kinds) == known, '%d reports, the ones docs/CHECKS.txt explains: %s'
        % (len(v), ', '.join('%s %s %d' % (s, t, c) for (s, t), c in sorted(kinds.items()))))

print()
print('RESULT: %d wrong' % bad)
sys.exit(1 if bad else 0)
