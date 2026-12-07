# Meter clock

A clock that shows the time on analog panel meters. This repository holds its controller board: the schematic and
the board layout as a KiCad 10 project, with the documents made from them, and the drawings of the laser-cut
cases. Software for it is still to come.

**Status, 2026-12-07: a design on paper.** The board has not been built, nothing has been tested on hardware, and
no files for a board house have been made. Several choices are still open; they are listed under
"Open before a first order".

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
| [`docs/CHECKS.txt`](docs/CHECKS.txt) | What was checked, how, and every number |
| [`images/`](images/) | Renders with the parts fitted: top, at an angle, at an angle with the optional parts on, and the back |
| `kicad/meter-clock.kicad_pro` | The KiCad 10 project: schematic `meter-clock.kicad_sch`, board `meter-clock.kicad_pcb` |
| `kicad/meter-clock.kicad_sym` | The project's symbol library: the 7 symbols the schematic uses that are not from KiCad's own libraries |
| `kicad/meter-clock.pretty/` | The project's footprint library: all 14 footprints on the board, five of them copies of KiCad's (four with this board's hole or pad sizes; [`LICENSE.md`](LICENSE.md) says which) |
| `tools/make_molex_548190519_footprint.py` | Draws the USB connector's footprint from its drawing's dimensions and checks it |
| `tools/check_board.py` | Checks the board against the schematic and against what the design is meant to be, and the footprints copied from KiCad against KiCad's own |
| [`case/laser-2-dial/`](case/laser-2-dial/) | The laser-cut case for two meters: two SVG cutting drawings and their SketchUp source (see "The case") |
| [`case/laser-3-dial/`](case/laser-3-dial/) | The laser-cut case for three meters: two SketchUp drawings |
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
  is fitted, and some printed text (both under "Open before a first order").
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

Ken's laser-cut cases, drawn between 2013 and 2016 for the earlier meter clock boards. This board keeps the same
outline width and the same four mounting holes, but **its fit in either case has not been tried**: the buttons
and the USB connector have to come out through the cut-out in the back panel, which is about 80 mm long and
27 mm deep in `2meterback.svg`.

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

## Open before a first order

1. **Board thickness.** The drawing gives the USB connector's contact tails and shell legs as 1.8 mm long
   (tolerance 0.5 mm). On a 1.6 mm board, which is what the board file says now, the tails come through by about
   0.2 mm at the nominal length and can end inside the hole. With plated holes that still solders, but the joint
   cannot be seen standing proud. On a 1.2 mm or 1.0 mm board they come through 0.6 or 0.8 mm; the board is small
   (69 x 40 mm) and stays stiff, but the side-pressed buttons and the USB plug lever on it more.
2. **The copper rings at the five USB contacts are 0.20 mm** (Molex's own land: 1.1 mm round a 0.7 mm hole). The
   lands cannot simply be widened: neighbours in a row are only 0.5 mm apart.
3. **Hole tolerance.** Molex asks +/- 0.05 mm on the 0.70 mm holes; a board house's tolerance is usually wider.
   Whether a tail still enters a hole at the small end cannot be told from the drawing; fitting a connector to a
   first board would tell.
4. **The shell lands on the part side** (above).
5. **Which header JP1 is:** right-angle pointing off the board, as rendered, or straight.
6. **No fuse** on the USB power.
7. **The case.** The existing meter clock case (the drawings in `case/`) is expected to take this board, because
   the cut-out in its back panel for the buttons and connectors, about 80 mm, is wider than the board's
   connector edge, 68.56 mm. This has not been tried, and the mounting holes have not been compared with the
   drawings.
8. **Which end of the USB contact row is pin 1.** It decides which contact is 5 V and which is ground. It was
   established in two ways: from the Molex drawing's recommended layout, with both of its views laid to scale
   over the footprint, and by comparison with KiCad's own mini-B footprints, which have pin 1 (VBUS) at the same
   end. Seen from the part side with the opening at the top, VBUS is the right-hand contact and ground the
   left-hand one. No other check here would catch a mirror-image mistake, so it should be proved with a real
   connector or a 1:1 print of the layout before a first order.
9. **The optional FTDI header and the top left mounting hole.** With JP1 fitted, the end of the header's plastic
   body is 2.54 mm from the hole's centre: a screw head wider than 5.08 mm on the part side meets it (a 6 mm head
   by 0.46 mm). Without the header there is nothing there.
10. **Printed text beside three mounting holes.** A 6 mm screw head or a 7 mm washer on the part side would cover
    part of `JP1` and `FTDI` (top left hole; `JP1` starts 0.13 mm from the hole's edge), of `C4 100n` (top right)
    and of `16 MHz` (bottom right). Whether they move depends on what goes on the holes on that side.

Held against one board house's published limits as an example (JLCPCB's capabilities page for a 2-layer board,
read on 2026-12-07):

| What | On the board | JLCPCB | |
|---|---|---|---|
| Copper ring round a plated hole | 0.20 mm at the five USB contacts; 0.25 mm or more everywhere else, the via included | 0.25 mm or more recommended, 0.18 mm the least | close |
| Board between two holes | 0.74 mm at the USB contacts, the least on the board | 0.45 mm | ok |
| Plated slot | 0.7 x 1.9 mm, two (shell legs) | 0.5 mm wide or more, length at least twice the width | ok |
| Hole and slot size tolerance | Molex asks +/- 0.05 mm on 0.70 mm | +0.13 / -0.08 mm | wider than Molex asks |
| Copper to the board edge | 0.40 mm (shell lands); next 1.0 mm | 0.2 mm | ok |
| Track and gap | tracks 0.2 mm and wider; gaps 0.2 mm or more | 0.10 / 0.10 mm | ok |
| Board thickness | 1.6 mm in the file | 0.4 to 2.0 mm in steps, 1.0 and 1.2 among them | see 1 |

Limits for silkscreen text and for vias were not looked up; the smallest text is 0.8 mm high with a 0.15 mm line,
and the one via has a 0.4 mm hole in a 0.9 mm pad.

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
- KiCad's rule check of the schematic: 28 reports, each kind explained;
- the silkscreen on renders with the parts fitted.

None of this is a test on hardware.

## Licence

The board design, the case drawings and the documents are Ken Rother's, under CC BY 4.0; the two scripts are
under the MIT licence.
Some symbols and footprints inside the design are other people's library parts (SparkFun's, Adafruit's and
KiCad's) and keep their terms.
[`LICENSE.md`](LICENSE.md) names each one.
