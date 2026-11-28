#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy"]
# ///
"""
Standalone trackball body: Navigator core pocket, cable bay and a slim electronics box.

    uv run case/base_v2/navigator_base.py   # -> case/base_v2/stl/base_*.stl
    uv run case/base_v2/navigator_base.py --list    # parameters + derived sizes

Top view (x →; the ball is nearest to you, +y is your left):

     ╭─────╮┌──────────────╮
    │  core ││B15 ○  ○ B13   ╲____________________
    │       ►   cable bay   [TRRS cradle]    KEY  │◄ USB-C
    │       ││B12 ○  ○ B14   ╱‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
     ╰─────╯└──────────────╯   ▔▔▔▔ BlackPill ▔▔▔▔ (on the floor, under the cradle
                                                    and the back of the bay)

Side view: everything behind the core is `rear_h` tall, so the lid and its buttons sit
close to the core's crown. The BlackPill lies lengthwise on the floor, USB-C out the
back. The TRRS breakout clips into a cradle under the lid, above the BlackPill, with
its jack facing the cable bay.

Nothing is loose:
  BlackPill   two ledges over its back corners + USB-C in the back wall, two snap tabs
              over its front edge, side guides, floor rails underneath
  breakout    snap hooks in the cradle's side walls press it up against pads under
              the lid (the jack is clamped between the pads and the hooks)
  buttons     6x6 tact switches pressed into lid sockets
  core        friction fit in its pocket + stop bar

The pocket is cut from the core's real outline, taken from ZSA's Navigator design
bundle (https://www.zsa.io/navigator). The bundle is downloaded to case/vendor/ on
first run and is not committed.

Parts (print without supports):
  base_bottom.stl        body: core pocket, cable bay, BlackPill mount, USB-C opening
  base_lid.stl           lid (flipped: flat top on the bed): button sockets, TRRS cradle,
                         BOOT0/NRST/LED holes, KEY plunger guide
  base_key_plunger.stl   long KEY plunger for this lid (flange down)
"""
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold, Mesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))     # shared helpers in case/
import adapter_case as A  # noqa: E402

BUNDLE_URL = ("https://cdn.shopify.com/s/files/1/0311/0849/7545/files/"
              "navigator_printable_design_bundle.zip?v=1758044614")
VENDOR = HERE.parent / "vendor"           # shared by base_v1 and base_v2

P = dict(A.P)
P.update(
    core_clear=0.3,       # gap around the core in its pocket (per side)
    core_wall=2.0,        # wall around the core pocket
    bay_l=24.0,           # cable bay: core face -> front of the TRRS cradle
    button_zone=22.0,     # full-width part of the bay behind the core (holds the buttons)
    taper_l=8.0,          # length of the taper from bay width to the slim box
    bay_w=36.0,           # outer width of the bay (the buttons must fit inside its walls)
    rear_h=22.0,          # height behind the core (lid underside); lid top = +lid_t
    box_side_gap=0.95,    # room between cradle walls and box walls (the hooks flex into it)
    # TRRS breakout in the lid cradle: jack up against pads under the lid, PCB below it
    trrs_jack_h=5.2,      # jack body height above the breakout PCB              (MEASURE)
    jack_pad_h=1.5,       # pads under the lid that the jack top presses against
    hook=0.6,             # snap hook overlap onto a PCB edge
    hook_ramp=1.5,        # lead-in ramp height
    hook_w=6.0,           # width of each flexing hook tab
    # BlackPill retention
    ledge=1.0,            # back ledges reach this far over the PCB's back edge
    ledge_v=(5.5, 8.0),   # ...between these distances from the PCB centreline (clear of USB-C and header pads)
    snap_v=7.0,           # front snap tabs at +-this from the centreline (clear of the SWD pads)
    snap_t=1.0, snap_w=5.0, snap_root=0.6,   # tab thickness / width; floor left under the tab
    stop_h=1.5,           # low bar in front of the core's flat face: keeps it in the pocket
    stop_t=1.6,
    fillet=3.0,           # rounding of the body outline
    feet=True, foot_d=8.5, foot_depth=0.8,   # recesses for stick-on rubber feet
    # Buttons on the lid, right behind the ball: (pin, action, dx from the core face, dy
    # from the centreline). +y is the user's left when the ball is nearest to you.
    # The centre strip stays free: the core's TRRS plug comes out there.
    base_buttons=(
        ("B15", "left click",   6.5, 10.5),
        ("B12", "right click",  6.5, -10.5),
        ("B13", "middle click", 17.0, 10.5),
        ("B14", "drag-scroll",  17.0, -10.5),
    ),
)


# ---------------------------------------------------------------- ZSA core
def load_stl_bytes(data):
    if data[:5] == b"solid" and b"facet" in data[:400]:
        raise ValueError("ASCII STL not supported")
    n = int(np.frombuffer(data, "<u4", 1, 80)[0])
    rec = np.frombuffer(data, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")], count=n, offset=84)
    v = rec["v"].reshape(-1, 3)
    uv, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    m = Manifold(Mesh(vert_properties=uv.astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32)))
    if m.status().name != "NoError":
        raise ValueError(f"core mesh is not manifold: {m.status()}")
    return m


def load_core():
    """ZSA's core_combined.STL, downloaded once into case/vendor/."""
    zpath = VENDOR / "navigator_printable_design_bundle.zip"
    if not zpath.exists():
        VENDOR.mkdir(exist_ok=True)
        print(f"downloading Navigator design bundle -> {zpath.relative_to(HERE.parent.parent)}")
        req = urllib.request.Request(BUNDLE_URL, headers={"User-Agent": "navigator-adapter-case"})
        with urllib.request.urlopen(req, timeout=60) as r:
            zpath.write_bytes(r.read())
    with zipfile.ZipFile(zpath) as z:
        return load_stl_bytes(z.read("core_combined.STL"))


def place_core(core, p):
    """Rotate so the flat (jack) face points +x, then sit it on the floor at x = wall+clear."""
    c = core.rotate([0, 0, -90])                      # bundle: flat face at +y  ->  +x
    bb = c.bounding_box()
    off = p["core_wall"] + p["core_clear"]
    yc = (bb[4] - bb[1]) / 2 + off
    return c.translate([off - bb[0], yc - (bb[1] + bb[4]) / 2, p["floor"] - bb[2]])


# ---------------------------------------------------------------- helpers
def rect(x0, y0, x1, y1):
    return CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])


def smooth(cs, r):
    """Fill concave corners and round convex ones by r."""
    return (cs.offset(r, JoinType.Round).offset(-r, JoinType.Round)
              .offset(-r, JoinType.Round).offset(r, JoinType.Round))


def derived(p, core_placed):
    d = A.derived(p)
    bb = core_placed.bounding_box()
    f = p["fit"]
    d["H"] = d["out_h"]                               # height around the core pocket
    d["Hr"] = Hr = p["rear_h"]                        # height behind the core (lid underside)
    d["pocket_depth"] = d["H"] - p["floor"]
    d["core_x0"], d["core_x1"] = bb[0], bb[3]         # x1 = flat face
    d["core_top"] = bb[5]
    d["Wc"] = (bb[4] - bb[1]) + 2 * (p["core_clear"] + p["core_wall"])
    d["yC"] = d["Wc"] / 2
    d["bay_x0"] = d["core_x1"] + p["core_clear"]
    d["rear_x0"] = d["core_x1"] - 12                  # where the tall part starts
    d["wide_x1"] = d["bay_x0"] + p["button_zone"]     # taper starts here...
    d["slim_x0"] = d["wide_x1"] + p["taper_l"]        # ...and the slim box here
    d["cradle_x0"] = d["bay_x0"] + p["bay_l"]
    # TRRS cradle (jack edge at jx, facing -x)
    d["jx"] = d["cradle_x0"] + p["trrs_end_wall"] + f
    d["cradle_x1"] = d["jx"] + p["trrs_l"] + f + 1.2
    d["cradle_hw"] = p["trrs_w"] / 2 + f + 1.2         # outer half width
    d["jack_top"] = Hr - p["jack_pad_h"]
    d["trrs_pcb_top"] = d["jack_top"] - p["trrs_jack_h"]
    d["trrs_pcb_bot"] = d["trrs_pcb_top"] - p["trrs_t"]
    d["jack_z"] = d["trrs_pcb_top"] + p["trrs_jack_z"]
    d["cradle_z0"] = d["trrs_pcb_bot"] - 0.05 - p["hook_ramp"]
    # slim box: inner width fits the BlackPill and the cradle + hook flex room
    d["box_in_hw"] = max(p["pill_w"] / 2 + f, d["cradle_hw"] + p["box_side_gap"])
    d["Ws"] = 2 * (d["box_in_hw"] + p["wall"])
    # BlackPill lengthwise, USB-C at the back. Its back end must leave the KEY plunger
    # tube clear of the cradle; its front end reaches under the back of the bay.
    key_u = p["key_xy"][0]
    d["px1"] = d["cradle_x1"] + 0.5 + (p["key_hole_d"] + 2.4) / 2 + key_u   # USB edge of the PCB
    d["px0"] = d["px1"] - p["pill_l"]
    d["total_l"] = d["px1"] + p["usb_overhang"] + p["wall"]
    d["pill_z0"] = p["floor"] + p["pill_standoff"]
    d["pill_top"] = d["pill_z0"] + p["pill_t"]
    return d


def pill_xy(p, d, uv):
    """BlackPill coordinates (u from the USB edge, v from the centreline) -> body x, y."""
    u, v = uv
    return d["px1"] - u, d["yC"] - v


# ---------------------------------------------------------------- body outline
def outline(p, d, core_placed):
    core_fp = core_placed.trim_by_plane([0, 0, -1], -(p["floor"] + d["pocket_depth"])).project()
    core_part = core_fp.offset(p["core_clear"] + p["core_wall"], JoinType.Round)
    yC, Wc, Ws = d["yC"], d["Wc"], d["Ws"]
    Wb = p["bay_w"]
    wide = rect(d["rear_x0"], yC - Wb / 2, d["wide_x1"], yC + Wb / 2)
    slim = rect(d["slim_x0"], yC - Ws / 2, d["total_l"], yC + Ws / 2)
    taper = (wide + rect(d["slim_x0"], yC - Ws / 2, d["slim_x0"] + 1, yC + Ws / 2)).hull()
    return smooth(core_part + taper + slim, p["fillet"]), core_fp


def rear_zone(d):
    return rect(d["rear_x0"], -50, d["total_l"] + 5, d["Wc"] + 50)


def tri_x(x0, z0, dx, dz, y0, y1):
    """Right-triangle prism in the x-z plane: corner (x0, z0), legs dx and dz, from y0 to y1."""
    tri = CrossSection([[[0, 0], [dx, 0], [0, dz]]] if dx * dz > 0 else [[[0, 0], [0, dz], [dx, 0]]])
    return tri.extrude(y1 - y0).rotate([90, 0, 0]).translate([x0, y1, z0])


def tri_y(y0, z0, dy, dz, x0, x1):
    """Right-triangle prism in the y-z plane: corner (y0, z0), legs dy and dz, from x0 to x1."""
    tri = CrossSection([[[0, 0], [dy, 0], [0, dz]]] if dy * dz > 0 else [[[0, 0], [0, dz], [dy, 0]]])
    return tri.extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, y0, z0])


# ---------------------------------------------------------------- parts
def base_bottom(p, d, core_placed):
    H, Hr, f = d["H"], d["Hr"], p["fit"]
    yC = d["yC"]
    full, core_fp = outline(p, d, core_placed)
    zone = rear_zone(d)
    body = full.extrude(H) + (full ^ zone).extrude(Hr)

    # core pocket (the core's own footprint + clearance), open on top
    body -= core_fp.offset(p["core_clear"], JoinType.Round).extrude(Hr + 2).translate([0, 0, p["floor"]])
    # above the pocket wall, the tall part must also clear the core's full outline (the
    # core is wider up there); below it the pocket wall stays closed
    core_all = core_placed.project().offset(p["core_clear"], JoinType.Round)
    body -= (core_all ^ zone).extrude(Hr + 2).translate([0, 0, H])
    # one cavity: cable bay + electronics
    inner = full.offset(-p["wall"], JoinType.Round) ^ rect(d["core_x1"] - 6, -50, d["total_l"] + 5, d["Wc"] + 50)
    body -= inner.extrude(Hr + 2).translate([0, 0, p["floor"]])

    # low stop bar in front of the core's flat face
    body += A.box(d["bay_x0"], yC - 13, p["floor"] - 0.01, d["bay_x0"] + p["stop_t"], yC + 13, p["floor"] + p["stop_h"])

    # ---- BlackPill mount
    px0, px1, pz0, ptop = d["px0"], d["px1"], d["pill_z0"], d["pill_top"]
    hw = p["pill_w"] / 2
    for v in (-5.0, 5.0):                                  # rails between the header rows
        body += A.box(px0 + 4, yC + v - 0.75, p["floor"] - 0.01, px1 - 4, yC + v + 0.75, pz0)
    for xg in (px0 + 3, px1 - 12):                         # side guides (PCB edges only)
        for sgn in (-1, 1):
            y_in = yC + sgn * (hw + f)
            y_out = yC + sgn * (d["box_in_hw"] + 0.01)
            body += A.box(xg, min(y_in, y_out), p["floor"] - 0.01, xg + 5, max(y_in, y_out), ptop)
    # back ledges over the PCB corners beside the USB-C (from the back wall)
    wall_in = px1 + p["usb_overhang"]
    lx0 = px1 - p["ledge"]
    for sgn in (-1, 1):
        ya, yb = yC + sgn * p["ledge_v"][0], yC + sgn * p["ledge_v"][1]
        body += A.box(lx0, min(ya, yb), ptop + 0.05, wall_in + 0.01, max(ya, yb), ptop + 1.25)
        body += tri_x(wall_in + 0.01, ptop + 1.25, -(wall_in - lx0), 1.2, min(ya, yb), max(ya, yb))  # 45° top
    # front snap tabs: thin cantilevers from a thinned floor, hook over the PCB front edge
    tx1 = px0 - f                       # tab face touching the PCB edge
    tx0 = tx1 - p["snap_t"]
    for sgn in (-1, 1):
        yc = yC + sgn * p["snap_v"]
        ya, yb = yc - p["snap_w"] / 2, yc + p["snap_w"] / 2
        body -= A.box(tx0 - 0.6, ya - 0.6, p["snap_root"], tx1 + 0.6, yb + 0.6, p["floor"] + 0.01)
        tab = A.box(tx0, ya, p["snap_root"] - 0.01, tx1, yb, ptop + 0.05 + 1.6)
        tab += tri_x(tx1 - 0.01, ptop + 0.05, p["hook"] + 0.01, 1.6, ya, yb)       # hook + lead-in
        body += tab
    # USB-C opening in the back wall
    slot = A.usb_slot(p, {"out_w": 2 * yC, "pill_z0": pz0})
    body -= slot.mirror([1, 0, 0]).translate([d["total_l"], 0, 0])

    if p["feet"]:
        fr = p["foot_d"] / 2 + 3
        cx = (d["core_x0"] + d["core_x1"]) / 2
        spots = [(cx - 8, yC - d["Wc"] / 2 + fr), (cx - 8, yC + d["Wc"] / 2 - fr),
                 (d["total_l"] - fr, yC - d["Ws"] / 2 + fr - 0.5), (d["total_l"] - fr, yC + d["Ws"] / 2 - fr + 0.5)]
        for x, y in spots:
            body -= A.cyl_z(x, y, -1, p["foot_depth"] + 1, p["foot_d"])
    return body


def trrs_cradle(p, d):
    """Cradle hanging under the lid: jack up against pads, PCB below, held by snap hooks."""
    Hr, f, yC = d["Hr"], p["fit"], d["yC"]
    x0, x1 = d["jx"], d["jx"] + p["trrs_l"]
    tw = p["trrs_w"] / 2
    z0, ohw = d["cradle_z0"], d["cradle_hw"]
    outer = A.box(d["cradle_x0"], yC - ohw, z0, d["cradle_x1"], yC + ohw, Hr + 0.01)
    cav = A.box(x0 - f, yC - tw - f, z0 - 1, x1 + f, yC + tw + f, Hr)
    c = outer - cav
    c -= A.cyl_x(d["cradle_x0"] - 1, yC + p["trrs_jack_y"], d["jack_z"], p["trrs_end_wall"] + 2, p["trrs_hole_d"])
    # pads the jack top presses against
    for px in (x0 + 3, x0 + 10):
        c += A.box(px - 2, yC - 2.5, d["jack_top"], px + 2, yC + 2.5, Hr + 0.01)
    # snap hooks: a tab in each side wall, freed by two slits, hook under the PCB edge
    xm = (x0 + x1) / 2
    hz = d["trrs_pcb_bot"] - 0.05
    for sgn in (-1, 1):
        y_in = yC + sgn * (tw + f)
        y_out = yC + sgn * ohw
        for xs in (xm - p["hook_w"] / 2 - 0.8, xm + p["hook_w"] / 2):
            c -= A.box(xs, min(y_in, y_out) - 0.5, z0 - 1, xs + 0.8, max(y_in, y_out) + 0.5, Hr - p["jack_pad_h"])
        c += tri_y(y_in + sgn * 0.01, hz, -sgn * (p["hook"] + 0.01), -p["hook_ramp"],
                   xm - p["hook_w"] / 2, xm + p["hook_w"] / 2)
    return c


def key_geom(p, d):
    btn_top = d["pill_top"] + p["button_h"]
    tube_z0 = btn_top + p["key_flange_t"] + 1.5
    return btn_top, tube_z0


def base_lid(p, d, core_placed):
    Hr = d["Hr"]
    full, _ = outline(p, d, core_placed)
    zone = rear_zone(d)
    core_all = core_placed.project().offset(p["core_clear"], JoinType.Round)
    plate = ((full ^ zone) - core_all).extrude(p["lid_t"]).translate([0, 0, Hr])
    # press-fit lip along the walls (not at the core, not beside the cradle's hooks)
    f = p["lid_fit"]
    inner = full.offset(-p["wall"], JoinType.Round)
    ring = inner.offset(-f, JoinType.Round) - inner.offset(-f - 1.2, JoinType.Round)
    ring ^= rect(d["bay_x0"] + 4, -50, d["total_l"] + 5, d["Wc"] + 50)
    ring -= rect(d["cradle_x0"] - 1, -50, d["cradle_x1"] + 1, d["Wc"] + 50)
    lid = plate + ring.extrude(p["lid_lip_h"]).translate([0, 0, Hr - p["lid_lip_h"]])

    lid += trrs_cradle(p, d)

    # BlackPill access: BOOT0 / NRST paper-clip holes, LED window, KEY plunger with guide tube
    for key, dia in (("boot0_xy", p["poke_d"]), ("nrst_xy", p["poke_d"]), ("led_xy", p["led_d"])):
        x, y = pill_xy(p, d, p[key])
        lid -= A.cyl_z(x, y, Hr - 3, p["lid_t"] + 6, dia)
    kx, ky = pill_xy(p, d, p["key_xy"])
    _, tube_z0 = key_geom(p, d)
    lid += A.cyl_z(kx, ky, tube_z0, Hr - tube_z0 + 0.01, p["key_hole_d"] + 2.4)
    lid -= A.cyl_z(kx, ky, tube_z0 - 1, Hr - tube_z0 + p["lid_t"] + 2, p["key_hole_d"])

    s = p["tact_body"]
    for _pin, _what, dx, dy in p["base_buttons"]:
        x, y = d["bay_x0"] + dx, d["yC"] + dy
        sock_o = A.box(x - s / 2 - 1, y - s / 2 - 1, Hr - p["tact_socket_depth"], x + s / 2 + 1, y + s / 2 + 1, Hr + 0.01)
        sock_i = A.box(x - s / 2, y - s / 2, Hr - p["tact_socket_depth"] - 1, x + s / 2, y + s / 2, Hr + 0.02)
        lid = lid + (sock_o - sock_i)
        lid -= A.cyl_z(x, y, Hr - 1, p["lid_t"] + 2, p["tact_stem_d"])
    return lid


def base_key_plunger(p, d):
    btn_top, _ = key_geom(p, d)
    length = d["Hr"] + p["lid_t"] + p["key_stick_out"] - (btn_top - 0.3)   # 0.3 = pre-load
    return (A.cyl_z(0, 0, 0, length, p["key_pin_d"])
            + A.cyl_z(0, 0, 0, p["key_flange_t"], p["key_flange_d"]))


def pill_envelope(p, d):
    """BlackPill PCB + its tallest parts, for clearance checks."""
    hw = p["pill_w"] / 2
    return A.box(d["px0"], d["yC"] - hw, d["pill_z0"], d["px1"], d["yC"] + hw, d["pill_top"] + p["pill_parts_h"])


# ---------------------------------------------------------------- main
def build():
    core = place_core(load_core(), P)
    d = derived(P, core)
    return P, d, core, base_bottom(P, d, core), base_lid(P, d, core)


def main():
    p, d, core, bottom, lid = build()
    if "--list" in sys.argv:
        for k, v in {**p, **d}.items():
            print(f"{k:20s} {v}")
        return
    out = HERE / "stl"
    out.mkdir(exist_ok=True)
    lid_print = lid.mirror([0, 0, 1]).translate([0, 0, d["Hr"] + p["lid_t"]])
    parts = {"base_bottom": bottom, "base_lid": lid_print,
             "base_key_plunger": base_key_plunger(p, d),
             "base_assembly_preview": bottom + lid}
    for name, m in parts.items():
        if m.status().name != "NoError" or m.is_empty():
            sys.exit(f"{name}: invalid geometry ({m.status()})")
        A.write_stl(m, out / f"{name}.stl")
        bb = m.bounding_box()
        print(f"{name:22s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm"
              f"  vol {m.volume()/1000:5.1f} cm³  -> stl/{name}.stl")
    s_hw = p["tact_body"] / 2 + 1
    room = p["bay_w"] / 2 - p["wall"] - p["lid_fit"] - 1.2
    for pin, _w, _dx, dy in p["base_buttons"]:
        if abs(dy) + s_hw > room:
            print(f"WARNING: {pin} socket hits the bay wall/lip (|dy| <= {room - s_hw:.1f})")
        if _dx + s_hw > p["button_zone"] - 0.5:
            print(f"WARNING: {pin} socket reaches into the taper (dx <= {p['button_zone'] - 0.5 - s_hw:.1f})")
    # clearance checks
    pill = pill_envelope(p, d)
    for what, a, b in (("core/body", core, bottom), ("core/lid", core, lid), ("body/lid", bottom, lid),
                       ("BlackPill/lid", pill, lid)):
        hit = (a ^ b).volume()
        print(f"{what:10s} overlap: {hit:.3f} mm³ {'OK' if hit < 0.5 else 'COLLISION'}")
    gap = d["cradle_z0"] - (d["pill_top"] + p["pill_parts_h"])
    print(f"TRRS cradle bottom {d['cradle_z0']:.1f} mm, {gap:.1f} mm above the BlackPill parts;"
          f" jack centre {d['jack_z']:.1f} mm")
    print(f"BlackPill reaches {d['cradle_x0'] - d['px0']:.1f} mm under the bay")
    print(f"core top {d['core_top']:.1f} mm; lid top / buttons {d['Hr'] + p['lid_t']:.1f} mm;"
          f" body {d['total_l']:.1f} mm long, {d['Wc']:.1f} wide at the ball, bay {p['bay_w']:.1f}, {d['Ws']:.1f} at the back")


if __name__ == "__main__":
    main()
