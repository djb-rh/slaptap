# Slapstic tap

A plug-in replacement for the soldered jumpers of the Race Drivin' / Hard Drivin' no-slapstic mod,
for people who keep their sixteen 27C512s.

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

## Board

18.24 × 41.52 mm, 2 layers, **1.2 mm thick** (order it at 1.2, not the default 1.6). Gerbers and
Excellon drills are in `fab/`; `python3 build.py` regenerates `slaptap.kicad_pcb`.

## Parts

| Ref | Part |
|---|---|
| U1 | Mill-Max **111-93-628-41-001000** — 28-pin, 0.6" long-solder-tail DIP socket; tails .170" long, .020" diameter |
| J1 | 1×2 pin header, 2.54 mm, vertical |

## Assembly

1. Fit U1 from the top with its notch at the header end, seated flat, and solder every pin from
   the bottom. With the 1.2 mm board about 3.1 mm of each tail is left below it: that is what plugs
   into the main board's socket. Do not trim the tails.
2. Fit J1 from the top and solder it; **trim its two tails flush** underneath so they cannot touch
   anything on the main board.
3. Pull the chosen ROM, plug the board into its socket (pin 1 to pin 1), and plug the ROM into U1.
4. Pull the slapstic from 200K and run the two jumper wires as in the table.

The board is 0.23 mm wider than the socket body on each side and extends 5.7 mm past the pin 1/28
end, where the header sits; it raises that one ROM by about 5.4 mm.

## Status

Designed 2026-10-04. DRC clean (copper), not yet fabricated or tested.
