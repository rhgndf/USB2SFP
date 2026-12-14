# USB2SFP

Passive adapter that plugs into an SFP cage and brings an FPGA GTX pair out as a USB 3 SuperSpeed port.
KiCad 10 projects: `sfp2usbB/` (Micro-B or Type-B, below) and `sfp2typec/` (USB-C, in progress). Shared symbols, footprints and 3D models: `lib/`. Shell: [mechanical/README.md](mechanical/README.md).

## Builds

One board takes either connector. Fit one connector and its four coupling caps, never both sets of caps:

| Build | Fit | Connector | GTX `RXPOLARITY` |
|---|---|---|---|
| Micro-B (default) | J4, C11-C14, all SMT on top | XUBF-0830-0506 (C18202148) | 1 |
| Type-B | J2 hand-soldered on the bottom, C1-C4 | HC-USB3.0-L1845-BF (C7501849) | 0 |

## Signals

- SFP TD+/TD- (18/19) go to SSTX through 100 nF, RD+/RD- (13/12) to SSRX through 330 nF. Pair polarity differs per build so no pair crosses: the host corrects TX, `RXPOLARITY` corrects RX.
- TxFault (2) and TxDisable (3) go to D+ and D- through solder jumpers JP1/JP2, open by default; on the FPGA these are plain I/O. Check the host board before closing them: the SFP MSA requires a 4.7-10 kOhm pull-up on TxFault, which holds D+ high, and a pull-up on TxDisable as well keeps USB 2.0 from working.
- MOD-DEF(0) and LOS are grounded (module present, signal OK). VccT/VccR are not connected; VBUS only feeds TP1 and D1.

## Ordering

- 4 layers, 1.0 mm, ENIG or hard gold, 0.3 mm x 45 deg bevel on the SFP edge.
- The SuperSpeed pairs are 0.29 mm wide with 0.2 mm gap on F.Cu over In1.Cu. Check them against the fab's stack-up for 90 ohm differential.
- Every fitted part has an `LCSC` field for [kicad-jlcpcb-tools](https://github.com/bouni/kicad-jlcpcb-tools). J2 and C1-C4 are set DNP for the default build; for Type-B, move DNP to J4 and C11-C14.
- Check J4's orientation in JLCPCB's placement preview; its rotation has not been verified.
