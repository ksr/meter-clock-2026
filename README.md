# Meter clock

A clock that shows the time on analog panel meters. This repository holds its controller board: the schematic and
the board layout as a KiCad 10 project, with the documents made from them, and the drawings of the laser-cut
cases. Software for it is still to come.

**Status, 2026-12-07: ordered, not yet received.** Three bare boards of rev6-a were ordered at OSH Park on
2026-12-07, one set of three (OSH Park order SmoXe6hw). The boards have not been received, nothing has been built, and nothing has been
tested on hardware. The files the order was made from are in [`order/`](order/README.md), the record of the
order is in [`kicad/order-2026-12-07-rev6-a/`](kicad/order-2026-12-07-rev6-a/NOTE.txt) and
[`kicad/FABRICATED.md`](kicad/FABRICATED.md), and the board is held against OSH Park's published limits below.
The pre-order check passes on those files with six warnings.

**rev6-a is now an ordered board and is not changed.** Its board file, its schematic, its Gerber files and the
order zip stay as they are; a change to the design is a new revision with a new letter. What is left open is not
a change to the board: the screws at one hole, the case, and a real connector tried on the 1:1 print or on the
first bare board. All of it is under "The first order".

![The board with the standard parts fitted](images/meter-clock-top.png)

## The board

- **ATmega328P** (28-pin DIP, in a socket) with a 16 MHz crystal.
- **DS1307** real-time clock with a 32.768 kHz crystal and a CR1220 coin cell, so the time is kept while the power
  is off. It talks to the ATmega over I2C (two 2.2k pull-ups).
- **Three meter outputs** on the 2x5 header JP3 (`METERS`): ATmega pins 11, 12 and 15 on header pins 3, 5 and 7,
  each beside a ground pin (4, 6 and 8). Pin 1 is the square pad, at the header's top left with the board held
  buttons up; the odd pins run down the left column and the even pins down the right. Pins 1, 2, 9 and 10 are not
  connected. There is no series resistor for the meters on the board.
- **USB mini-B, for power only** (J3, Molex 54819-0519, through-hole, at the board edge). VBUS goes straight to
  the board's 5 V and the shell and ground pin to ground; D+, D- and ID are not connected. There is no regulator,
  no fuse and no protection: whatever the USB source gives goes to the chips.
- **Two push buttons, `UP` and `DOWN`** (S2, S3), to set the time. Side-pressed, at the board edge, pressed from
  off the board. Each connects an ATmega pin to ground when pressed (`UP` pin 4, `DOWN` pin 5); there are no
  pull-up resistors, the ATmega's own are to be used.
- **No reset button.** A reset is done by taking the power off and putting it back (pull the USB plug). With the
  optional FTDI header fitted, the adapter's DTR line still resets the chip through C3, which is how a sketch is
  loaded.
- **A power LED** (D1, red, with 330 ohm) across the supply.
- **An optional FTDI header** (below).

The board is 68.56 x 40.31 mm, with four 3.2 mm mounting holes, two copper layers and through-hole parts only, all
on the top side.

## Files

| File | What it is |
|---|---|
| [`docs/meter-clock-schematic.pdf`](docs/meter-clock-schematic.pdf) | The schematic. JP1, C3 and JP2 are crossed out: that is how KiCad draws a part that is not fitted as standard |
| [`docs/meter-clock-layout.pdf`](docs/meter-clock-layout.pdf) | The board at 2.5 times size, four pages. 1: the part side (silkscreen and pads). 2: the top copper under the silkscreen. 3: the bottom copper seen through the board. 4: the back as seen with the board turned over |
| [`docs/meter-clock-parts.csv`](docs/meter-clock-parts.csv) | The parts list as KiCad exports it |
| [`docs/meter-clock-usb-1to1.pdf`](docs/meter-clock-usb-1to1.pdf) | One page to print at 100 %: the board at 1:1 from the part side, the USB connector's pads with pin 1 marked, and scale bars to check the print with. For laying a real connector on before one is soldered |
| [`docs/CHECKS.txt`](docs/CHECKS.txt) | What was checked, how, and every number |
| [`order/`](order/README.md) | The files for a board house (Gerber and drill files), how they were made, and pictures drawn from them |
| `kicad/meter-clock-rev-6-a-gerbers.zip` | The order files as one zip: the file the order of 2026-12-07 was made from |
| [`kicad/meter-clock-rev-6-a-schematic.pdf`](kicad/meter-clock-rev-6-a-schematic.pdf) | The schematic again, beside the board: the same drawing as the one in `docs/`, kept here so the record of the order holds the schematic that matches it |
| [`kicad/order-2026-12-07-rev6-a/`](kicad/order-2026-12-07-rev6-a/NOTE.txt) | The record of the order of 2026-12-07: the zip, the schematic and placement drawings, the parts list and the pre-order check's report. Its `NOTE.txt` says what is in it |
| [`kicad/FABRICATED.md`](kicad/FABRICATED.md) | One line for each order: the date, the revision, the zip's SHA-256 and the board house |
| [`kicad/meter-clock-rev-6-a-placement.pdf`](kicad/meter-clock-rev-6-a-placement.pdf) | The placement drawing: outline, silkscreen and pads at 2.5 times size, one page |
| `kicad/pcb-check.ini` | The board's name, revision and size for the pre-order check |
| [`images/`](images/) | Renders with the parts fitted: top, at an angle, at an angle with the optional parts on, and the back |
| `kicad/meter-clock.kicad_pro` | The KiCad 10 project: schematic `meter-clock.kicad_sch`, board `meter-clock.kicad_pcb` |
| `kicad/meter-clock.kicad_sym` | The project's symbol library: the 7 symbols the schematic uses that are not from KiCad's own libraries |
| `kicad/meter-clock.pretty/` | The project's footprint library: all 14 footprints on the board, five of them copies of KiCad's (four with this board's hole or pad sizes; [`LICENSE.md`](LICENSE.md) says which) |
| `tools/make_molex_548190519_footprint.py` | Draws the USB connector's footprint from its drawing's dimensions and checks it |
| `tools/check_board.py` | Checks the board against the schematic and against what the design is meant to be, and the footprints copied from KiCad against KiCad's own |
| `tools/make_usb_print.py` | Draws the 1:1 print from the board file |
| [`case/laser-2-dial/`](case/laser-2-dial/) | The laser-cut case for two meters: two SVG cutting drawings and their SketchUp source (see "The case") |
| [`case/laser-3-dial/`](case/laser-3-dial/) | The laser-cut case for three meters: two SketchUp drawings |
| [`website/`](website/README.md) | The project website: the scripts and settings that build it from the documents in this repository. Its `README.md` says what each file is. The site is at <https://meterclock.cottageworker.com> |
| `.github/workflows/website.yml` | Builds the website on GitHub at every push and publishes it (publishing is a switch in the repository's settings, on since 2026-12-07) |
| [`LICENSE.md`](LICENSE.md) | The licence, and which parts are other people's |

The project opens in KiCad 10 as it is; nothing outside this repository is needed except KiCad and its own
libraries.

About the renders: the 3D models are KiCad's library models, lined up on each footprint's pads for the picture
only; no model file is in this repository. The USB connector shown is KiCad's model of another maker's mini-B
socket standing in for the Molex part: close, not exact. JP1 is shown as a right-angle header pointing off the
board. JP2 is shown without its shorting plug.

## The optional FTDI header

Three parts make up the option: the 6-pin header **JP1**, the capacitor **C3** (100n; it passes the adapter's DTR
pulse to RESET) and the two-pin jumper **JP2**. They are marked "not fitted" in the schematic and the parts list.

- **Left off, the board works the same.** The three parts' pads are then empty holes. The ATmega328P is programmed
  off the board, in a programmer.
- **Fitted, with JP2 open (no shorting plug on it):** the board is powered from USB and the FTDI adapter only
  talks: serial monitor, and loading a sketch if the chip has a bootloader. The adapter's 5 V pin goes nowhere.
- **Fitted, with JP2 closed (plug on):** the FTDI adapter's 5 V powers the board. **Never with the USB cable
  plugged in as well**: that ties two 5 V supplies together. Nothing on the board prevents it.
- **Loading a sketch over the header needs a bootloader in the ATmega328P** (the Arduino one). A chip programmed
  without one cannot be loaded this way; the serial monitor still works.

The header's pins are named on the silkscreen `GND CTS 5V RXI TXO DTR`, from the board's side of the cable: RXI is
the ATmega's receive pin (pin 2), TXO its transmit pin (pin 3). CTS is not connected. Under the jumper the
silkscreen reads `JP2 FTDI 5V  OPEN: OFF  CLOSED: FTDI POWERS BOARD`.

## Parts list

21 references: 18 fitted as standard and 3 optional.

| Ref | Value | Footprint | Note |
|---|---|---|---|
| U1 | ATmega328P, 28-pin DIP | DIL28-3 | in a socket |
| U2 | DS1307, 8-pin DIP | DIL08 | |
| Y1 | 16 MHz | HC49, standing, pins 4.83 mm apart | |
| Y2 | 32.768 kHz | 3 x 8 mm can, lying down, pins 2.54 mm apart | |
| C1, C2 | 20p | 2.5 mm lead spacing | for Y1 |
| C4, C5 | 100n | 2.5 mm lead spacing | AREF; across the supply |
| R1 | 10k | axial, 3.6 mm body (0204), pins 7.62 mm apart | RESET pull-up |
| R2 | 330 | the same | for D1 |
| R7, R10 | 2.2k | the same | I2C pull-ups |
| D1 | 3 mm LED, red | LED3MM | power |
| BAT1 | CR1220 holder | CR1220-THM | |
| JP3 | 2x5 pin header, 0.1 inch | PinHeader_2x05 | meters |
| S2 | side-pressed push button | TACTILE-PTH-SIDEEZ | UP |
| S3 | side-pressed push button | TACTILE-PTH-SIDEEZ | DOWN |
| J3 | USB mini-B receptacle, Molex 54819-0519 | drawn for this board | power only |
| *JP1* | 1x6 pin header, 0.1 inch | FTDI_DEVICE_SIDE | *optional*: FTDI |
| *C3* | 100n | 2.5 mm lead spacing | *optional*, with JP1 |
| *JP2* | 1x2 pin header, 0.1 inch, and a shorting plug | PinHeader_1x02 | *optional*, with JP1: FTDI 5 V |

## The layout

The numbers are in [`docs/CHECKS.txt`](docs/CHECKS.txt).

- **At the top edge, facing off the board:** the FTDI header at the left, the jumper JP2 beside it (3.8 mm from
  the header's last pin), then `UP` and `DOWN` (centres 30.1 and 40.3 mm from the left edge, 10.16 mm apart), then
  the USB connector (centre 53.34 mm from the left edge, its opening 2 mm past the edge). `DOWN` is 13.1 mm from
  the USB connector's centre. Taking a plug body 11 mm wide (a taken figure, no plug was measured), there are
  3.8 mm between the plug and the `DOWN` button's body and 6.0 mm to its cap.
- **The USB connector stands clear of the mounting hole beside it** (top right): its shell land ends 4.06 mm from
  the hole's edge, 2.66 mm from a 6 mm screw head and 2.16 mm from a 7 mm washer; an 11 mm plug body ends 1.66 mm
  from the screw head and 1.16 mm from the washer.
- **Round the four mounting holes** no pad and no track lies within 3.5 mm of a hole's centre, on either side,
  so a 7 mm washer or stand-off sits on bare board. Two things do come closer: the optional FTDI header, when it
  is fitted, and some printed text (both under "The first order").
- **Two copper layers, plated holes, no copper fill on either side.**
- **Nearly everything is on the bottom.** The top side carries two tracks and nothing else, both for the jumper:
  the FTDI header's 5 V pin to JP2 (15 mm) and JP2 on to the board's 5 V (31 mm), which ends in the board's one
  via (0.9 mm pad, 0.4 mm hole).
- **Ground is routed as tracks, 0.5 mm wide** (58 pieces). **5 V tracks are 0.5 mm wide**, with two exceptions:
  six pieces along the bottom edge, beside the 16 MHz crystal, run 0.635 mm from a ground track and are 0.3 mm;
  and the two top-side tracks, which carry only the FTDI adapter's supply, are 0.4 mm so that they pass between
  the lines of printed text. **Signal tracks are 0.2 mm** (8 mil).
- **Silkscreen:** every part has its reference and its value or type printed outside its body, checked on the
  renders with the parts fitted, with and without the optional ones. Text is 1.0 mm high, 0.9 mm for
  `BAT1 CR1220` and 0.8 mm in 14 places. All of it reads with the button and USB edge at the top. Nothing is
  printed on the back, and no text sits on a top-side track or on the via.
  `METER CLOCK rev6-a   cottageworker.com` runs along the bottom edge. `J3 USB mini-B` and `POWER ONLY` are
  below the connector, starting 2 mm in from its left side, because the board's one via is below its left corner.

## The case

Ken's laser-cut cases, drawn between 2013 and 2016 for the earlier meter clock boards. This board's four
mounting holes match the hole pattern drawn in every one of the case files (below), but **its fit in either
case has not been tried**: the buttons and the USB connector have to come out through the cut-out in the back
panel, which is 80 mm long and 27 mm deep in `2meterback.svg`.

The drawings are as they were drawn in 2013 to 2016 and are not final until a trial of each case has been cut.

| File | What it shows |
|---|---|
| `case/laser-2-dial/2meter.svg` | The 2-dial case as a cutting drawing (2013) |
| `case/laser-2-dial/2meterback.svg` | Its back panel, with the large cut-out, as a cutting drawing (2013) |
| `case/laser-2-dial/2meter.skp` | The SketchUp drawing the two SVG files were made from (2013): one set of parts, a front panel with two round meter openings, a back panel with the large cut-out, a long strip, the base plate and two side pieces |
| `case/laser-3-dial/6910.skp` | The 3-dial case, SketchUp (2016), the later of the two drawings: one complete set, a front panel with three round meter openings, a back panel with the large cut-out, a long strip, the base plate and two side pieces |
| `case/laser-3-dial/base-2.skp` | The earlier 3-dial drawing, SketchUp (2013): a front panel with three openings, two variants each of back panel, strip and base plate, and one side piece |

There is no SVG of the 3-dial case. No file states the sheet material or its thickness; the slots drawn for the
tabs in `2meter.svg` are 10 x 3 mm. The SVG pages are 290 mm (`2meter.svg`) and 295 mm (`2meterback.svg`) square.

The three SketchUp files are Ken's originals with one thing changed: a folder name inside a saved export path
was overwritten (three bytes in each file). The drawings themselves are untouched.

### The board's mounting holes against the drawings (2026-12-07)

**Measured on the board** (the board file and the unplated drill file): four holes of 3.20 mm, 2.54 and
63.50 mm from the left edge and 2.54 and 38.10 mm from the bottom edge. They are 60.96 mm apart one way and
35.56 mm the other (2.4 x 1.4 inches), on an outline of 68.56 x 40.31 mm.

**Measured in `2meter.svg`** (its paths are in millimetres): the plate of 65 x 115 mm, drawn three times,
carries the positions of four round holes 3.0 mm across, their centres 35.56 mm apart across the plate and
60.96 mm apart along it, the pattern centred on the plate. That is the board's pattern exactly. The back panel
in `2meterback.svg` is 60 x 115 mm with a notch 80.0 mm long and 26.98 mm deep, open to one long edge and
centred on the panel's length to within 0.08 mm.

**Those four holes are not drawn in `2meter.svg`.** In the file each of them is 24 points with no line from
one to the next (96 lone "move to" commands in the plate's path, the same in all three copies), so nothing is
stroked: drawn with Inkscape, the plate shows its outline, the two 3 mm holes at its ends and its six slots,
and no board holes. A laser cutting from this file as it is would not cut them. The file is as it was drawn in
2013 and has not been changed here; the SketchUp file is where the holes are real. It is one of the things the
trial cut of the case has to deal with.

**Read from the three SketchUp files** (by finding point coordinates in the files, not with SketchUp, so
with less certainty than the SVG): each holds exactly one rectangle of four 3.0 mm holes at 60.96 x 35.56 mm.
In `2meter.skp` it is centred on a plate of 115 x 65 mm; in `6910.skp` and `base-2.skp`, the 3-dial drawings,
on a plate of 165 x 65 mm.

**Inferred, not drawn anywhere:** that plate is the base, and the board stands on it on four M3 screws or
standoffs; the case's 3.0 mm holes are snug for M3 and the board's 3.2 mm holes are free. The board then has
about 12.2 and 12.5 mm of plate beyond its two long edges. If the back panel stands across the base's 115 mm
length, as its own length of 115 mm suggests, the whole 68.56 mm edge with the buttons and the USB socket
lies inside the 80 mm notch with 4.4 to 7.1 mm to spare at each end, whichever way round the board goes.

**Not determined:** which long edge of the base the back panel stands at, and so which way round the board
goes (there is no assembly drawing); how far the USB socket and the buttons sit behind the back panel, and
whether the 27 mm depth of the notch clears them at the standoff height used; the size of the cut-out in the
3-dial drawings.

## The USB connector's footprint

KiCad has no footprint for the Molex 54819-0519. It was drawn from the "recommended PCB layout" of Molex's sales
drawing **SD-54819-026, sheet 1**, by `tools/make_molex_548190519_footprint.py`. The drawing is Molex's and is not
in this repository; the script holds only its dimensions.

It was checked in two ways. By numbers: the script reads back the file it wrote with KiCad's own reader and
measures it, 52 dimensions, each beside the drawing's number and tolerance; all 52 agree, and twelve of them are
measured once more on the finished board. By eye: the footprint was plotted to scale over both views of the
drawing's layout, and every hole, slot and land sat on its drawn counterpart (those pictures contain the drawing
and are not kept here).

One thing the footprint does that the drawing does not show: the two shell lands are on both sides of the board,
because that is how a plated through-hole pad is made. On the part side each reaches 0.30 mm into the strip at
the board edge that the drawing keeps clear of copper under the shell. It is the shell's own copper (ground).

## The first order

### Ordered, 2026-12-07

The first order of this board was placed at OSH Park on 2026-12-07 by Ken Rother: **one set of three bare
boards of rev6-a, OSH Park order SmoXe6hw.**

- **What was ordered:** the board as it stands, from the order zip `kicad/meter-clock-rev-6-a-gerbers.zip`,
  SHA-256 `09403556fc5a77d184102a6db816aa145bda848c341a464f18073c5d41a53594`.
- **The service:** as decided, OSH Park's 2-layer service at 1.6 mm, which sells boards in threes. What was
  picked on OSH Park's site is not recorded here.
- **Before it:** the pre-order check passed with no failures and six warnings, and the decision was to order
  the board with no changes ("Decided", below).
- **The record:** [`kicad/FABRICATED.md`](kicad/FABRICATED.md) has the order's line, and
  [`kicad/order-2026-12-07-rev6-a/`](kicad/order-2026-12-07-rev6-a/NOTE.txt) holds the zip, the schematic and
  placement drawings that match it, the parts list and the check's report.
- **Where it stands:** the boards have not been received. Nothing is built and nothing is tested on hardware.

**From the order on, rev6-a is not changed.** The board file `kicad/meter-clock.kicad_pcb`, the schematic, the
Gerber files in `order/gerbers/` and the zip stay as they are, so that the files here are the boards that
come back. Any change to the design is a new revision with a new letter.

What is still open, under "Still to decide", changes nothing on the board. The rest of this section is what
was looked at and decided before the order.

### The board against OSH Park's limits

OSH Park's numbers are from its own pages, read on 2026-12-07; the page is named in each row. The 2-layer
service is 1.6 mm thick with 1 oz copper, purple mask and a gold (ENIG) finish
(<https://docs.oshpark.com/services/two-layer/>).

| What | On the board | OSH Park | |
|---|---|---|---|
| Track width | 0.2032 mm the narrowest (signals); supply tracks 0.3 to 0.5 mm | 6 mil (0.1524 mm) or more ([two-layer](https://docs.oshpark.com/services/two-layer/)) | ok |
| Gap between copper | 0.2 mm or more (the board's own rule, and KiCad's check passes it); 0.349 mm between neighbouring USB contact lands | 6 mil (0.1524 mm) or more (same page) | ok |
| Smallest hole | 0.40 mm (the one via) | 10 mil (0.254 mm) or more (same page) | ok |
| Copper ring round a plated hole | 0.20 mm at the five USB contacts; 0.25 mm or more everywhere else | 5 mil (0.127 mm) or more (same page) | ok, 0.073 mm to spare |
| Copper to the board edge | 0.40 mm (the two USB shell lands); the next nearest is 1.0 mm | 15 mil (0.381 mm) kept clear (same page) | ok, with 0.019 mm to spare |
| Plated slots | two, 0.70 x 1.90 mm, each inside a 1.7 x 2.7 mm land on both sides, 0.80 mm from the edge; given in the drill file | in the drill file; 20 mil (0.508 mm) wide or more; a plated slot needs copper under all of it ([slots](https://docs.oshpark.com/submitting-orders/slots/)) | ok |
| Hole size tolerance | Molex asks +/- 0.05 mm on the 0.70 mm contact holes | +/- 2.5 mil (0.0635 mm) at most, +/- 1 mil (0.0254 mm) typical ([drill specs](https://docs.oshpark.com/submitting-orders/drill-specs/)) | typical is inside what Molex asks; the worst case is 0.0135 mm outside it |
| Solder mask between pads | 0.349 mm at the USB contacts, the least on the board | 4 mil (0.1016 mm) or more ([two-layer](https://docs.oshpark.com/services/two-layer/)) | ok |
| Silkscreen lines | text lines 0.15 mm; part outlines 0.12 mm and wider (0.12 mm is KiCad's standard outline) | 5 mil (0.127 mm) recommended, 3 mil (0.0762 mm) for short lines and text (same page) | text ok; the 0.12 mm outlines are 0.007 mm under the recommended width and above the least |
| Silkscreen text height | 0.8 mm (14 texts), 0.9 mm (2), 1.0 mm (38) | no figure given on the pages read | not settled by a number |
| Board thickness | 1.6 mm in the file | 1.6 mm; the only other 2-layer thickness is 0.8 mm, on the 2 oz service ([services](https://docs.oshpark.com/services/)) | 1.6 mm for this order (see "Decided") |
| Board size | 68.56 x 40.31 mm (2.699 x 1.587 in) | 0.25 in or more a side, up to 16 x 22 in ([board outline](https://docs.oshpark.com/submitting-orders/board-outline/)) | ok |
| Price | 4.28 square inches | $5 a square inch for three boards, in threes only ([two-layer](https://docs.oshpark.com/services/two-layer/)) | about $21.42 for the three boards of this order |

Not given on the pages read: a tolerance for where the outline is cut, the least board between two holes (0.74 mm
here, at the USB contacts) and between a hole and the edge (0.61 mm at the two top mounting holes), and how a hole
is taken as unplated. The last matters for the four mounting holes only, and it shows in OSH Park's preview before
anything is paid ([`order/README.md`](order/README.md)).

**Settled by these numbers:** the 0.20 mm rings at the USB contacts, the shell lands 0.40 mm from the edge, the
two plated slots and the track, gap and hole sizes are all within what OSH Park publishes. **Not settled by
them:** whether a contact tail enters a 0.70 mm hole made at the small end of the tolerance (the first boards
will tell), and how small silkscreen text may be.

### The order files

They are in [`order/`](order/README.md): a Gerber zip in KiCad's own file names, not the KiCad board file,
because OSH Park's KiCad page says board files are processed with "currently Kicad 9.x" and this is a KiCad 10
file (<https://docs.oshpark.com/design-tools/kicad/>). The layers were drawn once from the zip itself and looked
at ([`order/look/`](order/look/)): the outline is closed and 68.56 x 40.31 mm; the two slots are in the plated
drill file with copper round them; the four mounting holes are in the unplated file with no copper near; every
silkscreen text is there and reads the right way round; nothing is mirrored. One thing to know from that look:
the pads of the two buttons are covered by solder mask on the part side and open on the solder side, as the
buttons' footprint draws them, so the buttons are soldered from below like every other part here.

### The pre-order check

No cottageworker.com board goes to a board house before `pcb-check` passes on the files that are sent
(`pcb-check` is not in this repository). Run on 2026-12-07 on the board and the zip, with `pcb-check` at its
commit `a59bad9`: **PASS, no failures, six warnings.**

- Copper, rebuilt from the Gerber and drill files and held against the schematic: 2 layers, 97 plated holes,
  96 pads, 32 nets, no shorts and no opens. A second, independent proof agrees (97 plated and 4 unplated
  holes), and of 10 faults planted in copies of the zip, 10 were noticed.
- Also passing: KiCad's rule checks of the schematic and the board, board and schematic compared, the zip fresh
  from the board, the netlist (21 of 21 net groups), the outline (closed), the drill files (97 plated, 4 not
  plated, in a file of their own), the parts list, the footprints, and one revision everywhere (6-A).

Earlier the same day the check said FAIL, and the cause was in the check: its first copper proof read each of
the two USB shell slots at one end instead of its middle, placed the whole drill file by them, and so looked
for every pin 0.6 mm off and reported USB pins 1 and 5 as joined to nothing. The check was corrected; the
board, the Gerbers and the zip are the same files as before. One failure had been the board's own and was
cured in the schematic: the clock chip's battery pin is fed by a coin cell whose symbol did not say it is a
power source. The symbol says so now; the board file is untouched.

The six warnings are accepted for this order: that follows from the decision of 2026-12-07 to order the board
as it stands ("Decided", below). Nothing on the board has been changed for any of them:

| Warning | What it is |
|---|---|
| 11 named nets reach one pin (A2, A3, BLUE, D12, D13, GRN, LED, POT, RED, SPKR, TEMP) | spare ATmega pins that carry a name and nothing else |
| the name line is 1.00 mm tall, stroke 0.15 mm | the check asks 1.2 mm for the board's name; it stays 1.0 mm for this order |
| the name line "runs under Y2" | it lies inside the clearance margin drawn round the 32 kHz crystal, 0.36 mm below the crystal's can, not under it |
| the reference and value of S2 and S3 (`S2`, `UP`, `S3`, `DOWN`) inside the buttons' outline | the box round each text reaches 0.13 mm into the drawn button body; the letters themselves are clear of it |
| BAT1, JP1, U1 and U2 have no body drawn | the battery holder, the FTDI header, the ATmega and the DS1307 have outlines on the silkscreen but none on the drawing layer the check reads |
| VCC tracks of 0.30 mm, and no plane | the 5 V supply has pieces 0.3 mm wide where it passes between pins; the whole board draws tens of milliamps |

### A real connector on the 1:1 print

[`docs/meter-clock-usb-1to1.pdf`](docs/meter-clock-usb-1to1.pdf) is the board at 1:1 from the part side, with
the USB connector's pads, pin 1 marked, and scale bars. Printed at 100 % and checked with a ruler, it takes a
real Molex 54819-0519: the five tails must fall on the five holes and the two shell tabs on the two slots. It is
the one check that would catch a mirror-image mistake in the footprint. Which end of the row is pin 1 was
established from the Molex drawing's recommended layout, with both of its views laid to scale over the
footprint, and by comparison with KiCad's own mini-B footprints: seen from the part side with the opening at
the top, 5 V is the right-hand contact and ground the left-hand one.

No connector has been laid on the print yet. The order did not wait for it (that too followed from "order as
it stands"), so the print, or the first bare board, is where a connector is tried before one is soldered.

### Decided

- **The board is ordered as it stands** (Ken, 2026-12-07). Asked "Order the meter clock board as it stands,
  with no changes?", the answer was "Yes, as is", and the order was placed the same day ("Ordered, 2026-12-07",
  above) with the board file and the order zip (SHA-256 beginning `09403556`) unchanged. What followed from
  that, for this order and not as a rule for a later revision:
  - **Thickness 1.6 mm**, as in the file. The connector's contact tails and shell legs are 1.8 mm long
    (tolerance 0.5 mm), so they come through by about 0.2 mm and can end inside the hole. With plated holes
    that still solders, but the joint cannot be seen standing proud.
  - **The name line stays** `METER CLOCK rev6-a   cottageworker.com`, 1.0 mm tall.
  - **No fuse** on the USB power.
  - **The printed text beside three mounting holes stays where it is.** A 6 mm screw head or a 7 mm washer on
    the part side would cover part of `JP1` and `FTDI` (top left hole; `JP1` starts 0.13 mm from the hole's
    edge), of `C4 100n` (top right) and of `16 MHz` (bottom right).
  - **JP1 stays where it is,** its body's end 2.54 mm from the top left hole's centre (see "Still to decide":
    the screws at the top left mounting hole).
  - **The labels under the USB connector stay.** `J3 USB mini-B` and `POWER ONLY` begin 2 mm in from the
    connector's left side, because the board's one via and a top-side track are in the way of moving them
    further left.
  - **The shell lands stay on both sides.** On the part side each reaches 0.30 mm into the strip at the board
    edge that Molex's drawing keeps clear of copper under the shell. It is the shell's own copper (ground).
  - **The pre-order check's six warnings are accepted** as listed above.
  - **The order did not wait for a connector to be laid on the 1:1 print.**
- **Three boards in this order** (Ken, 2026-12-07): one set of three at OSH Park, whose 2-layer service sells in
  threes. Nothing on the board changes with the count.
- **The FTDI header JP1 is fitted, right-angle** (Ken, 2026-12-08). Asked whether the optional header is fitted
  and which kind, the answer was "Fit, right-angle": a right-angle 6-pin header pointing off the board, as the
  renders show it. A choice of parts for building the board; the board itself is not changed. What follows from
  it is under "Still to decide", the screws at the top left mounting hole. C3 and JP2, the option's other two
  parts, were not part of the question; the schematic and the parts list still mark all three as not fitted as
  standard, and they stay so, because rev6-a is not changed.

### Still to decide

None of these changes the board, so none of them held up the order, and none of them needs a new revision.

1. **The screws at the top left mounting hole.** JP1 is to be fitted (decided 2026-12-08, above), and the end
   of the header's plastic body is 2.54 mm from the hole's centre. So at that hole a screw head on the part side
   must be no wider than 5.08 mm (a 6 mm head would meet the header by 0.46 mm), or the screw goes in from the
   solder side. Which screws, and from which side, is still open. What goes on the part side of the holes also
   decides whether the text beside three of them is covered.
2. **The case.** The board's four mounting holes match the hole pattern in every case drawing; what is not
   known is told under "The case" above. A trial cut of each case is still to be made, and the 2-dial cutting
   drawing does not cut the four board holes as it is.

## For the software to come

What the board gives a sketch (Arduino names in brackets):

| ATmega328P pin | Net | Goes to |
|---|---|---|
| 4 (D2) | BTN-UP | button `UP` to ground; needs the internal pull-up; pressed reads LOW |
| 5 (D3) | BTN-DN | button `DOWN` to ground; the same |
| 11 (D5), 12 (D6), 15 (D9) | METER1, METER2, METER3 | meter header JP3 pins 3, 5 and 7 (grounds on 4, 6 and 8; pin 1 is the square pad) |
| 27 (A4), 28 (A5) | SDA, SCL | DS1307 |
| 2 (D0), 3 (D1) | ARD-RXIN, ARD-TXOUT | FTDI header, when fitted |
| 1 | RESET | 10k pull-up; DTR through C3 when the FTDI option is fitted |
| 9, 10 | | 16 MHz crystal |

The other port pins are not connected to anything (eleven of them carry a name in the schematic and nothing
else). The buttons need debouncing in software. There is no reset button: a sketch must come up right after a
power-on, and the DS1307 keeps the time on its coin cell meanwhile. A chip programmed off the board has no way to
be given the time except the two buttons.

## How it was checked

Everything is in [`docs/CHECKS.txt`](docs/CHECKS.txt), with the commands to run it again:

- the USB connector's footprint against the drawing: 0 of 52 dimensions differ;
- the schematic's netlist against what the design is meant to be: the parts, RESET (ATmega pin 1, R1 and C3,
  nothing else), the jumper, the buttons, the USB pins; every net and its pins are listed;
- the board against the netlist: 91 pins, 0 differ;
- the five footprints copied from KiCad's libraries against KiCad's own: the differences are the intended ones
  and nothing else;
- KiCad's rule check of the board, with board and schematic compared: 0 errors, 0 unconnected, 0 differences;
  20 warnings where part outlines cross their own pads;
- KiCad's rule check of the schematic: no errors; 27 warnings, each kind explained;
- the silkscreen on renders with the parts fitted;
- the files for a board house, drawn from the zip itself and looked at, and run through the pre-order check:
  no failures, six warnings (see "The first order").

None of this is a test on hardware.

## Licence

The board design, the case drawings and the documents are Ken Rother's, under CC BY 4.0; the scripts in
`tools/` and the website's files in `website/` are under the MIT licence.
Some symbols and footprints inside the design are other people's library parts (SparkFun's, Adafruit's and
KiCad's) and keep their terms.
[`LICENSE.md`](LICENSE.md) names each one.
