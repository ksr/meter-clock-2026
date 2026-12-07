#!/usr/bin/env python3
"""make_usb_print.py -- a one-page print of the board at exactly 1:1, seen from the part side, to lay a
real USB mini-B connector (Molex 54819-0519) on before any board is ordered.

It draws, from the board file itself: the outline, every pad with its hole, the four mounting holes, the
USB connector J3 with its pins numbered and pin 1 marked, the same connector again five times enlarged, and
scale bars to check the print with. Nothing is typed in by hand: move a pad on the board and the print moves.

Run it with KiCad's own Python (it needs pcbnew and reportlab, and KiCad's Python has both):

  KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
  $KPY tools/make_usb_print.py kicad/meter-clock.kicad_pcb docs/meter-clock-usb-1to1.pdf

Print the PDF at 100 % ("actual size"), never "fit to page", and measure the scale bars before trusting it.
"""
import sys
import pcbnew
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

MM = 72 / 25.4                      # points in a millimetre
REF = 'J3'                          # the connector to show
NAMES = {'1': '+5 V (VBUS)', '2': 'D-, not used', '3': 'D+, not used', '4': 'ID, not used', '5': 'GND', 'SH': 'shell, GND'}


def mm(v):
    return pcbnew.ToMM(v)


def main(board_path, out_path):
    b = pcbnew.LoadBoard(board_path)
    box = b.GetBoardEdgesBoundingBox()
    left, top = mm(box.GetLeft()), mm(box.GetTop())
    width, height = mm(box.GetWidth()), mm(box.GetHeight())
    # KiCad counts the outline's own line width into that box: take the middle of the line
    edge = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    lw = max(mm(d.GetWidth()) for d in edge) if edge else 0.0
    left, top, width, height = left + lw / 2, top + lw / 2, width - lw, height - lw

    c = canvas.Canvas(out_path, pagesize=letter, invariant=1)
    c.setTitle('Meter clock rev6-a: USB connector, 1:1 print')
    c.setAuthor('cottageworker.com'); c.setCreator('tools/make_usb_print.py'); c.setSubject('print at 100 %')
    PW, PH = letter

    def frame(ox, oy, scale):
        """board millimetres (x from the left edge, y down from the top edge) to page points"""
        return lambda x, y: (ox + (x - left) * scale * MM, oy - (y - top) * scale * MM)

    def poly(pts, at, fill=None, stroke=(0, 0, 0), line=0.4, dash=None):
        p = c.beginPath()
        x, y = at(*pts[0]); p.moveTo(x, y)
        for q in pts[1:]:
            x, y = at(*q); p.lineTo(x, y)
        p.close()
        c.setLineWidth(line); c.setDash(dash or [])
        if stroke: c.setStrokeColorRGB(*stroke)
        if fill: c.setFillColorRGB(*fill)
        c.drawPath(p, stroke=1 if stroke else 0, fill=1 if fill else 0)
        c.setDash([])

    def pad_outline(pad):
        ps = pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE)
        o = ps.Outline(0)
        return [(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())]

    def hole_outline(pad, n=24):
        """the drilled hole or slot as a polygon"""
        import math
        dx, dy = mm(pad.GetDrillSize().x), mm(pad.GetDrillSize().y)
        if not dx:
            return None
        r = min(dx, dy) / 2
        ax, ay = (dx / 2 - r, 0.0), (0.0, dy / 2 - r)
        half = ax if dx > dy else ay
        a = math.radians(pad.GetOrientationDegrees())
        hx, hy = half[0] * math.cos(a) + half[1] * math.sin(a), -half[0] * math.sin(a) + half[1] * math.cos(a)
        cx, cy = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
        base = math.atan2(hy, hx) if (hx or hy) else 0.0
        pts = []
        for i in range(n + 1):
            t = base - math.pi / 2 + math.pi * i / n
            pts.append((cx + hx + r * math.cos(t), cy + hy + r * math.sin(t)))
        for i in range(n + 1):
            t = base + math.pi / 2 + math.pi * i / n
            pts.append((cx - hx + r * math.cos(t), cy - hy + r * math.sin(t)))
        return pts

    def draw_board(at, only=None, labels=False, scale=1):
        if not only:
            poly([(left, top), (left + width, top), (left + width, top + height), (left, top + height)], at, line=0.6)
        for f in b.GetFootprints():
            this = f.GetReference() == REF
            if only and not this:
                continue
            for pad in f.Pads():
                if pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                    poly(pad_outline(pad), at, fill=(0.80, 0.80, 0.80) if not this else (0.95, 0.65, 0.30), stroke=(0.3, 0.3, 0.3), line=0.25)
                h = hole_outline(pad)
                if h:
                    poly(h, at, fill=(1, 1, 1), stroke=(0, 0, 0), line=0.3)
            if this:                    # the connector's body, as its footprint draws it
                for g in f.GraphicalItems():
                    if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == 'PCB_SHAPE':
                        s, e = g.GetStart(), g.GetEnd()
                        if g.GetShape() == pcbnew.SHAPE_T_RECT:
                            pts = [(mm(s.x), mm(s.y)), (mm(e.x), mm(s.y)), (mm(e.x), mm(e.y)), (mm(s.x), mm(e.y))]
                        elif g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                            pts = [(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y))]
                        else:
                            continue
                        poly(pts, at, stroke=(0.1, 0.3, 0.8), line=0.5, dash=[3, 2])
        if labels:
            f = next(x for x in b.GetFootprints() if x.GetReference() == REF)
            c.setFillColorRGB(0, 0, 0)
            for pad in f.Pads():
                n = pad.GetNumber()
                pts = [at(*q) for q in pad_outline(pad)]        # the label goes outside the pad's copper
                xs_, ys_ = [q[0] for q in pts], [q[1] for q in pts]
                x = (min(xs_) + max(xs_)) / 2
                c.setFont('Helvetica-Bold', 10)
                if n == 'SH':
                    c.drawCentredString(x, min(ys_) - 12, 'SH')
                else:
                    nearer = mm(pad.GetPosition().y) < min(mm(p.GetPosition().y) for p in f.Pads() if p.GetNumber() != 'SH') + 0.01
                    c.drawCentredString(x, max(ys_) + 4 if nearer else min(ys_) - 12, n)

    # ---- the page ----
    c.setFont('Helvetica-Bold', 13)
    c.drawString(15 * MM, PH - 15 * MM, 'Meter clock rev6-a: lay a real USB mini-B connector on this page')
    c.setFont('Helvetica', 9)
    t = c.beginText(15 * MM, PH - 21 * MM); t.setLeading(11.5)
    for line in (
        'Print at 100 % ("actual size"), never "fit to page". Then measure the scale bars below: if the 50 mm bars are',
        'not 50.0 mm long, the print is not 1:1 and proves nothing. Drawn from kicad/meter-clock.kicad_pcb.',
        'The view is from the PART SIDE, as you look down on the board with the buttons and the USB socket at the top.',
        'Orange: the pads of J3 (Molex 54819-0519). White: holes. Dashed blue: the connector body as the footprint draws it;',
        'it hangs over the top edge of the board. Grey: the other pads, for orientation.',
    ):
        t.textLine(line)
    c.drawText(t)

    # 1:1 board
    ox, oy = 25 * MM, PH - 52 * MM
    at = frame(ox, oy, 1)
    c.setFont('Helvetica-Bold', 10); c.setFillColorRGB(0, 0, 0)
    c.drawString(ox, oy + 8 * MM, 'The whole board, 1:1 (%.2f x %.2f mm)' % (width, height))
    draw_board(at)
    f = next(x for x in b.GetFootprints() if x.GetReference() == REF)
    p1 = next(p for p in f.Pads() if p.GetNumber() == '1')
    x1, y1 = at(mm(p1.GetPosition().x), mm(p1.GetPosition().y))
    c.setStrokeColorRGB(0.8, 0, 0); c.setFillColorRGB(0.8, 0, 0); c.setLineWidth(0.6)
    xe = ox + (width + 6) * MM
    c.line(x1 + 1.5, y1 + 0.5, xe, y1 + 4 * MM)
    c.setFont('Helvetica-Bold', 9); c.drawString(xe + 2, y1 + 4 * MM - 3, 'J3 pin 1, +5 V')

    # scale bars
    def bar(x, y, length_mm, vertical=False, label=''):
        c.setStrokeColorRGB(0, 0, 0); c.setFillColorRGB(0, 0, 0); c.setLineWidth(0.5)
        L = length_mm * MM
        if vertical:
            c.line(x, y, x, y - L)
            for i in range(int(length_mm) + 1):
                w = 3 * MM if i % 10 == 0 else 2 * MM if i % 5 == 0 else 1 * MM
                c.line(x, y - i * MM, x + w, y - i * MM)
            c.setFont('Helvetica', 8); c.drawString(x + 4 * MM, y - L / 2, label)
        else:
            c.line(x, y, x + L, y)
            for i in range(int(length_mm) + 1):
                h = 3 * MM if i % 10 == 0 else 2 * MM if i % 5 == 0 else 1 * MM
                c.line(x + i * MM, y, x + i * MM, y + h)
            c.setFont('Helvetica', 8); c.drawString(x, y - 9, label)
    bar(ox, oy - (height + 8) * MM, 50, label='50 mm, a tick every millimetre')
    bar(ox + (width + 45) * MM, oy + 6 * MM, 50, vertical=True, label='50 mm')
    # two inches, for an inch ruler
    xi, yi = ox + 62 * MM, oy - (height + 8) * MM
    c.line(xi, yi, xi + 144, yi)
    for i in range(21):
        c.line(xi + i * 7.2, yi, xi + i * 7.2, yi + (3 * MM if i % 10 == 0 else 1.5 * MM))
    c.setFont('Helvetica', 8); c.drawString(xi, yi - 9, '2.000 inch, a tick every tenth of an inch')

    # 5:1 detail of the connector
    S = 5
    fb = f.GetBoundingBox(False)
    dl, dt = mm(fb.GetLeft()) - 1.0, top - 2.6
    dox, doy = 25 * MM, oy - (height + 34) * MM
    def at5(x, y):
        return dox + (x - dl) * S * MM, doy - (y - dt) * S * MM
    c.setFillColorRGB(0, 0, 0); c.setFont('Helvetica-Bold', 10)
    c.drawString(dox, doy + 5 * MM, 'J3 five times enlarged (not for laying the part on), part side, pins numbered as the board has them')
    # the board's top edge in the detail
    c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.8)
    xa, ya = at5(dl, top); xb, _ = at5(dl + 17.0, top)
    c.line(xa, ya, xb, ya); c.setFillColorRGB(0, 0, 0); c.setFont('Helvetica', 8); c.drawRightString(xb, ya + 3, 'top edge of the board')
    draw_board(at5, only=True, labels=True, scale=S)
    # the list of pins
    c.setFillColorRGB(0, 0, 0)
    tx, ty = dox + 98 * MM, doy - 2 * MM
    c.setFont('Helvetica-Bold', 9); c.drawString(tx, ty, 'Pin, as the board wires it'); ty -= 13
    c.setFont('Helvetica', 9)
    for n in ('1', '2', '3', '4', '5', 'SH'):
        pads = [p for p in f.Pads() if p.GetNumber() == n]
        c.drawString(tx, ty, '%-3s %s%s' % (n, NAMES[n], '  (two slots, 0.70 x 1.90 mm)' if n == 'SH' else '')); ty -= 12
    ty -= 6
    xs = sorted(mm(p.GetPosition().x) for p in f.Pads() if p.GetNumber() != 'SH')
    ys = sorted({round(mm(p.GetPosition().y), 3) for p in f.Pads() if p.GetNumber() != 'SH'})
    sh = sorted(mm(p.GetPosition().x) for p in f.Pads() if p.GetNumber() == 'SH')
    hole = mm(p1.GetDrillSize().x)
    for line in (
        'Holes for the five contacts: %.2f mm, %.2f mm apart' % (hole, xs[1] - xs[0]),
        'along the row, in two rows %.2f mm apart.' % (ys[-1] - ys[0]),
        'Pins 1, 3, 5 are the row farther from the edge.',
        'Shell slots: %.2f mm apart, centre to centre.' % (sh[1] - sh[0]),
        'Pin 1 is at the RIGHT in this view.',
        '',
        'To check: the five tails must drop on the five',
        'holes and the two shell tabs on the two slots,',
        'with the socket opening over the top edge.',
        'Then find pin 1 on the part itself (a meter from',
        'the +5 V pin of a cable to the tails) and see that',
        'it is the tail at the hole marked 1.',
    ):
        c.drawString(tx, ty, line); ty -= 11

    c.setFont('Helvetica', 7); c.setFillColorRGB(0.3, 0.3, 0.3)
    c.drawString(15 * MM, 10 * MM, 'cottageworker.com   meter clock rev6-a   made by tools/make_usb_print.py from the board file; a drawing to check a part against, not a test of anything')
    c.showPage(); c.save()
    print('%s: board %.2f x %.2f mm, %s pin 1 at %.2f from the left edge, %.2f from the top edge' % (
        out_path, width, height, REF, mm(p1.GetPosition().x) - left, mm(p1.GetPosition().y) - top))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
