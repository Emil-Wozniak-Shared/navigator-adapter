#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy"]
# ///
"""
Parametric 3D-printable case for the Navigator USB adapter.

    uv run case/adapter_case.py            # -> case/stl/*.stl
    uv run case/adapter_case.py --list     # print parameters

Parts (print without supports):
  case_bottom.stl  tray: BlackPill on centre rails, TRRS breakout in a pocket,
                   USB-C cut-out in one end, TRRS jack hole in the other
  case_lid.stl     press-fit lid (print upside down, flat top on the bed): LED window,
                   paper-clip holes for BOOT0/NRST, plunger hole for KEY, 3 optional
                   6x6 mm tact-switch sockets
  key_plunger.stl  pin that presses the BlackPill's onboard KEY (A0) through the lid

Coordinates: x along the case (x=0 is the outer USB-C end), y across, z up.
All sizes in mm. Values marked MEASURE are not in any spec sheet: check them with
calipers on your own boards before printing (print the lid alone first as a test fit).
"""
import sys
from pathlib import Path

import numpy as np
from manifold3d import Manifold, CrossSection, JoinType

# ---------------------------------------------------------------- parameters
P = dict(
    wall=1.6,            # side wall thickness
    floor=1.6,           # bottom thickness
    lid_t=1.6,           # lid plate thickness
    fit=0.25,            # clearance per side between boards and walls
    lid_fit=0.15,        # clearance per side for the lid lip (raise if too tight)
    corner_r=2.5,        # outer corner radius

    # WeAct BlackPill v3.1 (PCB outline 52.81 x 20.78, all parts on top side)
    pill_l=52.81, pill_w=20.78, pill_t=1.6,
    pill_standoff=2.5,   # gap under the PCB for wire tails soldered through the holes
    usb_overhang=0.6,    # how far the USB-C receptacle sticks past the PCB edge
    usb_z=1.65,          # USB-C receptacle centre above PCB top               (MEASURE)
    usb_cut_w=12.5,      # opening for the USB-C plug overmould
    usb_cut_h=7.0,
    pill_parts_h=3.6,    # tallest part on the BlackPill top (USB-C ~3.3)

    # Positions on the BlackPill, from the USB-C edge (x) and from the PCB centreline (y)
    boot0_xy=(12.5, -5.0),   # BOOT0 button                                        (MEASURE)
    nrst_xy=(12.5, 5.0),     # NRST button                                         (MEASURE)
    key_xy=(18.5, 5.0),      # KEY (A0) button                                     (MEASURE)
    led_xy=(7.0, 0.0),       # PC13 / power LED area                               (MEASURE)
    button_h=1.5,            # height of the onboard tact buttons above PCB top

    # Adafruit 5764 TRRS breakout (19.0 x 17.6 x 6.5 overall)
    trrs_l=19.0,         # along the case; jack opening faces the far end      (MEASURE)
    trrs_w=17.6,
    trrs_t=1.6,
    trrs_standoff=1.0,
    trrs_jack_z=2.6,     # jack hole centre above breakout PCB top               (MEASURE)
    trrs_jack_y=0.0,     # jack hole offset from centreline                      (MEASURE)
    trrs_hole_d=6.6,     # plug collar clearance (ZSA cables have slim straight plugs)
    trrs_end_wall=1.2,   # thinner end wall so the plug seats fully
    gap=8.0,             # wiring space between the two boards

    # Lid
    lid_lip_h=2.5,
    poke_d=1.6,          # BOOT0 / NRST paper-clip holes
    led_d=2.5,
    key_hole_d=3.4, key_pin_d=3.0, key_flange_d=5.0, key_flange_t=0.8, key_stick_out=1.5,

    # External buttons (B12/B13/B14): 6x6 mm tact switches pressed into lid sockets
    ext_buttons=True,
    ext_x=(34.0, 41.5, 49.0),   # from the USB end of the BlackPill, on the centreline
    tact_body=6.2, tact_body_h=3.5, tact_stem_d=3.7, tact_socket_depth=2.0,
)

# ---------------------------------------------------------------- derived sizes
def derived(p):
    d = {}
    d["in_w"] = max(p["pill_w"], p["trrs_w"]) + 2 * p["fit"]
    d["in_l"] = p["usb_overhang"] + p["pill_l"] + p["gap"] + p["trrs_l"] + 2 * p["fit"]
    pill_top = p["pill_standoff"] + p["pill_t"]
    trrs_top = p["trrs_standoff"] + p["trrs_t"] + 5.2  # jack body ~5 mm tall
    need = max(pill_top + p["pill_parts_h"], trrs_top) + 0.8
    if p["ext_buttons"]:
        need = max(need, pill_top + 1.2 + p["tact_body_h"])  # MCU ~1 mm under switches
    d["in_h"] = round(need, 2)
    d["out_l"] = p["wall"] + d["in_l"] + p["trrs_end_wall"]
    d["out_w"] = d["in_w"] + 2 * p["wall"]
    d["out_h"] = p["floor"] + d["in_h"]          # bottom tray height; lid sits on top
    d["pill_x0"] = p["wall"] + p["fit"] + p["usb_overhang"]   # PCB USB edge
    d["pill_z0"] = p["floor"] + p["pill_standoff"]            # PCB underside
    d["trrs_x1"] = d["out_l"] - p["trrs_end_wall"] - p["fit"] # breakout jack edge
    d["trrs_x0"] = d["trrs_x1"] - p["trrs_l"]
    d["trrs_z0"] = p["floor"] + p["trrs_standoff"]
    return d

# ---------------------------------------------------------------- helpers
def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def rbox(x0, y0, z0, x1, y1, z1, r):
    """Box rounded on its vertical edges."""
    r = min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3)
    sq = CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([r, r])
    return (sq.offset(r, JoinType.Round, circular_segments=48)
              .extrude(z1 - z0).translate([x0, y0, z0]))

def cyl_z(x, y, z0, h, d, seg=48):
    return Manifold.cylinder(h, d / 2, d / 2, seg).translate([x, y, z0])

def cyl_x(x0, y, z, h, d, seg=48):
    return Manifold.cylinder(h, d / 2, d / 2, seg).rotate([0, 90, 0]).translate([x0, y, z])

# ---------------------------------------------------------------- parts
def usb_slot(p, d):
    """Rounded opening for the USB-C plug overmould, through the x=0 end wall."""
    yc = d["out_w"] / 2
    uz = d["pill_z0"] + p["pill_t"] + p["usb_z"]
    flat = p["usb_cut_w"] - p["usb_cut_h"]
    return (CrossSection.square([flat, 0.001])
            .offset(p["usb_cut_h"] / 2, JoinType.Round, circular_segments=40)
            .translate([-flat / 2, 0])
            .extrude(p["wall"] + 2)
            .rotate([90, 0, 90])                       # 2D (u,v) -> (y,z), extrude along x
            .translate([-1, yc, uz]))


def bottom(p, d):
    W, L, H = d["out_w"], d["out_l"], d["out_h"]
    yc = W / 2
    shell = rbox(0, 0, 0, L, W, H, p["corner_r"])
    cavity = box(p["wall"], p["wall"], p["floor"], L - p["trrs_end_wall"], W - p["wall"], H + 1)
    body = shell - cavity

    body -= usb_slot(p, d)

    # TRRS jack hole at the far end
    jz = d["trrs_z0"] + p["trrs_t"] + p["trrs_jack_z"]
    body -= cyl_x(L - p["trrs_end_wall"] - 1, yc + p["trrs_jack_y"], jz, p["trrs_end_wall"] + 2, p["trrs_hole_d"])

    # BlackPill: two rails between the header rows + end stop
    x0, x1 = d["pill_x0"], d["pill_x0"] + p["pill_l"]
    for dy in (-5.0, 5.0):
        body += box(x0 + 4, yc + dy - 0.75, p["floor"] - 0.01, x1 - 4, yc + dy + 0.75, d["pill_z0"])
    body += box(x1 + p["fit"], yc - 4, p["floor"] - 0.01, x1 + p["fit"] + 1.6,
                yc + 4, d["pill_z0"] + p["pill_t"] + 1.0)

    # TRRS breakout: standoff pads at the corners + side guides
    tx0, tx1 = d["trrs_x0"], d["trrs_x1"]
    tw = p["trrs_w"] / 2
    for (ax, ay) in ((tx0 + 1.5, yc - tw + 1.5), (tx0 + 1.5, yc + tw - 1.5),
                     (tx1 - 1.5, yc - tw + 1.5), (tx1 - 1.5, yc + tw - 1.5)):
        body += box(ax - 1.5, ay - 1.5, p["floor"] - 0.01, ax + 1.5, ay + 1.5, d["trrs_z0"])
    gz = d["trrs_z0"] + p["trrs_t"] + 0.6
    side_gap = (d["in_w"] - p["trrs_w"]) / 2 - p["fit"]
    if side_gap > 0.4:
        for y0, y1 in ((p["wall"] - 0.01, p["wall"] + side_gap),
                       (W - p["wall"] - side_gap, W - p["wall"] + 0.01)):
            body += box(tx0 + 3, y0, p["floor"] - 0.01, tx1 - 3, y1, gz)
    # stop behind the breakout so plugging in can't push it inward
    body += box(tx0 - p["fit"] - 1.6, yc - 4, p["floor"] - 0.01, tx0 - p["fit"], yc + 4, gz)
    return body


def lid(p, d):
    """Modelled in assembly position (bottom face at z = out_h); exported flipped."""
    W, L, H = d["out_w"], d["out_l"], d["out_h"]
    yc = W / 2
    plate = rbox(0, 0, H, L, W, H + p["lid_t"], p["corner_r"])
    f = p["lid_fit"]
    lip_outer = box(p["wall"] + f, p["wall"] + f, H - p["lid_lip_h"],
                    L - p["trrs_end_wall"] - f, W - p["wall"] - f, H + 0.01)
    lip_inner = box(p["wall"] + f + 1.2, p["wall"] + f + 1.2, H - p["lid_lip_h"] - 1,
                    L - p["trrs_end_wall"] - f - 1.2, W - p["wall"] - f - 1.2, H + 0.02)
    body = plate + (lip_outer - lip_inner)
    # the lip must clear the USB-C plug opening and the TRRS jack
    body -= box(-1, yc - p["usb_cut_w"] / 2 - 0.5, H - p["lid_lip_h"] - 1, p["wall"] + 3, yc + p["usb_cut_w"] / 2 + 0.5, H)
    body -= box(L - p["trrs_end_wall"] - 4, yc - 5, H - p["lid_lip_h"] - 1, L + 1, yc + 5, H)

    body -= usb_slot(p, d)   # the plug opening may reach above the tray rim
    def at(xy):  # BlackPill-relative -> case coordinates
        return d["pill_x0"] + xy[0], yc + xy[1]
    for key, dia in (("boot0_xy", p["poke_d"]), ("nrst_xy", p["poke_d"]),
                     ("led_xy", p["led_d"]), ("key_xy", p["key_hole_d"])):
        x, y = at(p[key])
        body -= cyl_z(x, y, H - 2, p["lid_t"] + 4, dia)

    if p["ext_buttons"]:
        s = p["tact_body"]
        for ex in p["ext_x"]:
            x, y = d["pill_x0"] + ex, yc
            # socket walls hanging under the lid hold the switch body
            sock_o = box(x - s / 2 - 1.0, y - s / 2 - 1.0, H - p["tact_socket_depth"], x + s / 2 + 1.0, y + s / 2 + 1.0, H + 0.01)
            sock_i = box(x - s / 2, y - s / 2, H - p["tact_socket_depth"] - 1, x + s / 2, y + s / 2, H + 0.02)
            body = body + (sock_o - sock_i)
            body -= cyl_z(x, y, H - 1, p["lid_t"] + 2, p["tact_stem_d"])
    return body


def key_plunger(p, d):
    pill_top = d["pill_z0"] + p["pill_t"]
    under = d["out_h"] - (pill_top + p["button_h"]) + 0.3   # 0.3 = pre-load on the button
    length = under + p["lid_t"] + p["key_stick_out"]
    pin = cyl_z(0, 0, 0, length, p["key_pin_d"])
    flange = cyl_z(0, 0, 0, p["key_flange_t"], p["key_flange_d"])
    # flange sits under the lid, so it must stay below the lid: flange_t < under
    return pin + flange

# ---------------------------------------------------------------- export
def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float32)
    t = np.asarray(mesh.tri_verts)
    tri = v[t]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(b"navigator-adapter case".ljust(80, b" "))
        fh.write(np.uint32(len(t)).tobytes())
        fh.write(rec.tobytes())


def main():
    p, d = P, derived(P)
    if "--list" in sys.argv:
        for k, v in {**p, **d}.items():
            print(f"{k:20s} {v}")
        return
    out = Path(__file__).resolve().parent / "stl"
    out.mkdir(exist_ok=True)
    b = bottom(p, d)
    l = lid(p, d)
    k = key_plunger(p, d)
    # print orientation: lid flipped so its flat top is on the bed
    l_print = l.mirror([0, 0, 1]).translate([0, 0, d["out_h"] + p["lid_t"]])
    parts = {"case_bottom": b, "case_lid": l_print, "key_plunger": k,
             "assembly_preview": b + l}
    for name, m in parts.items():
        if m.status().name != "NoError" or m.is_empty():
            sys.exit(f"{name}: invalid geometry ({m.status()})")
        if name != "assembly_preview":
            assert m.genus() >= 0
        write_stl(m, out / f"{name}.stl")
        bb = m.bounding_box()
        print(f"{name:17s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm"
              f"  vol {m.volume()/1000:5.1f} cm³  -> {out.name}/{name}.stl")
    print(f"interior {d['in_l']:.1f} x {d['in_w']:.1f} x {d['in_h']:.1f} mm")


if __name__ == "__main__":
    main()
