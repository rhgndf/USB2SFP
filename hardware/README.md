# USB2SFP hardware

Passive adapter that plugs into an SFP cage and brings the FPGA GTX pair out as a USB 3 SuperSpeed port.
KiCad 10 project: `USB2SFP.kicad_pro`.

One 4-layer, 1.0 mm board takes either USB connector. Fit one connector and its four coupling caps:

| Option | Fit | Leave empty | USB connector | LCSC |
|---|---|---|---|---|
| Micro-B, top side, all SMT | J4, C11-C14 | J2, C1-C4 | XUBF-0830-0506, USB 3.0 Micro-B | C18202148 |
| Type-B, bottom side, hand-soldered | J2, C1-C4 | J4, C11-C14 | HC-USB3.0-L1845-BF, USB 3.0 Type-B, THT | C7501849 |

Everything else (C5, R1, R2, D1, JP1, JP2) is on top and common to both. Each cap of one option shares its SFP-side pad with the matching cap of the other, so the unused SuperSpeed branch ends at an empty 0402 pad instead of a stub. Never fit both sets of caps.

## Signals

| SFP pin | USB pin | Via |
|---|---|---|
| TD+ / TD- (18 / 19) | SSTX | 100 nF. Micro-B: straight. Type-B: inverted (TD+ = SSTX-) |
| RD+ / RD- (13 / 12) | SSRX | 330 nF. Micro-B: inverted (RD+ = SSRX-), set GTX `RXPOLARITY = 1`. Type-B: straight, `RXPOLARITY = 0` |
| TxFault (2) / TxDisable (3) | D+ / D- | Solder jumpers, open by default. These are plain FPGA I/O, not GTX |
| VeeT / VeeR, MOD-DEF(0), LOS | GND | Module present, signal OK |
| VccT / VccR, MOD-DEF(1/2), Rate Select | not connected | VBUS is not tied to the SFP 3.3 V rail |

VBUS only feeds a test point and an LED. The USB shield goes to GND through 1 MOhm || 4.7 nF.

Check the host board before closing JP1/JP2: whatever it has on TxFault and TxDisable ends up on D+ and D-. The SFP MSA requires a 4.7-10 kOhm pull-up on TxFault on the host, so with JP1 closed D+ is always pulled up. The host may then see a device attached as soon as the cable is in, and the FPGA cannot do a soft disconnect. A pull-up on TxDisable lands on D- the same way, and the two together hold the bus in SE1, so USB 2.0 will not enumerate. Series resistors or level shifters on either line are in the D+/D- path too.

## Fabrication notes

- Order 1.0 mm thickness, ENIG or hard gold, with a 0.3 mm x 45 deg bevel on the SFP edge (INF-8074 Fig. 2).
- The SuperSpeed pairs are 0.29 mm wide with 0.2 mm gap on F.Cu over an In1.Cu ground plane. Check this against your fab's 4-layer 1.0 mm stack-up for 90 ohm differential before ordering.
- The polarity differs per connector so that no pair crosses. USB 3 receivers correct inversion during link training, so the host does not care.
- The Micro-B branch runs on F.Cu only. The Type-B branch drops through one via per line and runs 5 mm (TX) / 13 mm (RX) on B.Cu to the through-hole pins.
- The pads of the two cap positions overlap on purpose. C1-C4 use `C_0402_AltPosition`, a 0402 without courtyard or silkscreen, so DRC stays clean.
- DRC: no errors, 8 cosmetic warnings (connector silkscreen at the board edge and near pads, one library mismatch on TP1).
- No Micro-B 3D model is included (none available from EasyEDA).

## JLCPCB assembly

Every fitted part has an `LCSC` field, read by [kicad-jlcpcb-tools](https://github.com/bouni/kicad-jlcpcb-tools) (PCB Editor: Tools > External Plugins > JLCPCB Tools > Generate).

| Refs | Part | LCSC | JLCPCB type |
|---|---|---|---|
| C1, C2, C11, C12 | 100 nF 16 V X7R 0402, CL05B104KO5NNNC | C1525 | Basic |
| C3, C4, C13, C14 | 330 nF 10 V X5R 0402, CC0402KRX5R6BB334 | C107013 | Extended |
| C5 | 4.7 nF 50 V X7R 0402, 0402B472K500NT | C1538 | Basic |
| R1 | 1 k 1 % 0402, 0402WGF1001TCE | C11702 | Basic |
| R2 | 1 M 1 % 0402, 0402WGF1004TCE | C26083 | Basic |
| D1 | Red LED 0603, KT-0603R | C2286 | Basic |
| J4 | XUBF-0830-0506 | C18202148 | Extended |
| J2 | HC-USB3.0-L1845-BF | C7501849 | Extended |

The default build is the Micro-B option: J2 and C1-C4 are marked DNP, so the generated BOM and CPL contain only top-side SMT parts. For a Type-B build, clear DNP on J2 and C1-C4 and set it on J4 and C11-C14. J1, H1, H2, JP1, JP2 and TP1 have no part and are excluded from BOM and CPL.

Check the J4 orientation in JLCPCB's placement preview before ordering; no rotation correction has been verified for it.

## Libraries

`USB2SFP.kicad_sym`, `USB2SFP.pretty/`, `USB2SFP.3dshapes/`: SFP module edge fingers, both USB connectors (imported with easyeda2kicad, pin-checked against the datasheets), the board outline and the alternate-position 0402.

## Shell

See [mechanical/README.md](mechanical/README.md).
