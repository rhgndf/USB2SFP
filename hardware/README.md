# USB2SFP hardware

Passive adapters that plug into an SFP cage and bring the FPGA GTX pair out as a USB 3 SuperSpeed port.
KiCad 10 project: `USB2SFP.kicad_pro`.

`USB2SFP.kicad_pcb` holds two independent 4-layer, 1.0 mm boards:

| Board | Refs | USB connector | LCSC |
|---|---|---|---|
| USB2SFP-B (top) | J1, J2, C1-C5, R1-R2, D1, JP1-JP2, H1-H2 | HC-USB3.0-L1845-BF, USB 3.0 Type-B, THT | C7501849 |
| USB2SFP-uB (bottom) | J3, J4, C11-C15, R11-R12, D2, JP11-JP12, H3-H4 | XUBF-0830-0506, USB 3.0 Micro-B, SMD | C18202148 |

## Signals

| SFP pin | USB pin | Via |
|---|---|---|
| TD+ / TD- (18 / 19) | SSTX+ / SSTX- | 100 nF |
| RD+ / RD- (13 / 12) | SSRX- / SSRX+ | 330 nF, polarity swapped on purpose: set GTX `RXPOLARITY = 1` |
| TxFault (2) / TxDisable (3) | D+ / D- | Solder jumpers, open by default. These are plain FPGA I/O, not GTX |
| VeeT / VeeR, MOD-DEF(0), LOS | GND | Module present, signal OK |
| VccT / VccR, MOD-DEF(1/2), Rate Select | not connected | VBUS is not tied to the SFP 3.3 V rail |

VBUS only feeds a test point and an LED. The USB shield goes to GND through 1 MOhm || 4.7 nF.

## Fabrication notes

- Order 1.0 mm thickness, ENIG or hard gold, with a 0.3 mm x 45 deg bevel on the SFP edge (INF-8074 Fig. 2).
- The SuperSpeed pairs are 0.29 mm wide with 0.2 mm gap on F.Cu over an In1.Cu ground plane. Check this against your fab's 4-layer 1.0 mm stack-up for 90 ohm differential before ordering.
- DRC reports one "missing connection" between the GND nets of the two boards. That is expected because they are separate boards in one file. Split or panelise them for ordering.
- No Micro-B 3D model is included (none available from EasyEDA).

## Libraries

`USB2SFP.kicad_sym`, `USB2SFP.pretty/`, `USB2SFP.3dshapes/`: SFP module edge fingers, both USB connectors (imported with easyeda2kicad, pin-checked against the datasheets) and the board outlines.

## Shell

See [mechanical/README.md](mechanical/README.md).
