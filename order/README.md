# Order files: meter clock rev6-a

**Ordered on 2026-12-07 at OSH Park: one set of three bare boards.** The boards have not been received.
Nothing is built and nothing is tested on hardware. These are the files the order was made from, made on
2026-12-07 for a first order of the 2-layer board at OSH Park.

**Decided, 2026-12-07 (Ken): the board is ordered as it stands, "Yes, as is".** The order was placed the same day,
by Ken Rother, from the zip named below, unchanged; as decided, at 1.6 mm on the 2-layer service, one set of three
boards. What was picked on OSH Park's site is not recorded here, and neither is the order number yet.

**From the order on, rev6-a is not changed.** The board file, the schematic, the files in `gerbers/` and the zip
stay as they are; a change to the design is a new revision with a new letter. The record of the order is in
[`../kicad/order-2026-12-07-rev6-a/`](../kicad/order-2026-12-07-rev6-a/NOTE.txt) (the zip, the drawings that
match it, the parts list and the check's report) and in [`../kicad/FABRICATED.md`](../kicad/FABRICATED.md).

The pre-order check (`pcb-check` at its commit `a59bad9`, run 2026-12-07 on the board file and this zip) says
PASS: no failures, six warnings. The warnings are: 11 named nets that reach one pin; the name line 1.00 mm
tall; the name line inside the margin round Y2; the reference and value of S2 and S3 inside the buttons'
outline; BAT1, JP1, U1 and U2 with no body drawn; VCC tracks of 0.30 mm with no plane. They are accepted for
this order with the decision above. What each one is, what the decision settles and what is still open (none
of it a change to the board) is in the main [README](../README.md) under "The first order".

## What is here

| File | What it is |
|---|---|
| [`../kicad/meter-clock-rev-6-a-gerbers.zip`](../kicad/meter-clock-rev-6-a-gerbers.zip) | **The file the order was made from.** It lies beside the board file because the pre-order check only takes a zip there |
| `gerbers/` | The same ten files, unpacked, to look at: byte for byte what is in the zip |
| [`look/`](look/) | Pictures drawn from the zip's own files, not from the board file: `top.png` (top copper, silkscreen, holes), `bottom.png` (bottom copper seen through the board), `mask-top.png`, `mask-bottom.png`, `holes.png` (plated holes blue, unplated magenta) |

| In the zip | Layer |
|---|---|
| `meter-clock-F_Cu.gbr`, `meter-clock-B_Cu.gbr` | top and bottom copper |
| `meter-clock-F_Mask.gbr`, `meter-clock-B_Mask.gbr` | top and bottom solder mask |
| `meter-clock-F_Silkscreen.gbr`, `meter-clock-B_Silkscreen.gbr` | top and bottom silkscreen (the bottom one is empty: nothing is printed on the back) |
| `meter-clock-Edge_Cuts.gbr` | the board outline, 68.56 x 40.31 mm |
| `meter-clock-PTH.drl` | the 97 plated holes, the two slots for the USB shell among them |
| `meter-clock-NPTH.drl` | the 4 mounting holes, 3.2 mm, not plated |
| `meter-clock-job.gbrjob` | KiCad's list of the files above |

SHA-256 of the zip: `09403556fc5a77d184102a6db816aa145bda848c341a464f18073c5d41a53594`

## How they were made

With KiCad 10.0.6's command line, from `kicad/meter-clock.kicad_pcb` as it is in this repository's first commit
(the board file has not changed since):

    cd kicad
    kicad-cli pcb export gerbers --no-protel-ext \
        -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts -o ../order/gerbers/ meter-clock.kicad_pcb
    kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-zeros-format decimal \
        --excellon-oval-format alternate -u mm --excellon-separate-th -o ../order/gerbers/ meter-clock.kicad_pcb
    cd ../order/gerbers
    zip -X ../../kicad/meter-clock-rev-6-a-gerbers.zip meter-clock-F_Cu.gbr meter-clock-B_Cu.gbr \
        meter-clock-F_Mask.gbr meter-clock-B_Mask.gbr meter-clock-F_Silkscreen.gbr meter-clock-B_Silkscreen.gbr \
        meter-clock-Edge_Cuts.gbr meter-clock-PTH.drl meter-clock-NPTH.drl meter-clock-job.gbrjob

Every export writes the time into each file, so a second run gives files that differ in those lines and in
nothing else.

## Why these choices (OSH Park's pages, read on 2026-12-07)

- **A Gerber zip, not the KiCad board file.** OSH Park takes a `.kicad_pcb` directly, but its KiCad page says
  the file is processed with "currently Kicad 9.x" (<https://docs.oshpark.com/design-tools/kicad/>). This board
  is a KiCad 10 file. Gerbers are the same for every reader, and they are the files the pre-order check has
  looked at, so what was checked is what is sent.
- **KiCad's own file names.** The same page says KiCad's output file names are detected automatically, so
  nothing is renamed. OSH Park's naming page (<https://docs.oshpark.com/troubleshooting/naming-pattern/>) gives
  another set it knows (`.GTL`, `.GBL`, `.GTS`, `.GBS`, `.GTO`, `.GBO`, `.GKO`, `.XLN`); if the upload page
  ever fails to recognise a layer, renaming the files to that set is the cure.
- **Extended X2 format on, aperture macros on:** as
  <https://docs.oshpark.com/design-tools/kicad/generating-kicad-gerbers/> asks.
- **"Alternate drill mode" for the slots** (`--excellon-oval-format alternate`): the same page says it must be
  on, or slots are not detected. The two plated slots, 0.70 x 1.90 mm, are in `meter-clock-PTH.drl` as two
  `G85` lines. OSH Park's slot page (<https://docs.oshpark.com/submitting-orders/slots/>) asks for slots in the
  drill file, 0.508 mm (20 mil) wide or more, and copper under the whole of a plated slot: each slot here lies
  in a 1.7 x 2.7 mm land on both sides.
- **Plated and unplated holes in two files.** This is KiCad's standard output. OSH Park's pages do not say how
  a hole is taken as unplated, and one page
  (<https://docs.oshpark.com/troubleshooting/drill-issues/>) says that with more than one drill file in a zip
  one may be misread. **So look at the preview** (below). If the four mounting holes were plated after all it
  would do no harm: there is no copper round them.

## At OSH Park: what to look at in the preview before paying

This list was written before the order. Whether each point was looked at in OSH Park's preview when the order
was placed is not recorded here. The same five points can be checked on the bare boards when they come.

OSH Park shows each layer after the upload. Check there:

1. the board is 68.56 x 40.31 mm (2.699 x 1.587 inches);
2. the four 3.2 mm mounting holes in the corners are there (they come from the second drill file);
3. the two slots of the USB shell are there, near the top edge on the right, as slots and not as round holes;
4. top and bottom copper, both masks and the top silkscreen are each on their own layer, and the text reads
   the right way round on the top view;
5. the service is the 2-layer one at 1.6 mm.

OSH Park sells this service in threes. This order is one set of three boards (decided and ordered 2026-12-07).
