# USB2SFP

Passive adapter that plugs into an SFP cage and brings an FPGA GTX pair out as a USB 3 SuperSpeed port.
KiCad 10 projects: `sfp2usbB/` (Micro-B or Type-B, below) and `sfp2typec/` (USB-C, [below](#usb-c-board-sfp2typec)). Shared symbols, footprints and 3D models: `lib/`. Shell: [mechanical/README.md](mechanical/README.md).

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

## USB-C board (`sfp2typec`)

- U1 (CH9441P, C54300797) reads CC1/CC2 and switches the SuperSpeed pairs, so the plug works either way up. J2 is HYCW351-USBC24-115B (C42400263).
- P/N is assigned so no pair crosses, which makes the RX polarity depend on the plug orientation. The FPGA must detect it in link training, as USB 3 requires, or set `RXPOLARITY` to 0 when CC1 is active and 1 when CC2 is. The far end corrects TX.
- Device by default: R3/R4 (5.1k) pull CC1/CC2 down. For a host, leave R3/R4 off, fit R5/R6 with 36k (C43676) and supply 5 V on VBUS yourself; the board has no 5 V source.
- 49.3 x 11.4 mm. Everything but the last 6 mm is inside the cage; that part of the connector is what you pull on.
- D1 (VBUS LED), TP1, JP1 and JP2 end up inside the shell, so use them before closing it.
