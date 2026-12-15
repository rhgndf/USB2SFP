# Printable SFP shells

`sfp_shell.py` (CadQuery) generates a two-part shell for each board. It fills the SFP cage around
the PCB, so the board sits at the right height and does not shake. It covers nothing outside the
cage, so the USB connector stays clear. Outputs are in `out/`, where `<board>` is `sfp2usbB` or `sfp2typec`:

| File | Use |
|---|---|
| `<board>_shell_top.stl`, `<board>_shell_bottom.stl` | Print these (already in print orientation) |
| `<board>_shell_top.step`, `<board>_shell_bottom.step` | Editable CAD |
| `<board>_shell_assembly.step`, `.svg` | Shell + PCB outline, for checking fit |

Regenerate: `uvx --from cadquery python sfp_shell.py`

## Assembly

Per module: 2 x M2 x 6 cap-head screws, 2 x M2 hex nuts.

1. Press the nuts into the hex pockets on the outside of the bottom plate.
2. Lay the PCB on the bottom plate, bottom side (pins 1-10) down.
3. Put the top shell on. Its two bosses clamp the PCB around H1/H2.
4. Screw through the top shell and PCB into the nuts. The heads sit flush in the counterbores.

## Dimensions (INF-8074i Table 1)

- In-cage body: 13.4 mm wide (D), 8.5 mm high (C), PCB 2.25 mm above the bottom (N).
- Housing rear 3.2 mm behind the PCB edge (S - U); bottom open for the last 7.2 mm of PCB (U - T), with 0.7 mm side skirts (R).
- Positive stop 44.3 mm from the PCB edge (U + V): a 1 mm lip on the top and sides of the top shell butts against the cage mouth. It is the only part outside the cage.
- Latch boss on the bottom, shoulder 41.8 mm from the PCB edge (U), 0.45 mm high (Z).

## Things to know

- Not printed or test-fitted yet. `FIT`, `NUT_AF` and `SCREW_D` at the top of the script are the knobs to tune for your printer.
- There is no latch release. The boss is shortened to 1.3 mm and eased on both faces so the module can be pulled out by hand; set `Z_BOSS` lower if it grips too hard. On `sfp2typec` you pull on the USB-C connector, which sticks out 6 mm from the cage.
- The same easy release means a tight USB cable can pull the module out with it. Hold the module when unplugging.
- `sfp2usbB`, one adapter per row of ports: outside the cage the PCB widens to 17.2 mm, more than an SFP cage is wide (about 14 mm), so two adapters cannot sit in adjacent ports of a ganged cage, whatever `LIP_H` is. The stop lip (15.4 mm wide, 1 mm taller than the cage opening) is the smaller limit; set `lip_side` lower if it fouls an ordinary module in the next port. `sfp2typec` is 14.0 mm wide at most, so it should fit next to another module.
- `sfp2usbB`: the Type-B connector is on the bottom of the PCB. It starts about 4 mm in front of the cage mouth and reaches well below the cage floor, so that space must be clear of the host board, and in a stacked cage it blocks the port below. Use the Micro-B build there.
- The plastic shell gives no EMI shielding and does not ground to the cage.
- Minimum wall is 0.7 mm (rear skirts; the `sfp2typec` side walls are 0.8 mm) and the nut seats on 0.65 mm of plastic; use a 0.4 mm nozzle, 0.1-0.15 mm layers, and do not over-tighten.
