#!/usr/bin/env python3
"""Draw the KiCad footprint of the Molex 54819-0519 (USB mini-B receptacle,
right angle, through hole) from the dimensions on Molex sales drawing
SD-54819-026, sheet 1, "RECOMMENDED P.C.B. PATTERN LAYOUT", and check the
file that was written against the same dimensions.

Run it with KiCad's own Python (it needs the pcbnew module):

  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
      tools/make_molex_548190519_footprint.py kicad/meter-clock.pretty

The drawing itself is Molex's and is not in this repository. Every number
below was read from it by eye; the footprint holds nothing else of it.

Footprint frame: the origin is on the board edge at the connector's centre
line. The plug goes in from -Y (off the board); the board is on the +Y side.
X is across the connector, seen from the side the connector is mounted on,
with the opening pointing up the screen.
"""
import math
import os
import sys

import pcbnew

NAME = 'USB_Mini-B_Molex_54819-0519_Horizontal'

# ---- the drawing's dimensions (mm), nominal; tolerance in the comment -----
OVERHANG = 2.0          # (2): connector outline in front of the PCB edge
SLOT_FROM_EDGE = 0.8    # +-0.05: PCB edge to the near end of a shell-tab slot
SLOT_LEN = 1.9          # +-0.05
SLOT_W = 0.7            # +-0.05
SLOT_PITCH = 7.3        # +-0.05: centre to centre of the two slots
SLOT_TO_ROW1 = 3.85     # +-0.05: slot centre to the first row of contact holes
ROW1_TO_ROW2 = 1.2      # +-0.05
HOLE = 0.7              # +-0.05: contact hole diameter
PITCH = 0.8             # +-0.05: one contact to the next, across
SPAN = 3.2              # +-0.05: VBUS to GND, across
LAND_LEN = 1.65         # +-0.1: contact land, reverse side
LAND_W = 1.1            # +-0.05
LAND_END_TO_HOLE = 0.55  # +-0.05: hole centre from the land's near end
SHELL_LAND_LEN = 2.7    # +-0.1
SHELL_LAND_W = 1.7      # +-0.1
SHELL_LAND_PAST_SLOT = 0.4  # +-0.05: land beyond each end of the slot
STRIP_DEPTH = 1.2       # +-0.1: pattern-restricted strip along the edge
STRIP_W = 6.2           # +-0.1
REAR_FROM_EDGE = 5.0    # +-0.1: two pattern-restricted rectangles at the rear
REAR_LEN = 2.5          # +-0.1
REAR_GAP = 6.0          # +-0.1: between their inner edges
REAR_W = 1.4            # +-0.1
BODY_W = 7.7            # connector outline, across
BODY_LEN = 9.0          # connector outline, front face to rear

# Contacts in the drawing's order across the connector, mount side, opening up:
# name, pad number (USB numbering), X, row
CONTACTS = [('VBUS', '1', +2 * PITCH, 2), ('D-', '2', +PITCH, 1), ('D+', '3', 0.0, 2),
            ('ID', '4', -PITCH, 1), ('GND', '5', -2 * PITCH, 2)]

ROW1_Y = SLOT_FROM_EDGE + SLOT_LEN / 2 + SLOT_TO_ROW1       # 5.6
ROW2_Y = ROW1_Y + ROW1_TO_ROW2                              # 6.8
SLOT_Y = SLOT_FROM_EDGE + SLOT_LEN / 2                      # 1.75
SLOT_X = SLOT_PITCH / 2                                     # 3.65
# The land is 1.65 long and the hole is 0.55 from one end, so the copper's
# centre is 0.275 from the hole. Row 2 lands run away from the edge, row 1
# lands towards it (the drawing's reverse-side view).
LAND_SHIFT = LAND_LEN / 2 - LAND_END_TO_HOLE                # 0.275

mm = pcbnew.FromMM


def vec(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def line(fp, layer, x1, y1, x2, y2, w):
    s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(vec(x1, y1))
    s.SetEnd(vec(x2, y2))
    s.SetLayer(layer)
    s.SetWidth(mm(w))
    fp.Add(s)


def rect(fp, layer, x1, y1, x2, y2, w):
    for a, b, c, d in ((x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)):
        line(fp, layer, a, b, c, d, w)


def text(fp, layer, s, x, y, size, thick):
    t = pcbnew.PCB_TEXT(fp)
    t.SetText(s)
    t.SetPosition(vec(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(thick))
    fp.Add(t)


def keepout(fp, x1, y1, x2, y2, name):
    z = pcbnew.ZONE(fp)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    z.SetLayerSet(ls)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        o.Append(mm(x), mm(y))
    fp.Add(z)


def build():
    board = pcbnew.BOARD()
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID('meter-clock', NAME))
    fp.SetLibDescription('USB mini-B receptacle, right angle, through hole, Molex 54819-0519. '
                         'Drawn from Molex sales drawing SD-54819-026 sheet 1, recommended PCB pattern. '
                         'Origin on the board edge at the centre line; the plug goes in from -Y.')
    fp.SetKeywords('USB mini-B Molex 54819 548190519 through hole')
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fp.Reference().SetText('REF**')
    fp.Reference().SetPosition(vec(0, 9.6))
    fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetText(NAME)
    fp.Value().SetPosition(vec(0, 11.2))
    fp.Value().SetLayer(pcbnew.F_Fab)
    for f in (fp.Reference(), fp.Value()):
        f.SetTextSize(pcbnew.VECTOR2I(mm(1), mm(1)))
        f.SetTextThickness(mm(0.15))

    # contacts: round hole, obround land with the hole off centre
    for name, num, x, row in CONTACTS:
        p = pcbnew.PAD(fp)
        p.SetNumber(num)
        p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_OVAL)
        p.SetSize(pcbnew.VECTOR2I(mm(LAND_W), mm(LAND_LEN)))
        p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_CIRCLE)
        p.SetDrillSize(pcbnew.VECTOR2I(mm(HOLE), mm(HOLE)))
        p.SetOffset(vec(0, LAND_SHIFT if row == 2 else -LAND_SHIFT))
        p.SetPosition(vec(x, ROW2_Y if row == 2 else ROW1_Y))
        p.SetLayerSet(pcbnew.PAD.PTHMask())
        p.SetPinFunction(name)
        fp.Add(p)

    # shell tabs: plated slot in an obround land
    for sx in (-SLOT_X, +SLOT_X):
        p = pcbnew.PAD(fp)
        p.SetNumber('SH')
        p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_OVAL)
        p.SetSize(pcbnew.VECTOR2I(mm(SHELL_LAND_W), mm(SHELL_LAND_LEN)))
        p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
        p.SetDrillSize(pcbnew.VECTOR2I(mm(SLOT_W), mm(SLOT_LEN)))
        p.SetPosition(vec(sx, SLOT_Y))
        p.SetLayerSet(pcbnew.PAD.PTHMask())
        p.SetPinFunction('Shield')
        fp.Add(p)

    # pattern-restricted areas, connector mount side: no tracks, no fills
    keepout(fp, -STRIP_W / 2, 0, STRIP_W / 2, STRIP_DEPTH, 'no pattern: edge strip')
    for s in (-1, 1):
        xa, xb = s * REAR_GAP / 2, s * (REAR_GAP / 2 + REAR_W)
        keepout(fp, min(xa, xb), REAR_FROM_EDGE, max(xa, xb), REAR_FROM_EDGE + REAR_LEN,
                'no pattern: rear')

    hw = BODY_W / 2
    front, rear = -OVERHANG, BODY_LEN - OVERHANG
    # fabrication layer: the connector outline, the board edge line, pin 1 mark
    rect(fp, pcbnew.F_Fab, -hw, front, hw, rear, 0.1)
    line(fp, pcbnew.Dwgs_User, -hw - 1.5, 0, hw + 1.5, 0, 0.1)
    text(fp, pcbnew.Dwgs_User, 'PCB edge', 0, -0.8, 0.6, 0.09)
    text(fp, pcbnew.F_Fab, '${REFERENCE}', 0, 3.6, 1.0, 0.15)
    line(fp, pcbnew.F_Fab, 2 * PITCH - 0.4, rear, 2 * PITCH, rear - 0.5, 0.1)
    line(fp, pcbnew.F_Fab, 2 * PITCH, rear - 0.5, 2 * PITCH + 0.4, rear, 0.1)
    # courtyard: the outline and the lands, 0.25 mm clear
    cy_x = max(hw, SLOT_X + SHELL_LAND_W / 2) + 0.25
    cy_rear = max(rear, ROW2_Y + LAND_LEN - LAND_END_TO_HOLE) + 0.25
    rect(fp, pcbnew.F_CrtYd, -cy_x, front - 0.25, cy_x, cy_rear, 0.05)
    # silkscreen, on the board only and clear of every land
    sx = hw + 0.12
    y_top = SLOT_Y + SHELL_LAND_LEN / 2 + 0.3
    for s in (-1, 1):
        line(fp, pcbnew.F_SilkS, s * sx, y_top, s * sx, rear + 0.12, 0.12)
        line(fp, pcbnew.F_SilkS, s * sx, rear + 0.12, s * 2.6, rear + 0.12, 0.12)
    return board, fp


def check(path):
    """Read the written file back and print each of the drawing's dimensions
    as the file has it. Returns the number of dimensions that are off."""
    fp = pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP).FootprintLoad(os.path.dirname(path), NAME)
    pads = {}
    shells = []
    for p in fp.Pads():
        pos = p.GetPosition()
        d = dict(x=pcbnew.ToMM(pos.x), y=pcbnew.ToMM(pos.y),
                 sx=pcbnew.ToMM(p.GetSize().x), sy=pcbnew.ToMM(p.GetSize().y),
                 dx=pcbnew.ToMM(p.GetDrillSize().x), dy=pcbnew.ToMM(p.GetDrillSize().y),
                 oy=pcbnew.ToMM(p.GetOffset().y),
                 fn={n: name for name, n, _, _ in CONTACTS}.get(p.GetNumber(), 'shell'))
        if p.GetNumber() == 'SH':
            shells.append(d)
        else:
            pads[p.GetNumber()] = d
    shells.sort(key=lambda d: d['x'])
    zones = []
    for z in fp.Zones():
        b = z.GetBoundingBox()
        zones.append((pcbnew.ToMM(b.GetLeft()), pcbnew.ToMM(b.GetTop()),
                      pcbnew.ToMM(b.GetRight()), pcbnew.ToMM(b.GetBottom())))
    zones.sort(key=lambda r: (r[1], r[0]))
    fab = [s for s in fp.GraphicalItems() if s.GetLayer() == pcbnew.F_Fab and s.GetClass() == 'PCB_SHAPE']
    fx = [pcbnew.ToMM(v) for s in fab for v in (s.GetStart().x, s.GetEnd().x)]
    fy = [pcbnew.ToMM(v) for s in fab for v in (s.GetStart().y, s.GetEnd().y)]

    bad = 0
    rows = []

    def row(what, drawing, tol, got):
        nonlocal bad
        ok = abs(got - drawing) <= 0.0005
        bad += 0 if ok else 1
        rows.append((what, drawing, tol, got, 'ok' if ok else 'DIFFERENT'))

    s0, s1 = shells
    row('PCB edge to the near end of a shell slot', 0.8, 0.05, s0['y'] - s0['dy'] / 2)
    row('shell slot length', 1.9, 0.05, s0['dy'])
    row('shell slot width', 0.7, 0.05, s0['dx'])
    row('shell slots, centre to centre', 7.3, 0.05, s1['x'] - s0['x'])
    row('shell slots, same distance each side of the centre line', 0.0, 0.0, s1['x'] + s0['x'])
    row('second slot: same Y, length and width as the first', 0.0, 0.0,
        abs(s1['y'] - s0['y']) + abs(s1['dy'] - s0['dy']) + abs(s1['dx'] - s0['dx']))
    row('slot centre to contact row 1 (D-, ID)', 3.85, 0.05, pads['2']['y'] - s0['y'])
    row('row 1: D- and ID at the same distance', 0.0, 0.0, pads['2']['y'] - pads['4']['y'])
    row('row 1 to row 2 (VBUS, D+, GND)', 1.2, 0.05, pads['1']['y'] - pads['2']['y'])
    row('row 2: VBUS, D+, GND at the same distance', 0.0, 0.0,
        abs(pads['1']['y'] - pads['3']['y']) + abs(pads['5']['y'] - pads['3']['y']))
    for a, b in (('1', '2'), ('2', '3'), ('3', '4'), ('4', '5')):
        row('across, %s to %s' % (pads[a]['fn'], pads[b]['fn']), 0.8, 0.05, pads[a]['x'] - pads[b]['x'])
    row('across, VBUS to GND', 3.2, 0.05, pads['1']['x'] - pads['5']['x'])
    row('D+ on the centre line', 0.0, 0.0, pads['3']['x'])
    for n in '12345':
        row('contact hole diameter, pad %s %s' % (n, pads[n]['fn']), 0.7, 0.05, pads[n]['dx'])
        row('contact land length, pad %s' % n, 1.65, 0.1, pads[n]['sy'])
        row('contact land width, pad %s' % n, 1.1, 0.05, pads[n]['sx'])
        row('hole centre from the land end, pad %s' % n, 0.55, 0.05,
            pads[n]['sy'] / 2 - abs(pads[n]['oy']))
    row('row 2 lands run away from the edge (shift +)', 0.275, 0.0, pads['1']['oy'])
    row('row 1 lands run towards the edge (shift -)', -0.275, 0.0, pads['2']['oy'])
    row('shell land length', 2.7, 0.1, s0['sy'])
    row('shell land width', 1.7, 0.1, s0['sx'])
    row('shell land past each end of the slot', 0.4, 0.05, (s0['sy'] - s0['dy']) / 2)
    strip, rear_a, rear_b = zones
    row('restricted strip: starts at the edge', 0.0, 0.0, strip[1])
    row('restricted strip: depth from the edge', 1.2, 0.1, strip[3] - strip[1])
    row('restricted strip: width', 6.2, 0.1, strip[2] - strip[0])
    row('rear restricted areas: from the edge', 5.0, 0.1, rear_a[1])
    row('rear restricted areas: length', 2.5, 0.1, rear_a[3] - rear_a[1])
    row('rear restricted areas: between inner edges', 6.0, 0.1, rear_b[0] - rear_a[2])
    row('rear restricted areas: width, first', 1.4, 0.1, rear_a[2] - rear_a[0])
    row('rear restricted areas: width, second', 1.4, 0.1, rear_b[2] - rear_b[0])
    row('connector face in front of the PCB edge', 2.0, 0.0, -min(fy))
    row('connector outline, across', 7.7, 0.0, max(fx) - min(fx))
    row('connector outline, face to rear', 9.0, 0.0, max(fy) - min(fy))

    print('Footprint %s read back from %s' % (NAME, os.path.basename(path)))
    print('%-58s %8s %6s %8s' % ('dimension (mm)', 'drawing', 'tol', 'file'))
    for what, drawing, tol, got, verdict in rows:
        print('%-58s %8.3f %6s %8.3f  %s' % (what, drawing, ('+-%g' % tol) if tol else '', got, verdict))

    # what follows from those, not on the drawing
    print()
    print('Worked out from the above (not dimensions on the drawing):')
    print('  row 1 holes are %.2f mm from the PCB edge, row 2 holes %.2f mm' % (pads['2']['y'], pads['1']['y']))
    d = math.hypot(pads['1']['x'] - pads['2']['x'], pads['1']['y'] - pads['2']['y'])
    print('  nearest two contact holes: %.3f mm centre to centre, %.3f mm of board between the holes,'
          % (d, d - HOLE))
    print('    %.3f mm between their lands (round ends of radius %.2f on the hole centres)'
          % (d - LAND_W, LAND_W / 2))
    print('  lands in the same row: %.2f mm apart' % (2 * PITCH - LAND_W))
    print('  copper ring round a contact hole: %.2f mm at the sides' % ((LAND_W - HOLE) / 2))
    print('  copper ring round a shell slot: %.2f mm at the sides, %.2f mm at the ends'
          % ((SHELL_LAND_W - SLOT_W) / 2, SHELL_LAND_PAST_SLOT))
    print('  shell land starts %.2f mm from the PCB edge; the slot %.2f mm'
          % (s0['y'] - s0['sy'] / 2, s0['y'] - s0['dy'] / 2))
    over = STRIP_W / 2 - (SLOT_X - SHELL_LAND_W / 2)
    print('  each shell land reaches %.2f mm into the restricted edge strip (its own net, the shell)' % over)
    print()
    print('RESULT: %d of %d dimensions differ from the drawing' % (bad, len(rows)))
    return bad


def main():
    lib = sys.argv[1]
    if not os.path.isdir(lib):
        os.makedirs(lib)        # a KiCad footprint library is a folder named *.pretty
    board, fp = build()
    # an empty folder is not recognised as a library, so name the KiCad plugin
    pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP).FootprintSave(lib, fp)
    path = os.path.join(lib, NAME + '.kicad_mod')
    sys.exit(1 if check(path) else 0)


if __name__ == '__main__':
    main()
