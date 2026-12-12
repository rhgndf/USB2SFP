#!/usr/bin/env python3
"""Printable SFP module shell for the USB2SFP adapter boards.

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
WALL = 1.2            # in-cage side wall
ROOF = 1.2
FIT = 0.2             # clearance around the PCB outline, per side
SCREW_X = (12.0, 38.0)  # H1/H2 on the PCB
SCREW_D = 2.3         # M2 clearance
HEAD_D, HEAD_H = 4.2, 2.0   # M2 cap-head counterbore -> M2 x 6 reaches the nut
NUT_AF, NUT_H = 4.15, 1.6   # M2 hex nut pocket (4.0 AF + print clearance)
BOSS_D = 4.4
HEAD_HALF_W = 8.6     # PCB half width in the connector area
HEAD_WALL = 1.4
PCB_NECK_HALF = 5.3   # PCB half width inside the cage
Z_PCB_TOP = N_PCB_Z + P_PCB_T

VARIANTS = {
    # x_end: PCB end; roof_end: where the top cover stops (connector starts);
    # window: through-cutout in the bottom plate for THT pins (x0, x1, half-width)
    "typeB": dict(x_end=66.7, roof_end=47.9, window=(48.6, 57.9, 7.8)),
    "microB": dict(x_end=58.2, roof_end=52.9, window=None),
}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def pcb(v):
    x_end = VARIANTS[v]["x_end"]
    pts = [(0, -4.6), (7.3, -4.6), (8, -5.3), (45.3, -5.3), (48, -8.6), (x_end, -8.6),
           (x_end, 8.6), (48, 8.6), (45.3, 5.3), (8, 5.3), (7.3, 4.6), (0, 4.6)]
    b = cq.Workplane("XY").polyline(pts).close().extrude(P_PCB_T).translate((0, 0, N_PCB_Z))
    for x in SCREW_X:
        b = b.cut(cq.Workplane("XY").circle(1.1).extrude(P_PCB_T).translate((x, 0, N_PCB_Z)))
    return b


def bottom(v):
    p = VARIANTS[v]
    hw = HEAD_HALF_W + FIT + HEAD_WALL
    body = box(X_OPEN, X_STOP, -D_WIDTH / 2, D_WIDTH / 2, 0, N_PCB_Z)
    body = body.faces("<X").edges("<Z").chamfer(L_CHAMFER)
    body = body.union(box(X_STOP, p["x_end"], -hw, hw, 0, N_PCB_Z))
    # latch detent: triangle, flat (shoulder) facing the front, both faces eased so the
    # module can be pulled out by hand because there is no release actuator
    tri = (cq.Workplane("XY").polyline([(X_LATCH, -AF_BOSS / 2), (X_LATCH, AF_BOSS / 2),
                                         (X_LATCH - AB_BOSS, 0)]).close()
           .extrude(-Z_BOSS).faces("<Z").chamfer(Z_BOSS * 0.6))
    body = body.union(tri)
    for x in SCREW_X:
        body = body.cut(cq.Workplane("XY").circle(SCREW_D / 2).extrude(N_PCB_Z).translate((x, 0, 0)))
        body = body.cut(cq.Workplane("XY").polygon(6, NUT_AF / 0.866025).extrude(NUT_H).translate((x, 0, 0)))
    if p["window"]:
        x0, x1, h = p["window"]
        body = body.cut(box(x0, x1, -h, h, -1, N_PCB_Z + 1))
    return body


def top(v):
    p = VARIANTS[v]
    hw = HEAD_HALF_W + FIT + HEAD_WALL
    inner = D_WIDTH / 2 - WALL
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
    # head (outside the cage): frame around the wide part of the PCB + partial cover
    h = box(X_STOP, p["x_end"], -hw, hw, N_PCB_Z, C_HEIGHT)
    h = h.cut(box(X_STOP + 0.8, p["x_end"] + 1, -(HEAD_HALF_W + FIT), HEAD_HALF_W + FIT, N_PCB_Z - 1, ceil))
    h = h.cut(box(X_STOP - 1, X_STOP + 1, -inner, inner, N_PCB_Z - 1, ceil))
    h = h.cut(box(p["roof_end"], p["x_end"] + 1, -(HEAD_HALF_W + FIT), HEAD_HALF_W + FIT, N_PCB_Z, C_HEIGHT + 1))
    s = s.union(h)
    # screw bosses clamp the PCB; counterbore for the screw head
    for x in SCREW_X:
        s = s.union(cq.Workplane("XY").circle(BOSS_D / 2).extrude(ceil - Z_PCB_TOP + 0.1).translate((x, 0, Z_PCB_TOP)))
        s = s.cut(cq.Workplane("XY").circle(SCREW_D / 2).extrude(C_HEIGHT).translate((x, 0, 0)))
        s = s.cut(cq.Workplane("XY").circle(HEAD_D / 2).extrude(HEAD_H + 1).translate((x, 0, C_HEIGHT - HEAD_H)))
    return s


def main():
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    for v in VARIANTS:
        b, t, board = bottom(v), top(v), pcb(v)
        for name, a, c in (("top/bottom", t, b), ("top/pcb", t, board), ("bottom/pcb", b, board)):
            vol = a.intersect(c).val().Volume()
            assert vol < 1e-3, f"{v}: {name} interfere ({vol:.3f} mm3)"
        bb = t.union(b).val().BoundingBox()
        print(f"{v}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.2f} mm, no interference")
        cq.exporters.export(t, str(out / f"sfp_shell_{v}_top.step"))
        cq.exporters.export(b, str(out / f"sfp_shell_{v}_bottom.step"))
        # STLs in print orientation: top roof-down, bottom inner-face-down
        cq.exporters.export(t.rotate((0, 0, 0), (1, 0, 0), 180), str(out / f"sfp_shell_{v}_top.stl"), tolerance=0.02)
        cq.exporters.export(b.rotate((0, 0, 0), (1, 0, 0), 180), str(out / f"sfp_shell_{v}_bottom.stl"), tolerance=0.02)
        asm = cq.Assembly()
        asm.add(b, name="bottom", color=cq.Color(0.2, 0.2, 0.2))
        asm.add(board, name="pcb", color=cq.Color(0.1, 0.5, 0.2))
        asm.add(t, name="top", color=cq.Color(0.8, 0.8, 0.8))
        asm.save(str(out / f"sfp_shell_{v}_assembly.step"))
        cq.exporters.export(t.union(b).union(board), str(out / f"sfp_shell_{v}_assembly.svg"),
                            opt=dict(projectionDir=(-1, -1, 0.7), width=900, height=500, showAxes=False))


if __name__ == "__main__":
    main()
