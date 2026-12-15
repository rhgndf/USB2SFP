#!/usr/bin/env python3
"""Printable SFP module shells for the USB2SFP adapter boards.

Only fills the SFP cage so the PCB sits at the right height and does not move; nothing
outside the cage is covered, so the USB connector stays clear.

Run:  uvx --from cadquery python sfp_shell.py     (writes ./out/*.step, *.stl, *.svg)

Frame: X = insertion axis, 0 at the PCB mating edge, + towards the USB connector.
       Y = across the module, 0 on the centreline.
       Z = up, 0 at the bottom face of the module (INF-8074 datum).
Dimensions lettered A..AG are from INF-8074i Rev 1.0, Table 1.
"""
from pathlib import Path
import cadquery as cq

# ---- INF-8074 ----------------------------------------------------------------
D_WIDTH = 13.4        # D  width, rear (used for the whole in-cage body)
C_HEIGHT = 8.5        # C  height, rear
N_PCB_Z = 2.25        # N  bottom of module to PCB
P_PCB_T = 1.0         # P  PCB thickness
R_SKIRT = 0.7         # R  max width of rear skirt
S_REAR = 45.0         # S  latch shoulder to rear of housing
T_OPEN = 34.6         # T  latch shoulder to bottom opening
U_PCB = 41.8          # U  latch shoulder to end of PCB
V_STOP = 2.5          # V  latch shoulder to positive stop
L_CHAMFER = 1.1       # L  chamfer on bottom of housing
Z_BOSS = 0.45         # Z  latch boss height
AF_BOSS = 2.6         # AF latch boss width
AB_BOSS = 1.3         # AB latch boss length (2.6 max; short so it clears the nut pocket)

X_LATCH = U_PCB                    # 41.8
X_STOP = U_PCB + V_STOP            # 44.3  cage front / positive stop
X_REAR = U_PCB - S_REAR            # -3.2
X_OPEN = U_PCB - T_OPEN            # 7.2   bottom is open behind this

# ---- print / fit parameters ---------------------------------------------------
ROOF = 1.2
FIT = 0.2             # clearance around the PCB outline, per side
SCREW_D = 2.3         # M2 clearance
HEAD_D, HEAD_H = 4.2, 2.0   # M2 cap-head counterbore -> M2 x 6 reaches the nut
NUT_AF, NUT_H = 4.15, 1.6   # M2 hex nut pocket (4.0 AF + print clearance)
BOSS_D = 4.4
LIP_T, LIP_H = 1.0, 1.0   # stop lip at the cage mouth: thickness in X, overhang above the cage
Z_PCB_TOP = N_PCB_Z + P_PCB_T

# ---- boards --------------------------------------------------------------------
# wall: in-cage side wall; screw_x: H1/H2; lip_side: stop lip overhang at the sides
# conn: connector body (x0, x1, half width, height above PCB) when part of it is in the cage
# pins: area of through-hole pins under the PCB (x0, half width, depth of the relief)
BOARDS = {
    "sfp2usbB": dict(
        wall=1.2, screw_x=(12.0, 38.0), lip_side=1.0, conn=None, pins=None,
        outline=[(0, -4.6), (7.3, -4.6), (8, -5.3), (45.3, -5.3), (48, -8.6), (66.7, -8.6),
                 (66.7, 8.6), (48, 8.6), (45.3, 5.3), (8, 5.3), (7.3, 4.6), (0, 4.6)]),
    "sfp2typec": dict(
        wall=0.8, screw_x=(12.0, 24.15), lip_side=0.3,
        conn=(40.48, 50.34, 4.82, 3.22), pins=(41.4, 5.0, 0.8),
        outline=[(0, -4.6), (7.3, -4.6), (8.4, -5.7), (48.8, -5.7), (49.3, -5.2), (49.3, 5.2),
                 (48.8, 5.7), (8.4, 5.7), (7.3, 4.6), (0, 4.6)]),
}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def pcb(cfg):
    b = cq.Workplane("XY").polyline(cfg["outline"]).close().extrude(P_PCB_T).translate((0, 0, N_PCB_Z))
    for x in cfg["screw_x"]:
        b = b.cut(cq.Workplane("XY").circle(1.1).extrude(P_PCB_T).translate((x, 0, N_PCB_Z)))
    if cfg["conn"]:
        x0, x1, hw, h = cfg["conn"]
        b = b.union(box(x0, x1, -hw, hw, Z_PCB_TOP, Z_PCB_TOP + h))
    if cfg["pins"]:   # solder side of the through-hole pins
        x0, hw, depth = cfg["pins"]
        b = b.union(box(x0 + 0.3, X_STOP, -hw + 0.2, hw - 0.2, N_PCB_Z - depth + 0.2, N_PCB_Z))
    return b


def bottom(cfg):
    body = box(X_OPEN, X_STOP, -D_WIDTH / 2, D_WIDTH / 2, 0, N_PCB_Z)
    body = body.faces("<X").edges("<Z").chamfer(L_CHAMFER)
    # latch detent: triangle, flat (shoulder) facing the front, both faces eased so the
    # module can be pulled out by hand because there is no release actuator
    tri = (cq.Workplane("XY").polyline([(X_LATCH, -AF_BOSS / 2), (X_LATCH, AF_BOSS / 2),
                                         (X_LATCH - AB_BOSS, 0)]).close()
           .extrude(-Z_BOSS).faces("<Z").chamfer(Z_BOSS * 0.6))
    body = body.union(tri)
    for x in cfg["screw_x"]:
        body = body.cut(cq.Workplane("XY").circle(SCREW_D / 2).extrude(N_PCB_Z).translate((x, 0, 0)))
        body = body.cut(cq.Workplane("XY").polygon(6, NUT_AF / 0.866025).extrude(NUT_H).translate((x, 0, 0)))
    if cfg["pins"]:
        x0, hw, depth = cfg["pins"]
        body = body.cut(box(x0, X_STOP + 1, -hw, hw, N_PCB_Z - depth, N_PCB_Z + 1))
    return body


def top(cfg):
    inner = D_WIDTH / 2 - cfg["wall"]
    side = cfg["lip_side"]
    ceil = C_HEIGHT - ROOF
    s = box(X_REAR, X_STOP, -D_WIDTH / 2, D_WIDTH / 2, N_PCB_Z, C_HEIGHT)
    s = s.faces(">Z").edges("<X").chamfer(0.6)
    s = s.cut(box(X_REAR - 1, X_STOP + 1, -inner, inner, N_PCB_Z - 1, ceil))
    # rear: thin skirts either side of the host connector, full height, bottom open
    s = s.cut(box(X_REAR - 1, X_OPEN, -(D_WIDTH / 2 - R_SKIRT), D_WIDTH / 2 - R_SKIRT, N_PCB_Z - 1, ceil))
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (D_WIDTH / 2 - R_SKIRT), sy * D_WIDTH / 2))
        sk = box(X_REAR, X_OPEN, y0, y1, 0, N_PCB_Z)
        s = s.union(sk.faces("<X").edges("<Z").chamfer(R_SKIRT * 0.9))
    # positive stop: a lip over the top and sides that butts against the cage mouth
    lip = box(X_STOP, X_STOP + LIP_T, -D_WIDTH / 2 - side, D_WIDTH / 2 + side, N_PCB_Z, C_HEIGHT + LIP_H)
    s = s.union(lip.cut(box(X_STOP - 1, X_STOP + LIP_T + 1, -inner, inner, N_PCB_Z - 1, ceil)))
    # pad under the roof that keeps the connector end of the PCB down
    if cfg["conn"]:
        x0, _, hw, h = cfg["conn"]
        s = s.union(box(x0 + 0.5, X_STOP + LIP_T, -hw, hw, Z_PCB_TOP + h + 0.15, ceil + 0.1))
    # screw bosses clamp the PCB; counterbore for the screw head
    for x in cfg["screw_x"]:
        s = s.union(cq.Workplane("XY").circle(BOSS_D / 2).extrude(ceil - Z_PCB_TOP + 0.1).translate((x, 0, Z_PCB_TOP)))
        s = s.cut(cq.Workplane("XY").circle(SCREW_D / 2).extrude(C_HEIGHT).translate((x, 0, 0)))
        s = s.cut(cq.Workplane("XY").circle(HEAD_D / 2).extrude(HEAD_H + 1).translate((x, 0, C_HEIGHT - HEAD_H)))
    return s


def build(name, cfg, out):
    b, t, board = bottom(cfg), top(cfg), pcb(cfg)
    assert t.intersect(b).val().Volume() < 1e-3, f"{name}: top/bottom interfere"
    for part_name, part in (("top", t), ("bottom", b)):
        vol = part.intersect(board).val().Volume()
        assert vol < 1e-3, f"{name}: {part_name}/pcb interfere ({vol:.3f} mm3)"
        assert part.solids().size() == 1, f"{name}: {part_name} is not one piece"
    bb = t.union(b).val().BoundingBox()
    print(f"{name}: shell {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.2f} mm, no interference")
    cq.exporters.export(t, str(out / f"{name}_shell_top.step"))
    cq.exporters.export(b, str(out / f"{name}_shell_bottom.step"))
    # STLs in print orientation: top roof-down, bottom inner-face-down
    cq.exporters.export(t.rotate((0, 0, 0), (1, 0, 0), 180), str(out / f"{name}_shell_top.stl"), tolerance=0.02)
    cq.exporters.export(b.rotate((0, 0, 0), (1, 0, 0), 180), str(out / f"{name}_shell_bottom.stl"), tolerance=0.02)
    asm = cq.Assembly()
    asm.add(b, name="bottom", color=cq.Color(0.2, 0.2, 0.2))
    asm.add(board, name="pcb", color=cq.Color(0.1, 0.5, 0.2))
    asm.add(t, name="top", color=cq.Color(0.8, 0.8, 0.8))
    asm.save(str(out / f"{name}_shell_assembly.step"))
    cq.exporters.export(t.union(b).union(board), str(out / f"{name}_shell_assembly.svg"),
                        opt=dict(projectionDir=(1, -1, 0.7), width=900, height=500, showAxes=False))


def main():
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    for name, cfg in BOARDS.items():
        build(name, cfg, out)


if __name__ == "__main__":
    main()
