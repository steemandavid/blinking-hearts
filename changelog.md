# Blinking Hearts: changelog

## 2026-12-29: Order check
- ERC, DRC and parity still 0; the files in `fab/` matched a fresh export. All 8 assembled parts in stock at JLCPCB.
- Finish changed from lead-free HASL to **HASL with lead**: JLCPCB lists no other finish for red 1.6 mm boards with Economic assembly.
  The front gets clear lacquer after soldering and flashing. Only the finish label in the board and gerber job file changed.
- Hand assembly on a hot plate considered: saves only about $11 to 20 for 5 pins, so JLCPCB assembles them.
- JLCPCB X-rays QFN parts automatically and may charge for it (estimated up to about $8 for 5 pins).
- New `fab/bom-lcsc.csv`, written by `export_fab.py`: 10 LEDs and 10 pogo pins to order at LCSC (minimums are 10 and 5).
- JLCPCB order form checked on screenshots: all 8 BOM lines matched (parts EUR 4.00), and U1 pin 1, the BT1 + side and Y1 pin 1
  are placed correctly. No rotation fixes needed in `cpl.csv`. This closes the placement check in the 2026-12-27 to-do list.
- Not seen yet: the final quote (X-ray cost, serial number together with assembly). The order itself is not confirmed here.
- Next: order at JLCPCB and LCSC, buy CR2032 cells, print the flashing holder. On arrival: LED, flash, lacquer, and test two pins first.

## 2026-12-27: Rev 1 designed, ready to order

Goal: heart-shaped PCB pins for the family that blink a heartbeat when another one is near, built cheaply with JLCPCB assembly.
Status at the end: files ready, **nothing ordered, built or measured**.

### 1. Decisions
| Topic | Choice |
|---|---|
| Sensing | 2.4 GHz radio (CH572D), not IR; tuned for low power |
| Battery | CR2032 in a plain holder (adults/teens only) |
| Behaviour | blink on arrival, then calm down |
| Quantity | 5 |
| Front | cut gem no. 3 "Side light": red mask, white print, bare tin (from 10 designs, then 6 gem variants) |
| Centre | "David", silver heart outline around the LED, "Elke" |
| LED | MHT150URCT, LCSC C2764893, 1206, hand-soldered on the front |

### 2. Hardware
- Scripts in `hardware/` generate the KiCad 10 files. `gem.py` (facets) is new; the reverse-mount LED, its slot and the ECG line are gone.
- D1 sits on B.Cu at (0,1), LED_A comes from R2 (330R).
- J1 moved to the front: four 1.3 mm pads as "prongs" on the corners of the centre facet, for a pogo holder. This removed the hops: lanes under the chip are simpler and the front is cleaner.
- White 10 x 2 mm block on the back (F.SilkS) marks the JLCPCB serial number position.
- `export_fab.py` now refuses to export when ERC or DRC reports anything. `HAND` in `design.py` keeps D1 out of `bom.csv` and `cpl.csv`; `bom-complete.csv` lists everything.

### 3. Firmware, case, tools
- `firmware/`: compiles (4780 B flash, 1888 B RAM). Beacon every 0.3 s, 0.35 s listening window per 90 s.
- `case/`: printable back cover, and a two-part flashing holder: board face down on pogo pins, held by two spring hooks.
  Pin positions compared with the pads in the board file; no collision with board or LED in CAD.
- `tools/`: power model, footprint import, outline export, front proposals.

### 4. Checks
ERC 0, DRC 0, unconnected 0, schematic parity 0 on the final board. Firmware logic test passed. All assembled parts were in stock on this date.

- Parts review: all datasheets and footprints checked again (table in the README). Board unchanged. Firmware now sets the crystal's built-in
  capacitors to 18 pF (`XTAL_CAP`), the chip default is 16 pF. Not checked: JLCPCB's part rotation, look at pin 1 and + in their preview.

### 5. Gotchas
- JLCPCB stopped printing order numbers in May 2026 and says not to add `JLCJLCJLCJLC`. Use 2D Barcode (Serial Number), Number only, Specify Position.
- MHT150URCT: the arrow underneath points to the cathode; the mark on top seems to be on the anode side.
- The silver heart is ground: no solder bridge from the LED's + pad.
- pcbnew: add a footprint to the board before calling `Flip()`, the other order crashed Python.
- A failed `build_pcb.py` leaves an empty board file; fix the error and run it again.
- The 3V programming pad is on the outside: lacquer the dots after flashing.
- LCSC has no P75 pogo pins; the holder is made for PG1000-01-010P (barrel 1.5, flange 2.0, tip 0.9, 7.2 mm free length).
- CR2032 cells: LCSC international has no product page for the cells found on its Chinese site, so buy them locally.
- No protection against a battery put in upside down; it can damage the chip.
- Boot loader does not start with USB connected: hold the button, insert the battery, then plug in USB (the PC pulls D+ down, about 2 V calculated).
- Pin 4 of the CH572D is "NC, reserved" in the datasheet but `VDDK` in WCH's schematic: leave it open, never ground it.

### 6. To do
- Print and assemble the flashing holder (`case/flash-holder.scad`, two STL files, pogo pins C49451494); fit only checked in CAD.
- Order the boards (check the cost of the serial number option and whether it combines with assembly) and, at LCSC, the LEDs and pogo pins; buy CR2032 cells locally.
- Check pin 1 of U1 and the + of BT1 in JLCPCB's placement preview when ordering.
- Start with two pins and test them together before finishing the rest.
- Solder D1 and flash every pin (the PC still needs `libusb-1.0-0-dev` and the minichlink udev rules).
- Measure current, range and reply timing (see "First-board checks" in the README).

### 7. Published
- Public repo: https://github.com/steemandavid/blinking-hearts, MIT license (third-party parts named in the README).
- `FAMILY_ID` moved to `firmware/family.h`, which is not in git; the repo has an example number. **Keep that file: every heart in the family needs the same number.**
- Also kept out of git: built `.bin`/`.hex` files, `ch32fun/` and the 3D part models in `hardware/lib/3d/`.
- Commits use the GitHub noreply address (set for this repo only).

### 8. Blog post
https://www.steeman.be/posts/designing-a-circuit-board-with-claude-code/ (also in Dutch). Update it with photos and measurements once the first pins work.
