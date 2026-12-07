# Licence

The meter clock board and its cases are Ken Rother's work, except for the library parts listed under "Not Ken's"
below.

| What | Licence |
|---|---|
| The board design (the schematic and the board in `kicad/`) and the documents (this repository's README, the files in `docs/`, the renders in `images/`) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| The case drawings in `case/` (Ken's own drawings, 2013 to 2016) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| The scripts in `tools/`, and the files in `website/` and `.github/` that build the project website | [MIT](LICENSES/MIT.txt) |

To credit the design or a document under CC BY 4.0: "Meter clock by Ken Rother, cottageworker.com", with a link to
this repository.

## Not Ken's

The schematic and the board use library parts made by others: SparkFun, Adafruit and the KiCad project. Each is
inside the design files, and a copy of each is in the project's two libraries (`kicad/meter-clock.kicad_sym` and
`kicad/meter-clock.pretty/`), except KiCad's symbols, which are inside the schematic only. They keep their makers'
terms.

### SparkFun and Adafruit (Eagle library parts, converted to KiCad's format)

In the footprints the printed texts (reference, value, pin names) were replaced and the path of a 3D model was
added; their pads were not changed.

| From | Symbols (in `meter-clock.kicad_sym`) | Footprints (in `meter-clock.pretty/`) | Terms |
|---|---|---|---|
| SparkFun's Eagle libraries (`SparkFun-DigitalIC`, `-Connectors`, `-LED`, `-Electromechanical`) | `ATMEGA328P_PDIP`, `FTDI_DEVICE`, `LED3MM`, `SWITCH-MOMENTARY-2SIDE_EZ` | `DIL28-3`, `FTDI_DEVICE_SIDE`, `LED3MM`, `TACTILE-PTH-SIDEEZ` | Creative Commons Attribution-ShareAlike 4.0 |
| Adafruit's Eagle library (`adafruit`) | `C-US025-024X044`, `DS1307`, `CR1220THM` | `C025-024X044`, `DIL08`, `CR1220-THM` | Public domain |

Where those terms are stated, as read on 2026-12-07:

- **SparkFun:** the readme of its Eagle libraries, <https://github.com/sparkfun/SparkFun-Eagle-Libraries>, says the
  library is released under the "Creative Commons ShareAlike 4.0 International license", which is CC BY-SA 4.0.
  The copies used here carried the older notice "CC v3.0 Share-Alike".
- **Adafruit:** the front page of its library, <https://github.com/adafruit/Adafruit-Eagle-Library>, says:
  "Its released into the Public Domain - that means you can do whatever you want." That sentence is what is
  relied on here; the repository has no separate licence file. Adafruit also asks there, as a wish and not a
  condition, that the author's contact be kept in a part's description.

### KiCad (the libraries that come with KiCad 10.0.6)

Terms: CC BY-SA 4.0, with the KiCad libraries' exception that lets a design use the parts without the design
itself coming under that licence; <https://www.kicad.org/libraries/license/>, as read on 2026-12-07. The footprint
files copied into `meter-clock.pretty/`, changed or not, stay under CC BY-SA 4.0.

Symbols, inside the schematic, as they come in KiCad's libraries:

| KiCad symbol | Used for |
|---|---|
| `Device:R_US` | R1, R2, R7, R10 |
| `Device:Crystal_Small` | Y1, Y2 |
| `Connector_Generic:Conn_02x05_Odd_Even` | JP3 |
| `Connector:USB_B_Mini` | J3 |
| `Jumper:Jumper_2_Open` | JP2 |
| `power:GND`, `power:VCC` | the ground and 5 V symbols |

Footprints, as copies in `meter-clock.pretty/`. Four were changed to fit the holes this board already had; each
changed copy has a name that shows the change, and says what was changed in its own description.
`tools/check_board.py` reads each copy beside KiCad's own and prints every difference
([`docs/CHECKS.txt`](docs/CHECKS.txt)).

| Copy in `meter-clock.pretty/` | KiCad's footprint | Changed | Used for |
|---|---|---|---|
| `PinHeader_1x02_P2.54mm_Vertical` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | nothing | JP2 |
| `R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal_Drill0.81mm` | `Resistor_THT:R_Axial_DIN0204_L3.6mm_D1.6mm_P7.62mm_Horizontal` | holes 0.8128 mm in place of 0.7 mm | R1, R2, R7, R10 |
| `Crystal_HC49-4H_Vertical_P4.83mm` | `Crystal:Crystal_HC49-4H_Vertical` | pads 4.826 mm apart in place of 4.88 mm; holes 0.8128 mm in place of 0.8 mm | Y1 |
| `Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal_P2.54mm` | `Crystal:Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal` | pads 2.54 mm apart in place of 1.9 mm; pads 1.3208 mm with 0.8128 mm holes in place of 1.0 mm with 0.5 mm; the numbers of the two pads changed over; the two drawn leads redrawn to the new pads | Y2 |
| `PinHeader_2x05_P2.54mm_Vertical_Pad1.52mm` | `Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical` | pads 1.524 mm in place of 1.7 mm; holes 1.016 mm in place of 1.0 mm | JP3 |

On the board each of these also carries this board's own printed reference and value.

## Also

- **The USB connector's footprint** (`USB_Mini-B_Molex_54819-0519_Horizontal`) was drawn for this board from the
  dimensions on Molex's sales drawing SD-54819-026. The footprint is part of this design; the drawing is Molex's
  and is not in this repository.
- **The mounting hole** (`Hole_3.2mm`) is a plain drilled hole and part of this design.
- **3D models.** The board file names KiCad's 3D models by path, for the renders only. No model file is in this
  repository.
