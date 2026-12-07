# Pin-in-paste fixture for the slaptap boards

Reflow-solders the Mill-Max long-tail socket instead of hand-soldering it, so a metered
amount of solder fills each hole and none climbs the tail.  Eight boards per run, either
variant in any pocket.

| File | What |
|---|---|
| `stencil.svg` | Laser cut file, 140 x 126 mm.  Blue = apertures and pin holes, red = outline (cut it last). |
| `frame.stl` / `frame.scad` | Printed frame, 140 x 126 x 6 mm, with four stencil pins. |
| `overlay.svg` / `overlay.png` | The stencil openings drawn over one real board.  Look at this before cutting. |
| `make_fixture.py` | Regenerates all of it from the drill files.  `--kerf 0.25` if your laser cuts wider. |

## Materials

- **Stencil:** 10 mil (0.25 mm) Mylar / PET film.  One stencil uses less than a quarter of a
  12 x 12 in sheet.  Not PVC or vinyl.
- **Paste:** Sn63/Pb37 no-clean, type 3.  Not a bismuth low-temperature paste: the socket
  tails are tin/lead plated.
- **Frame:** any filament, 0.2 mm layers, printed flat as modelled, no supports.

## Cutting the stencil

Import the SVG at its own size (140 x 126 mm; check the app shows that).  Cut the blue
shapes first and the red outline last.  The apertures are round, one centred on every
socket pad, drawn 1.8 mm so they finish at 2.0 mm after the kerf.  Cut one test square on a scrap corner first and use the lowest power that
cuts through: too much heat leaves a raised melted lip.  If there is a lip, that side goes
up, away from the boards.

Every shape runs 0.8 mm past its own starting point, because a laser does not cut the
first fraction of a millimetre of a path and would otherwise leave each disc hanging by
a tab.  If tabs still show, regenerate with a longer overrun: `--overcut 1.5`.

Check the result: round openings about 2.0 mm across, about 0.5 mm of film between them,
rows 15.24 mm apart.  Laid on a bare board, each opening should show the whole pad with a
thin ring of green round it.  The two header pads have no opening.

## Printing paste

1. Drop bare boards into the pockets, **socket side up, header end toward the HDR mark**
   (the outside edge of the frame).  Both variants go in the same way.
2. Lay the stencil on the four pins.  It is symmetric, so there is no wrong way round.
   Through the clear film every opening should be centred on its pad.
3. One firm pass with a blade up to 115 mm wide, run between the pins.  Lift the film
   straight up.
4. Press a socket into each board, notch toward the end marked ROM PIN 1, until all 28
   pin shoulders are down.  The slots in the frame clear the tails.

## Reflow

5. Lift each assembly out by the socket, turn it over and stand it on the socket's top
   face, **tails pointing up**.  Do not put the frame in the oven.
6. Leaded profile, peak about 215 C.
7. Cool, wipe the tails with isopropyl alcohol, then hand-solder the two-pin header and
   trim its tails flush.

Run one or two boards first.  Holes not filled on the tail side: raise `AP_D` in the
script (2.1 is the most the film between openings allows).  Solder visible on the tails:
lower it toward the pad size, 1.6.

## Numbers

Hole 0.8 mm, tail 0.508 mm, board 1.2 mm: the barrel round the tail holds 0.36 mm3 of
solder.  Each 2.0 mm opening prints 0.80 mm3 of paste on the pad, and the blade pushes up
to 0.60 mm3 more down the open hole.  Paste is about half metal by volume, so each pin
gets 0.40 to 0.70 mm3 of solder.  The slots in the frame are open under the holes, so
paste pushed through does not smear on the back of the board.

Some paste rides out on the tip of each tail when the socket is pressed in.  Reflowing
tails up lets it run back down to the joint.
