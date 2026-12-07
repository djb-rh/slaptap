# Slapstic tap

A plug-in replacement for the soldered jumpers of the Race Drivin' / Hard Drivin' no-slapstic mod,
for people who keep their sixteen 27C512s.  No soldering on the game board: one small board under
one ROM, two jumper wires into the empty slapstic socket.

![Variant A, top](slaptap_top.png) ![Variant A, bottom](slaptap_bottom.png)

The mod itself, and the tool that makes the slapstic-free ROM images from your own dumps, are in
[racedrivin-tools](https://github.com/djb-rh/racedrivin-tools)
([docs/slapfree.md](https://github.com/djb-rh/racedrivin-tools/blob/main/docs/slapfree.md)).
This repository holds only the board.

## Wiring

One board goes under **one** program ROM (any of 200R–200X or 210R–210X, **not** 200Y/210Y) and
brings two address lines out to a header. Two jumper wires with round machined pins run from the
header into the **empty slapstic socket 200K**:

| Header | Signal | ROM pin | Goes to |
|---|---|---|---|
| left, marked AB16 / K-9 | AB16 | 1 | slapstic socket **pin 9** |
| right, marked AB15 / K-10 | AB15 | 27 | slapstic socket **pin 10** |

Why that is the whole mod (SP-327 sheet 5): the slapstic's two outputs, pin 9 (BS1) and pin 10
(BS0), are single nets that run to pin 1 and pin 27 of *both* 200Y and 210Y. With the chip pulled,
driving those two socket pins from AB16 and AB15 gives both end ROMs their upper address bits. The
slapstic socket itself has no AB15/AB16 (it only sees AB1–AB14), which is why they are tapped off a
ROM. The ROM images must be the slapstic-free ones (`slapfree.py`).

**One board per game board.**  AB16 and AB15 are bussed to pins 1 and 27 of every program ROM from
R to X in both lanes, so a tap under any one of those fourteen ROMs picks up the same two signals,
and the two slapstic socket pins feed both 200Y and 210Y.  A cockpit or compact needs one.  A
Panorama has three boards with a slapstic (the centre board and each side pod), so it needs three.

The back of the board carries the same wiring in silkscreen.

## Two variants

| Variant | Header sits past | Files |
|---|---|---|
| **A** (`slaptap`) | the pin 1 / pin 28 end (the notch end) | `slaptap.kicad_pcb`, `fab/`, `slaptap_fab.zip` |
| **B** (`slaptap_far`) | the pin 14 / pin 15 end | `slaptap_far.kicad_pcb`, `fab_far/`, `slaptap_far_fab.zip` |

Same parts, same size, same wiring; pick whichever end of your chosen ROM has room. On B the two
taps run the length of the board on the back, just inside each pin row.

## Board

18.24 × 41.52 mm, 2 layers, **1.2 mm thick** (order it at 1.2, not the default 1.6). Gerbers and
Excellon drills are in `fab/` and `fab_far/`; `python3 build.py notch` or `python3 build.py far`
regenerates the board files.

## Parts

| Ref | Part |
|---|---|
| U1 | Mill-Max **111-93-628-41-001000** — 28-pin, 0.6" long-solder-tail DIP socket; tails .170" long, .020" diameter |
| J1 | 1×2 pin header, 2.54 mm, vertical |

## Assembly

1. Fit U1 from the top with its notch at the end marked ROM PIN 1 (the header end on variant A,
   the opposite end on B), seated flat, and solder every pin from
   the bottom. With the 1.2 mm board about 3.1 mm of each tail is left below it: that is what plugs
   into the main board's socket. Do not trim the tails.
2. Fit J1 from the top and solder it; **trim its two tails flush** underneath so they cannot touch
   anything on the main board.
3. Pull the chosen ROM, plug the board into its socket (pin 1 to pin 1), and plug the ROM into U1.
4. Pull the slapstic from 200K and run the two jumper wires as in the table.

Hand-soldering U1 tends to let solder climb the tails, which makes the board hard to plug in.
[paste/](paste/) has a laser-cut stencil and a printed frame for reflowing the socket instead
(pin-in-paste, eight boards a run).

The board is 0.23 mm wider than the socket body on each side and extends 5.7 mm past one end
of the socket, where the header sits; it raises that one ROM by about 5.4 mm.

## Status

Designed 2026-10-04, DRC clean (copper).  Both variants were fabricated and assembled in
November 2026.  Not yet confirmed running in a game board; this line changes when one has.
The stencil and frame in `paste/` have been cut and printed but the reflow run is still to do.

## Licence

GPL-3.0, see [LICENSE](LICENSE).  No ROM data here or anywhere in these projects.
