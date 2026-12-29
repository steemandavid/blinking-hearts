# Blinking Hearts

Heart-shaped PCB pins (44 x 43 mm) that show a heartbeat when another heart of the family is close by.
CH572D radio chip, CR2032, one button. The front is a cut gem made of white print, bare tin and red mask,
with one red LED inside a silver heart, "David" above it and "Elke" below.

![front](docs/front.png) ![back](docs/back.png)

**Status: rev 1, checked by software only (ERC, DRC, schematic parity, logic test). Never built or measured yet.**

How it was designed together with Claude Code: [blog post](https://www.steeman.be/posts/designing-a-circuit-board-with-claude-code/).

## Use
| Action | Result |
|---|---|
| Insert battery | one heartbeat, heart is on |
| Someone arrives | full heartbeat for 3 minutes, then one beat per 30 s while they stay near |
| Tap the button | one heartbeat (battery is OK) + one short flash per heart nearby |
| Hold 2 s | off (3 flashes) / on (heartbeat) |

## How it saves power
Hearts can only meet if one transmits while the other listens, and listening costs about as much as sending.
Sending less often forces longer listening, so the two are balanced: a 0.15 ms beacon every 0.3 s and one
0.35 s listening window per 90 s. The listener answers at once, so both hearts start beating together.
`tools/power_model.py`: about 66 uA on average, 4 months always on or 10 months at 10 h/day (blinking excluded);
hearts find each other in 30 s on average, 70 s in 95 % of cases. Estimates, to be measured.
Everything is tunable in `firmware/config.h` (range, timing, family number).

## Order at JLCPCB
1. Upload `hardware/fab/gerbers.zip`. 2 layers, **1.6 mm** (the antenna is made for it), **red**, 5 pcs, **HASL with lead**:
   JLCPCB lists no lead-free finish for red 1.6 mm boards with Economic assembly (checked 2026-12-29). See "Lacquer the front" below.
   Mark on PCB: choose **2D Barcode (Serial Number)**, then **Number only** and **Specify Position**. The number replaces the
   white 10 x 2 mm block on the **back**. JLCPCB stopped printing order numbers in May 2026; this serial number is the
   replacement (you choose prefix and start value). Add as PCB remark: "Print the number only at the white 10x2 mm block on
   the TOP silkscreen side. Do not print anything on the bottom side." Without this option the block simply stays white.
2. PCB Assembly: Economic, **top side** (that is the back of the pin), 5 pcs.
3. Upload `hardware/fab/bom.csv` and `hardware/fab/cpl.csv`.
4. In the placement preview check: U1 dot at the top right corner,
   BT1 bevelled corner at the bottom left (+ side).

Parts with a loading fee: U1, Y1, BT1. D1 is deliberately not in the files: you solder it.

## Solder the LED
Order **MHT150URCT, LCSC C2764893** at LCSC (upload `hardware/fab/bom-lcsc.csv` there: LEDs and pogo pins, with spares): red, 450-900 mcd at 20 mA,
130 degrees. Here it runs at only about 3 mA. Any other **red** 1206 LED works too (blue, white and most green ones need more voltage than a CR2032 gives). It goes on the front, in the
centre. **Cathode towards the small white bar**, on the right when you look at the front.
On the MHT150URCT the arrow on the **underside** points to the cathode. Do not go by the mark on top: in the datasheet it
seems to sit on the anode side. If in doubt, check with a multimeter in diode mode.
The silver heart is bare metal connected to battery minus: keep solder from the left (+) pad away from it.
Remove the battery first.

The batteries (plain CR2032, no solder tabs) are best bought locally; LCSC international does not list them.

### Lacquer the front
The bare metal on the front contains lead. After soldering the LED **and** flashing, cover all silver parts (facets, heart and the four
dots) with clear lacquer, and wash your hands after handling unlacquered boards. Keep lacquer off the battery contacts and the button on
the back. The programming dots no longer make contact afterwards: scrape them clean to flash again.

## Family number
Hearts only react to hearts with the same number. Before building, create `firmware/family.h` with your own random one:
`#define FAMILY_ID 0x1A2B3C4Du` (any 8 hex digits). Without that file the example number from `config.h` is used.

## Flash
JLCPCB delivers the boards without firmware: do this once for every pin. The four silver dots on the corners of the centre
facet are the programming pads (1.3 mm), meant for the flashing holder below.
Positions in mm from the centre of the board, **looking at the front** (x to the right, y down):

| Pad | Place on the front | x | y | Connect to |
|---|---|---|---|---|
| G | top left | -6.2 | -4.2 | USB black |
| D- | top right | 6.2 | -4.2 | USB white |
| D+ | bottom left | -4.2 | 7.4 | USB green |
| 3V | bottom right | 4.2 | 7.4 | nothing (only for a 3.3 V supply without battery) |

### Flashing holder
![holder](docs/flash-holder.png)

- **Print** `case/flash-holder-plate.stl` and `case/flash-holder-base.stl` as exported: PETG or PLA, 0.4 mm nozzle, 0.2 mm layers,
  3 walls, no supports, one colour. Pins too loose or too tight: change `barrel_hole` in `case/flash-holder.scad`.
- **Pins:** PG1000-01-010P (LCSC C49451494, sold per 5): 3 needed, the 3V position is optional. Push them in from **below** until the flange stops, tips up, and
  check that they spring freely. The tips stand about 1 mm above the floor of the heart.
- **Wires:** solder the USB wires to the pin tails; the names are engraved underneath. Leave 3V unconnected. Then fix the
  flanges with a little hot glue or superglue, away from the tips, and check for shorts.
- **Close:** lead the cable through the slot, secure it with a cable tie through the two holes, and drop the plate into the base.
- **Use:** put the pin in with the front down and press until both hooks click over the edge. Release: pull the two tabs outwards.

1. **Never connect the red 5 V wire** (insulate it): the coin cell powers the chip, USB only carries the data.
2. Click the pin into the holder (no battery yet), plug in the USB cable, then hold the button while inserting the battery: the chip starts its
   USB boot loader. Check with `lsusb | grep -i 55e0`. Nothing found? Use a fresh cell, or hold the button, insert the battery and only then
   plug in the USB cable: the PC pulls the button signal down a little (calculated: about 2 V instead of 2.7 V).
3. `cd firmware && make flash` (once before: `make deps`, `libusb-1.0-0-dev`, `libudev-dev` and the udev rules in
   `firmware/ch32fun/minichlink/99-minichlink.rules`), or load the `blinking-heart.bin` that `make` builds with WCHISPTool on Windows.

The 3V dot stays exposed: metal touching it and the silver heart or another silver facet shorts the battery. The
lacquer on the front (see "Lacquer the front") prevents that.

## Parts check (2026-12-27)
Every part was compared with its datasheet, and every footprint with the maker's drawing. Nothing on the board had to change.

| Part | Checked | Result |
|---|---|---|
| U1 CH572D | supply 2.0 to 3.6 V, pinout, QFN20 3 x 3 mm, 0.4 mm pitch | fits a CR2032; V5 tied to VDD33 as the datasheet allows; pin 4 left open |
| Y1 32 MHz | 12 pF, 40 ohm, pads 1/3 crystal, 2/4 ground | no external capacitors; built-in ones set to 18 pF (`XTAL_CAP`) |
| C1 to C3 | 100 nF 16 V, 2x 10 uF 6.3 V | more than the 2.2 uF + 100 nF asked for |
| R1, SW1 | 5.1k as in WCH's own circuit, contact between pads 1 and 4 | fine; least margin while USB is connected, see Flash step 2 |
| R2, D1 | 1.7 to 2.3 V LED at 330 ohm | about 2 to 4 mA, dimmer on an empty battery |
| BT1 | pads 26/32 mm, + on the bevelled side | fits; no protection against a battery put in upside down |
| Pogo pins | barrel 1.5, flange 2.0, tip 0.9 mm | fit the 1.3 mm pads |

## First-board checks
1. Before inserting a battery: no short between the 3V and G dots on the front.
2. Two hearts next to each other: both beat within about 90 s. If not, check the radio reply timing (`REPLY_US`).
3. Current through the battery: about 1 uA when off, about 66 uA average when on.
4. Set `RSSI_ARRIVE` / `TX_POWER` to the distance you like, wearing the pins.

## Files
- `hardware/` `design.py` (parts, nets, outline), `gem.py` (gem facets), `build_sch.py`, `build_pcb.py` (layout, names, heart), `export_fab.py`. The KiCad files are
  generated: re-running the scripts overwrites manual edits.
  The 3D models of the parts are not included; without them only the KiCad renders miss some parts.
- `firmware/` main program, `logic.h` (behaviour), `make test`
- `case/` flashing holder (`flash-holder*`), and a back cover (`back-cover*`): glue a brooch pin to the cover and press the button
  through its hole with a paper clip.
- `tools/` power model, footprint import, outline export

## License
[MIT](LICENSE), except for third-party material: the antenna geometry and radio reference come from openwch/ch570 (Apache-2.0),
and several part footprints were imported from the LCSC/EasyEDA library.
Firmware library: cnlohr/ch32fun (MIT).
