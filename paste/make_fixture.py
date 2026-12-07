#!/usr/bin/env python3
"""Pin-in-paste fixture for the slaptap boards: a laser-cut stencil and a printed frame.

    python3 paste/make_fixture.py [--kerf 0.20]

Reads the real hole positions and outlines from fab/ and fab_far/ and writes, next to
this script:

    stencil.svg   cut file for 10 mil (0.25 mm) Mylar, 140 x 126 mm, eight boards
    frame.scad    the printed frame the boards and the stencil sit on (-> frame.stl)

Both board variants have the same outline, and a "far" board turned end for end has its
28 socket holes exactly where a "notch" board has them, so all eight pockets and all
eight aperture groups are identical: any board goes in any pocket, HEADER END TOWARD THE
OUTSIDE EDGE of the frame (marked HDR).  The top row points up and the bottom row points
down, which makes the stencil symmetric: it cannot be put on the wrong way round or
upside down.

Paste goes on the socket side through a round aperture centred on every socket pad,
a little larger than the pad.  The blade also pushes paste down the open hole, which is
part of the dose.  The two header pads get no paste: the header is soldered by hand.

Also writes overlay.svg: the apertures drawn over one real board, to check before cutting.
"""
import re, sys, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
KERF = float(sys.argv[sys.argv.index("--kerf") + 1]) if "--kerf" in sys.argv else 0.20
# A laser does not cut the first fraction of a millimetre of a path (the tube takes a moment to
# fire), so a shape that ends exactly where it began is left hanging by a tiny tab at that point.
# Every shape therefore runs this far past its own start, cutting the beginning a second time.
OVERCUT = float(sys.argv[sys.argv.index("--overcut") + 1]) if "--overcut" in sys.argv else 0.8

# ---- process numbers ---------------------------------------------------------------
FILM = 0.254            # stencil thickness, mm (10 mil)
AP_D = 2.00             # round aperture, centred on the hole (pad is 1.60, pitch 2.54)
PAD_D, HOLE_D, TAIL_D = 1.60, 0.80, 0.508
# ---- fixture numbers ---------------------------------------------------------------
FRAME_W, FRAME_H, FRAME_T = 140.0, 126.0, 6.0
BOARD_T = 1.2           # pocket depth = board thickness, so the stencil lies flat on both
CLEAR = 0.15            # pocket clearance per side
COLS, ROWS = 4, 2
PITCH_X, PITCH_Y = 26.0, 51.5
PIN_D, PIN_H = 4.0, 1.2                     # stencil registration pins
PINS = [(sx * 62.0, sy * 55.0) for sx in (-1, 1) for sy in (-1, 1)]
PIN_FIT = 0.15          # stencil hole is this much bigger than the pin, after the kerf
SLOT_IN = 1.3           # tail slot reaches this far inboard of a pin row
POKE_D = 10.0           # hole under each board to push it out from below
CORNER_R = 3.0


def read_board(drl, pcb):
    """-> (socket holes, header holes, outline) in KiCad board coordinates (y down)."""
    holes, tool = {}, None
    for line in Path(drl).read_text().splitlines():
        m = re.fullmatch(r"T(\d+)C([\d.]+)", line)
        if m: holes[m.group(1)] = (float(m.group(2)), []); continue
        m = re.fullmatch(r"T(\d+)", line)
        if m: tool = m.group(1); continue
        m = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m: holes[tool][1].append((float(m.group(1)), -float(m.group(2))))   # drill Y is up
    sock = [p for d, pts in holes.values() if abs(d - 0.8) < 1e-6 for p in pts]
    hdr = [p for d, pts in holes.values() if abs(d - 1.0) < 1e-6 for p in pts]
    xs, ys = [], []
    t = Path(pcb).read_text()
    for m in re.finditer(r'\(gr_line \(start (-?[\d.]+) (-?[\d.]+)\) \(end (-?[\d.]+) (-?[\d.]+)\)\s*'
                         r'\(stroke[^\n]*\(layer "Edge.Cuts"\)', t):
        xs += [float(m.group(1)), float(m.group(3))]; ys += [float(m.group(2)), float(m.group(4))]
    return sock, hdr, (min(xs), min(ys), max(xs), max(ys))


def local(sock, hdr, box):
    """Pocket coordinates: origin at the board centre, y up, header end at +y."""
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    f = lambda p: (round(p[0] - cx, 3), round(cy - p[1], 3))
    s, h = [f(p) for p in sock], [f(p) for p in hdr]
    if h[0][1] < 0:                                        # header at the bottom: turn end for end
        s, h = [(-x, -y) for x, y in s], [(-x, -y) for x, y in h]
    return sorted(s), sorted(h), (round(x2 - x1, 3), round(y2 - y1, 3))


a = local(*read_board(ROOT / "fab/slaptap-PTH.drl", ROOT / "slaptap.kicad_pcb"))
b = local(*read_board(ROOT / "fab_far/slaptap_far-PTH.drl", ROOT / "slaptap_far.kicad_pcb"))
assert len(a[0]) == 28 and len(a[1]) == 2, a
assert a[0] == b[0] and a[2] == b[2], "the two variants do not share one hole pattern"
SOCK, HDR, (BW, BL) = a
ROW_X = max(x for x, _ in SOCK)                            # pin rows at +/- ROW_X
assert {abs(x) for x, _ in SOCK} == {ROW_X}
YS = sorted({y for _, y in SOCK})
print("board %.2f x %.2f mm; rows at +/-%.2f; pins y %.2f .. %.2f; header at y %.2f"
      % (BW, BL, ROW_X, YS[0], YS[-1], HDR[0][1]))

# pocket centres and orientation (+1 = header end up, -1 = turned end for end)
POCKETS = []
for r in range(ROWS):
    for c in range(COLS):
        POCKETS.append(((c - (COLS - 1) / 2) * PITCH_X, ((ROWS - 1) / 2 - r) * PITCH_Y, 1 if r == 0 else -1))

# aperture centres in frame coordinates: one on every socket hole of every pocket
APS = [(px + o * x, py + o * y) for px, py, o in POCKETS for x, y in SOCK]

# ---- checks ------------------------------------------------------------------------
area = math.pi / 4 * AP_D ** 2
paste = area * FILM
hole = math.pi / 4 * HOLE_D ** 2 * BOARD_T
barrel = math.pi / 4 * (HOLE_D ** 2 - TAIL_D ** 2) * BOARD_T
print("aperture %.2f mm round = %.2f mm2; paste on the pad %.2f mm3, plus up to %.2f mm3 pushed down the hole"
      % (AP_D, area, paste, hole))
print("  -> solder %.2f to %.2f mm3 per pin; the barrel around the tail holds %.2f mm3"
      % (paste * 0.5, (paste + hole) * 0.5, barrel))
print("web between apertures %.2f mm; overprint beyond the pad %.2f mm all round; area ratio %.1f"
      % (2.54 - AP_D, (AP_D - PAD_D) / 2, area / (math.pi * AP_D * FILM)))
assert 2.54 - AP_D >= 0.45, "apertures too close together for the film"
half_w, half_l = BW / 2 + CLEAR, BL / 2 + CLEAR
for px, py, o in POCKETS:
    assert abs(px) + half_w < FRAME_W / 2 - 8 and abs(py) + half_l < FRAME_H / 2 - 8
    for qx, qy in PINS:
        assert abs(qx - px) > half_w + PIN_D or abs(qy - py) > half_l + PIN_D
key = lambda r: tuple(round(v, 3) for v in r)
S = {key(r) for r in APS}
assert len(S) == 28 * COLS * ROWS
assert S == {key((-x, y)) for x, y in APS}, "not left-right symmetric"
assert S == {key((x, -y)) for x, y in APS}, "not top-bottom symmetric"
assert FRAME_W <= 304.8 and FRAME_H <= 304.8
print("stencil %.0f x %.0f mm (a 12 x 12 in sheet is 304.8 mm: four of these fit on one); "
      "symmetric both ways: PASS" % (FRAME_W, FRAME_H))

# ---- stencil.svg -------------------------------------------------------------------
k = KERF / 2
def sx(x): return x + FRAME_W / 2
def sy(y): return FRAME_H / 2 - y
def rect_path(x1, y1, x2, y2):
    return "M%.3f %.3f H%.3f V%.3f H%.3f Z" % (sx(x1), sy(y2), sx(x2), sy(y1), sx(x1))
def circ_path(x, y, r):
    # starts at 9 o'clock, goes once round anticlockwise (on screen), then OVERCUT further.
    # No "Z": the path is left open so that nothing but the circle itself is drawn.
    th = OVERCUT / r
    return ("M%.3f %.3f A%.3f %.3f 0 1 0 %.3f %.3f A%.3f %.3f 0 1 0 %.3f %.3f A%.3f %.3f 0 0 0 %.3f %.3f"
            % (sx(x) - r, sy(y), r, r, sx(x) + r, sy(y), r, r, sx(x) - r, sy(y),
               r, r, sx(x) - r * math.cos(th), sy(y) + r * math.sin(th)))
inner = [circ_path(x, y, AP_D / 2 - k) for x, y in APS]
inner += [circ_path(x, y, (PIN_D + PIN_FIT - KERF) / 2) for x, y in PINS]
R, W, H = CORNER_R, FRAME_W, FRAME_H
outline = ("M%.3f 0 H%.3f A%g %g 0 0 1 %.3f %.3f V%.3f A%g %g 0 0 1 %.3f %.3f H%.3f A%g %g 0 0 1 0 %.3f "
           "V%.3f A%g %g 0 0 1 %.3f 0 H%.3f" % (R, W - R, R, R, W, R, H - R, R, R, W - R, H, R, R, R, H - R, R, R, R, R,
                                               R + 2 * OVERCUT))
svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
       '  <!-- slaptap pin-in-paste stencil: 10 mil Mylar. Blue = apertures and pin holes (cut first), '
       'red = outline (cut last). Round apertures centred on the socket pads. Drawn %.2f mm undersize for the kerf; every shape overruns its start so no tab is left. -->\n'
       '  <path id="apertures" d="%s" fill="none" stroke="#0000ff" stroke-width="0.1"/>\n'
       '  <path id="outline" d="%s" fill="none" stroke="#ff0000" stroke-width="0.1"/>\n</svg>\n'
       % (W, H, W, H, KERF, " ".join(inner), outline))
(HERE / "stencil.svg").write_text(svg)

# ---- overlay.svg: the finished apertures over one board, to check before cutting ----
Z, M = 20.0, 3.0                                            # px per mm, margin in mm
ow, oh = BW + 2 * M, BL + 2 * M
ox = lambda x: (x + ow / 2) * Z
oy = lambda y: (oh / 2 - y) * Z
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (ow * Z, oh * Z, ow * Z, oh * Z),
     '<rect width="100%" height="100%" fill="#ffffff"/>',
     '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#1f6b3a" stroke="#0c3d1e" stroke-width="2"/>'
     % (ox(-BW / 2), oy(BL / 2), BW * Z, BL * Z)]
pin1 = max((p for p in SOCK if p[0] < 0), key=lambda p: p[1])
for x, y in SOCK:
    if (x, y) == pin1:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#d9b44a"/>'
                 % (ox(x - PAD_D / 2), oy(y + PAD_D / 2), PAD_D * Z, PAD_D * Z))
    else:
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#d9b44a"/>' % (ox(x), oy(y), PAD_D / 2 * Z))
for x, y in HDR:
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#d9b44a"/>' % (ox(x), oy(y), 0.85 * Z))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff"/>' % (ox(x), oy(y), 0.5 * Z))
for x, y in SOCK:
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff"/>' % (ox(x), oy(y), HOLE_D / 2 * Z))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#2b6cff" fill-opacity="0.35" stroke="#0b3fd6" stroke-width="2"/>'
             % (ox(x), oy(y), AP_D / 2 * Z))
o.append('<text x="%.1f" y="%.1f" font-family="Helvetica" font-size="20" fill="#ffffff" text-anchor="middle">header end (HDR)</text>'
         % (ox(0), oy(BL / 2 - 1.3)))
o.append('<text x="%.1f" y="%.1f" font-family="Helvetica" font-size="18" fill="#ffffff" text-anchor="middle">gold = pad, white = hole</text>'
         % (ox(0), oy(2)))
o.append('<text x="%.1f" y="%.1f" font-family="Helvetica" font-size="18" fill="#ffffff" text-anchor="middle">blue = stencil opening</text>'
         % (ox(0), oy(0.5)))
o.append('</svg>')
(HERE / "overlay.svg").write_text("\n".join(o) + "\n")

# ---- frame.scad --------------------------------------------------------------------
pin1_y, pin14_y = YS[-1], YS[0]
scad = """// slaptap pin-in-paste frame - generated by make_fixture.py, do not edit by hand.
// Print flat, as modelled, 0.2 mm layers.  Not for the oven: PLA and PETG soften long before reflow.
$fn = 48;
W = %(W)g; H = %(H)g; T = %(T)g;          // frame
bt = %(bt)g;                              // pocket depth = board thickness
pw = %(pw).3f; pl = %(pl).3f;             // pocket, clearance included
row = %(row).3f;                          // pin rows at +/- row
slot_in = %(slot_in)g;                    // tail slot inboard reach
slot_top = %(slot_top).3f;                // tail slot end beyond pin 1, toward the header
pockets = %(pockets)s;                    // [x, y, orientation]
pins = %(pins)s;

module rrect(w, h, r) { offset(r) square([w - 2*r, h - 2*r], center = true); }

module pocket_cut() {
    // the pocket itself, with relieved corners so a square-cornered board seats
    translate([0, 0, T - bt]) linear_extrude(bt + 1) {
        square([pw, pl], center = true);
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx * pw/2, sy * pl/2]) circle(r = 0.9);
    }
    // through slots for the socket tails, from each pin row out to the pocket wall
    for (s = [-1, 1]) translate([0, 0, -1]) linear_extrude(T + 2)
        translate([s * (row - slot_in) + (s > 0 ? 0 : -(pw/2 - (row - slot_in))), -pl/2])
            square([pw/2 - (row - slot_in), pl/2 + slot_top]);
    // push-out hole under the middle of the board
    translate([0, -3, -1]) cylinder(d = %(poke)g, h = T + 2);
}

difference() {
    linear_extrude(T) rrect(W, H, %(cr)g);
    for (p = pockets) translate([p[0], p[1], 0]) rotate([0, 0, p[2] > 0 ? 0 : 180]) pocket_cut();
    // header-end marks and a title, sunk so nothing stands above the surface
    for (p = pockets) translate([p[0], p[1] + p[2] * (pl/2 + 5.5), T - 0.4]) linear_extrude(1)
        text("HDR", size = 4, halign = "center", valign = "center", font = "Helvetica:style=Bold");
    for (s = [-1, 1]) translate([s * 55.5, 0, T - 0.4]) rotate([0, 0, s * 90]) linear_extrude(1)
        text("SLAPTAP PASTE  10 MIL", size = 4, halign = "center", valign = "center", font = "Helvetica:style=Bold");
}
// stencil registration pins
for (p = pins) translate([p[0], p[1], T]) {
    cylinder(d = %(pd)g, h = %(ph)g - 0.4);
    translate([0, 0, %(ph)g - 0.4]) cylinder(d1 = %(pd)g, d2 = %(pd)g - 0.8, h = 0.4);
}
""" % dict(W=FRAME_W, H=FRAME_H, T=FRAME_T, bt=BOARD_T, pw=BW + 2 * CLEAR, pl=BL + 2 * CLEAR, row=ROW_X,
           slot_in=SLOT_IN, slot_top=pin1_y + 1.3, poke=POKE_D, cr=CORNER_R, pd=PIN_D, ph=PIN_H,
           pockets="[" + ", ".join("[%g, %g, %d]" % p for p in POCKETS) + "]",
           pins="[" + ", ".join("[%g, %g]" % p for p in PINS) + "]")
(HERE / "frame.scad").write_text(scad)
print("wrote", HERE / "stencil.svg", "and", HERE / "frame.scad")
