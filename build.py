#!/usr/bin/env python3
"""Slapstic tap: a pass-through under ONE Race Drivin' / Hard Drivin' program ROM that brings
AB15 (pin 27) and AB16 (pin 1) out to a 2-pin header, for the no-slapstic jumper mod without
soldering to the main board.

    python3 build.py [notch|far]   -> slaptap.kicad_pcb (header past pin 1/28) or slaptap_far.kicad_pcb
                                      (header past pin 14/15); then kicad-cli for DRC / gerbers / renders

Why this shape (MultiSync main PCB, SP-327 sheet 5): the slapstic socket 200K has no AB15/AB16,
but its two outputs - pin 9 (BS1) and pin 10 (BS0) - are single nets that run to pin 1 / pin 27
of BOTH 200Y and 210Y.  So with the slapstic pulled, two jumper wires from this header into the
empty slapstic socket (AB16 -> pin 9, AB15 -> pin 10) are the whole mod.  Any R..X socket of
either lane carries AB15/AB16 on pins 27/1; this board passes all 28 pins straight through.

U1 is a Mill-Max 111-93-628-41-001000 long-solder-tail socket (.170" x .020" tails): soldered
into this 1.2 mm board, about 3.1 mm of tail is left to plug into the main board's socket, and
the ROM plugs into it on top.  The board is exactly the socket's width so tightly packed ROMs
do not care; the header lives in a 5.3 mm extension past the pin 1 / pin 28 end.
"""
import re, math, sys, uuid as U
# which end of the chip the header sits past: "notch" (pin 1/28, the default) or "far" (pin 14/15)
END = sys.argv[1] if len(sys.argv) > 1 else "notch"
assert END in ("notch", "far")
NAME = "slaptap" if END == "notch" else "slaptap_far"
FP = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
THICK = 1.2
# socket body is 17.78 x 35.56 mm centred on the pad field; the header extension is at -Y (pin 1/28 end)
# 0.23 mm wider than the socket body each side: 0.7 mm of board outside the pads
if END == "notch":
    X1, X2, Y1, Y2 = -1.50, 16.74, -7.00, 34.52
    HDR_Y = -4.60
else:
    X1, X2, Y1, Y2 = -1.50, 16.74, -1.50, 40.02
    HDR_Y = 33.02 + 4.60
PLACE = {   # ref: (lib, footprint, x, y, rot)
 "U1": ("Package_DIP", "DIP-28_W15.24mm", 0.00, 0.00, 0),
 "J1": ("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", 6.35, HDR_Y, 90),
}
NETS = ["", "AB16", "AB15"] + ["P%d" % n for n in range(2, 27)] + ["P28"]
NUM = {n: i for i, n in enumerate(NETS)}
padnet = {("U1", "1"): "AB16", ("U1", "27"): "AB15", ("U1", "28"): "P28", ("J1", "1"): "AB16", ("J1", "2"): "AB15"}
for n in range(2, 27): padnet[("U1", str(n))] = "P%d" % n      # every other pin: its own net, pass-through only

def close(t, i):
    d = 0
    for j in range(i, len(t)):
        if t[j] == '(': d += 1
        elif t[j] == ')':
            d -= 1
            if d == 0: return j

out = []
for ref, (lib, name, x, y, rot) in PLACE.items():
    t = open(FP + lib + ".pretty/" + name + ".kicad_mod").read().rstrip()
    res, i = [], 0
    while True:
        m = re.search(r'\(pad "([^"]+)"', t[i:])
        if not m: res.append(t[i:]); break
        s = i + m.start(); e = close(t, s)
        net = padnet.get((ref, m.group(1)))
        body = t[s:e]
        if net: body += '\n\t\t\t(net %d "%s")' % (NUM[net], net)
        res.append(t[i:s]); res.append(body); res.append(")")
        i = e + 1
    t = "".join(res)
    t = t.replace('(footprint "', '(footprint "%s:' % lib, 1)
    t = re.sub(r'(\(footprint "[^"]+"\s*\n\s*\(version [0-9]+\)\s*\n\s*\(generator[^\n]*\n(?:\s*\(generator_version[^\n]*\n)?)',
               r'\1\t(at %.3f %.3f %d)\n\t(uuid "%s")\n' % (x, y, rot, U.uuid4()), t, count=1)
    t = re.sub(r'\(property "Reference" "[^"]*"', '(property "Reference" "%s"' % ref, t, count=1)
    # reference designators go to the fab layer: the silkscreen in the 5 mm extension is for the signal labels
    i = t.index('(property "Reference"'); j = close(t, i)
    t = t[:i] + t[i:j].replace('(layer "F.SilkS")', '(layer "F.Fab")', 1) + t[j:]
    if ref == "U1":                               # a socket, not a chip: drop the DIP body 3D model
        while "(model " in t:
            i = t.index("(model "); t = t[:i] + t[close(t, i)+1:]
    out.append(t)

segs, trk = [], []
def T(x1, y1, x2, y2, net, layer="B.Cu", w=0.3):
    segs.append((x1, y1, x2, y2, net))
    trk.append('\t(segment (start %.3f %.3f) (end %.3f %.3f) (width %.2f) (layer "%s")\n\t\t(net %d) (uuid "%s")\n\t)\n'
               % (x1, y1, x2, y2, w, layer, NUM[net], U.uuid4()))
def poly(net, pts, layer="B.Cu"):       # both taps run on the back, leaving the front of the extension for labels
    for (a, b), (c, d) in zip(pts, pts[1:]): T(a, b, c, d, net, layer)
if END == "notch":
    # AB16: U1 pin 1 (0,0) up and across to header pin 1
    poly("AB16", [(0.0, 0.0), (0.0, -2.0), (2.6, HDR_Y), (6.35, HDR_Y)])
    # AB15: U1 pin 27 (15.24, 2.54), inside pin 28, up and across to header pin 2
    poly("AB15", [(15.24, 2.54), (13.6, 0.9), (13.6, -2.0), (11.0, HDR_Y), (8.89, HDR_Y)])
else:
    # both taps run the length of the board just inside their own pin row, then turn in to the header
    poly("AB16", [(0.0, 0.0), (2.0, 0.0), (2.0, 35.0), (4.62, HDR_Y), (6.35, HDR_Y)])
    poly("AB15", [(15.24, 2.54), (13.24, 2.54), (13.24, 35.0), (10.62, HDR_Y), (8.89, HDR_Y)])

def text(s, x, y, layer, size=0.9, mirror=False, rot=0):
    return ('\t(gr_text "%s" (at %.2f %.2f %d) (layer "%s") (uuid "%s")\n\t\t(effects (font (size %.2f %.2f) (thickness %.2f))%s)\n\t)\n'
            % (s, x, y, rot, layer, U.uuid4(), size, size, size * 0.16, " (justify mirror)" if mirror else ""))
silk = ""
ly = HDR_Y - 0.7                                  # the two-line labels straddle the header's row
silk += text("AB16", 2.7, ly, "F.SilkS", 0.8) + text("K-9", 2.7, ly + 1.4, "F.SilkS", 0.8)
silk += text("AB15", 12.55, ly, "F.SilkS", 0.8) + text("K-10", 12.55, ly + 1.4, "F.SilkS", 0.8)
silk += text("SLAPSTIC TAP", 7.62, 16.0, "F.SilkS", 1.1, rot=90)
silk += text("ROM PIN 1", 7.62, 2.6, "F.SilkS", 0.8)
# the back carries the whole instruction, readable with the board in hand (kept inside the two long taps)
back = ["SLAPSTIC TAP A" if END == "notch" else "SLAPSTIC TAP B", "ROM 200R-200X", "OR 210R-210X", "NOT 200Y 210Y", "PULL 200K",
        "AB16 > 200K-9", "AB15 > 200K-10", "PCB 1.2MM", "MM 111-93-628"]
for k, line in enumerate(back):
    silk += text(line, 7.62, 5.5 + k * 3.0, "B.SilkS", 0.8, mirror=True)
# notch mark at the pin 1 end, front
silk += ('\t(gr_arc (start 6.42 -0.6) (mid 7.62 0.6) (end 8.82 -0.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "%s"))\n' % U.uuid4())

edge = "".join('\t(gr_line (start %.2f %.2f) (end %.2f %.2f)\n\t\t(stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (uuid "%s")\n\t)\n'
               % (a, b, c, d, U.uuid4()) for a, b, c, d in ((X1,Y1,X2,Y1), (X2,Y1,X2,Y2), (X2,Y2,X1,Y2), (X1,Y2,X1,Y1)))
LAYERS = "\n".join('\t\t(%d "%s" %s)' % v for v in [
 (0,"F.Cu","signal"),(2,"B.Cu","signal"),(9,"F.Adhes","user"),(11,"F.Paste","user"),
 (13,"F.SilkS","user"),(15,"F.Mask","user"),(17,"B.Mask","user"),(31,"B.SilkS","user"),
 (33,"B.Paste","user"),(35,"B.Adhes","user"),(37,"Edge.Cuts","user"),(39,"Margin","user"),
 (41,"F.CrtYd","user"),(43,"B.CrtYd","user"),(45,"F.Fab","user"),(47,"B.Fab","user")])
open(NAME + ".kicad_pcb", "w").write(
 '(kicad_pcb\n\t(version 20241229)\n\t(generator "slaptap")\n\t(generator_version "10.0")\n'
 '\t(general (thickness %.1f) (legacy_teardrops no))\n\t(paper "A4")\n\t(layers\n%s\n\t)\n'
 '\t(setup (pad_to_mask_clearance 0))\n%s\n%s\n%s\n%s\n%s\n)\n'
 % (THICK, LAYERS, "\n".join('\t(net %d "%s")' % (i, n) for i, n in enumerate(NETS)), "\n".join(out), edge, silk, "".join(trk)))

# ---- self-check: tracks against foreign pads, pads inside the outline ----
padpos = {}
for ref, (lib, name, x, y, rot) in PLACE.items():
    t0 = open(FP + lib + ".pretty/" + name + ".kicad_mod").read()
    c, s2 = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for m in re.finditer(r'\(pad "([^"]+)"[^\n]*\n\s*\(at ([-\d.]+) ([-\d.]+)', t0):
        px, py = float(m.group(2)), float(m.group(3))
        padpos[(ref, m.group(1))] = (round(x + px*c + py*s2, 3), round(y - px*s2 + py*c, 3))
def dist(px, py, x1, y1, x2, y2):
    dx, dy = x2-x1, y2-y1; L = dx*dx + dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px-x1)*dx + (py-y1)*dy) / L))
    return math.hypot(px - (x1 + t*dx), py - (y1 + t*dy))
worst = 9
for (x1, y1, x2, y2, net) in segs:
    for key, (px, py) in padpos.items():
        if padnet.get(key) == net: continue
        worst = min(worst, dist(px, py, x1, y1, x2, y2) - 0.85 - 0.15)       # pad radius ~0.85, half track 0.15
print("J1 pads:", padpos[("J1", "1")], padpos[("J1", "2")])
print("min track-to-foreign-pad clearance: %.2f mm  %s" % (worst, "PASS" if worst >= 0.25 else "FAIL"))
ok = all(X1 + 0.3 <= p[0] <= X2 - 0.3 and Y1 + 0.3 <= p[1] <= Y2 - 0.3 for p in padpos.values())
print("%s (%s end): board %.2f x %.2f mm, %.1f mm thick; pads inside outline: %s" % (NAME, END, X2 - X1, Y2 - Y1, THICK, "PASS" if ok else "FAIL"))
