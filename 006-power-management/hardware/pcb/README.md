# A1 • optional power daughterboard

Prototype for review. Start with the breadboard and validate your actual
parts. Print [board-A1.pdf](board-A1.pdf) at 100% and measure the scale bar.
The Pico, breakouts, battery holder and momentary button mount separately.
The button is external so its position is free for the case designer.

## Fit and orientation

- With the legend upright, J1 (+ then −), J2 (normally open button) and
  J3 (SYS, G, 3V3, 15, 14) are along the top. SYS means VSYS (39).
  G means GND (38). 3V3 is pin 36. GP15 and GP14 are pins 20 and 19.
  Use separate ground and power wiring for the sensor and OLED per 005.
- J4 at the bottom is a momentary HOLD-to-ground test connection only.
  Do not park a shunt there. Remove cells and USB before assembly or changes.
- Use 2.54 mm headers with 0.64 mm square posts. JP1 is two columns of three.
  Use two independent 2.54 mm shunts. Each connects the middle pin to an
  outer pin **in the same column**. Move both together, never sideways.
- With JP1 in **005** (top pair of rows), J2 return and D1 anode connect
  through the top link. Fit only J1, J2, J3, JP1 and D1. Wire just SYS
  and G to the Pico. Hold SW1 for the whole reading.
- In **006** (bottom pair of rows) J2 return goes to KEY and R12 output
  goes to D1 anode. This implements the Rev D schematic. Populate all
  parts, use all five J3 contacts and install the 006 monitor. Never
  leave the old direct wire in place. Test without the Pico first.
- Use compact axial resistors (7.62 mm pitch, 0.9 mm holes). Check
  pulse rating and body length of R12. D1 has 12.7 mm pitch and 1.25 mm
  holes, band right. C1 and C2 have 2.54 mm pitch. Use a small C1
  (up to 5 mm diameter), positive left. Transistor pads are E-B-C left
  to right on 2.54 mm centers. Check the actual part before forming leads.
  Insulate crossings or choose a compatible pinout.
- Allow space for connector housings, cables and insulated standoffs.
  The four 3.2 mm holes are unplated. Keep metal hardware off traces.

## Fabrication review

The editable KiCad PCB has embedded through-hole footprints. The matching
electrical drawing is hardware/schematic.pdf plus JP1 as documented above.
No linked KiCad schematic or automatic part-body collision check is included.
Check placement and fit before ordering. Run KiCad 10 from this folder:

```sh
kicad-cli pcb drc --exit-code-violations -o check.txt thermometer.kicad_pcb
kicad-cli pcb export gerbers -o plots/ -l F.Cu,B.Cu,F.Silkscreen,F.Mask,B.Mask,Edge.Cuts thermometer.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th -o plots/ thermometer.kicad_pcb
```

See quote.txt for the requested stackup and finish. The Gerber ZIP contains
six plots and two drill files. Review both drill sets and the outline in
the fabricator preview. This two-layer board requires plated holes.
Repeat the load, cutoff and boot checks on the assembled prototype.
