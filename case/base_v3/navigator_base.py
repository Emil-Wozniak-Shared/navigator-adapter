#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy"]
# ///
"""
Standalone trackball body v3: Navigator core pocket + a low deck with 4 Kailh Choc v1 keys.

    uv run case/base_v3/navigator_base.py           # -> case/base_v3/stl/base_*.stl
    uv run case/base_v3/navigator_base.py --list    # parameters + derived sizes

Top view (x →; the ball is nearest to you, +y is your left):

     ╭─────╮┌────────┬──────────────────────────────╮
    │  core ││  plug  │ [B15] [B13]  breakout (floor) │
    │       ►   bay   │                               │◄ USB-C
    │       ││ 13 mm  │ [B12] [B14]  BlackPill (floor)│
     ╰─────╯└────────┴──────────────────────────────╯

Unlike v2 the two boards lie side by side on the floor, so the box behind the core is
only `deck_top` (17 mm) tall. The lid is the switch plate: 14 mm Choc cutouts, thinned
to 1.2 mm around each one. The breakout's jack faces the core across the plug bay, so
the TRRS cable is short and stays low. Everything fits the 130 x 55 mm ZSA pocket.

Nothing is loose:
  BlackPill   floor rails, side guides, two ledges over its back corners + USB-C in the
              back wall, two snap tabs over its front edge (same as v2)
  breakout    two pegs through its mounting holes, corner supports outside the pad
              row, a back stop (takes the plug force), the divider rib
  keys        Choc v1 switches clip into the lid plate from above
  core        friction fit in its pocket + stop bar
  lid         press-fit lip (optional post under the deck: deck_post_d)

The onboard KEY and LEDs end up under the front-right key, so there is no KEY plunger
(key_access=False): re-flash through the BOOT0/NRST holes.

Parts (print without supports):
  base_bottom.stl        body: core pocket, plug bay, board mounts, USB-C opening
  base_lid.stl           deck (flipped: flat top on the bed): 4 Choc cutouts, BOOT0/NRST holes
"""
import importlib.util
import sys
from pathlib import Path

from manifold3d import JoinType

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))     # shared helpers in case/
import adapter_case as A  # noqa: E402

# v2 holds the ZSA core loader and the 2D helpers; load it under another name
_spec = importlib.util.spec_from_file_location("base_v2", HERE.parent / "base_v2" / "navigator_base.py")
V2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V2)
rect, smooth, tri_x, tri_y = V2.rect, V2.smooth, V2.tri_x, V2.tri_y

POCKET = (130.0, 55.0)    # ZSA pocket the whole base must fit in (x, y)

P = dict(A.P)
P.update(
    core_clear=0.3,       # gap around the core in its pocket (per side)
    core_wall=2.0,        # wall around the core pocket
    plug_bay=13.0,        # core face -> front of the boards: room for the two angled plugs
    deck_top=17.0,        # top of the deck (= switch plate) behind the core
    fillet=3.0,           # rounding of the body outline
    stop_h=1.5, stop_t=1.6,                  # low bar in front of the core's flat face
    feet=True, foot_d=8.5, foot_depth=0.8,   # recesses for stick-on rubber feet
    # BlackPill retention (as v2)
    ledge=1.0, ledge_v=(5.5, 8.0), snap_v=7.0,
    snap_t=1.0, snap_w=5.0, snap_root=0.6, hook=0.6,
    # Measured sizes (2026-11-29). BlackPill: WeAct's MiniF4x1Cx_V31_3D.step. Breakout: Adafruit's
    # fab print. Choc: Kailh PG1350 drawing CPG135001D02-1. Keycaps: MBK listings.
    pill_t=1.5,           # PCB 1.49
    pill_parts_h=3.3,     # USB-C top 3.25 above the PCB; buttons 2.51; everything else <= 1.35
    boot0_xy=(15.2, 2.4), nrst_xy=(15.2, -2.3),  # the two buttons near USB-C (which is which: not marked)
    key_xy=(41.0, -1.9),  # KEY button: ends up under the B12 switch, so v3 has no KEY plunger
    key_access=False,     # no KEY plunger / LED window (both under a key); re-flash with BOOT0 + NRST
    trrs_l=17.3,          # breakout PCB along the jack axis (0.68")
    trrs_w=17.8,          # breakout PCB across (0.70")
    trrs_overhang=2.1,    # jack collar past the PCB's front edge
    trrs_mh=(2.3, 6.35),  # mounting holes: from the front edge, +- from the centreline
    trrs_mh_d=2.5,        # mounting hole diameter                                (MEASURE)
    trrs_peg_d=2.1,       # pegs through the mounting holes
    trrs_standoff=1.5,    # room for the solder tails of the pad row (back edge)
    trrs_jack_h=5.0,      # jack top above the breakout PCB (6.5 overall - 1.6 PCB = 4.9)
    plug_head=(11.0, 10.0),  # angled TRRS plug head: length out of the jack x width/height (≈)
    board_front=2.0,      # room in front of both boards (snap tabs, jack collar)
    board_rib=1.0,        # divider rib between the two boards (guides both); boards sit fit + rib + fit apart
    # Kailh Choc v1 (PG1350). Kailh publishes no full drawing: MEASURE before printing.
    choc_cut=13.8,        # plate cutout (Kailh drawing: lower housing 13.80)
    choc_plate=1.2,       # plate thickness (drawing: clip gap 1.30)
    choc_recess=1.6,      # recess under the plate around the cutout (per side)
    choc_below=2.2,       # housing below the plate (drawing: 2.20)
    choc_pin=3.0,         # pins below the housing (drawing: 3.00; plastic posts 2.65)
    choc_cap=(16.5, 17.5),   # keycap size along x, y (18 x 17 spacing)
    choc_cap_h=7.5,       # keycap top above the plate top (≈; stem top is 4.6, MBK caps are ~4 tall)
    choc_travel=3.0,      # total travel (drawing: 3.0 +0/-0.5)
    # Keys: (pin, action, dx from the core face, dy from the centreline); +y = user's left
    keys=(
        ("B15", "left click",   21.5, 9.0),
        ("B12", "right click",  21.5, -9.0),
        ("B13", "middle click", 38.5, 9.0),
        ("B14", "drag-scroll",  38.5, -9.0),
    ),
    deck_post_d=0.0,      # post from the floor to the deck between the keys (0 = none; the boards now
                          # touch, so a post would land on a board edge: only add one if the deck flexes)
)


# ---------------------------------------------------------------- sizes
def derived(p, core_placed):
    d = A.derived(p)
    bb = core_placed.bounding_box()
    f = p["fit"]
    d["H"] = d["out_h"]                               # height around the core pocket
    d["Hr"] = Hr = p["deck_top"] - p["lid_t"]         # deck underside
    d["pocket_depth"] = d["H"] - p["floor"]
    d["core_x0"], d["core_x1"] = bb[0], bb[3]         # x1 = flat face
    d["core_top"] = bb[5]
    d["W"] = d["Wc"] = (bb[4] - bb[1]) + 2 * (p["core_clear"] + p["core_wall"])   # width at the core
    d["yC"] = yC = d["W"] / 2
    # behind the core: just the two boards side by side + the divider rib
    d["in_hw"] = in_hw = (p["pill_w"] + p["trrs_w"] + 4 * f + p["board_rib"]) / 2
    d["Wr"] = 2 * (in_hw + p["wall"])
    d["bay_x0"] = d["core_x1"] + p["core_clear"]
    d["rear_x0"] = d["core_x1"] - 12                  # where the deck part starts
    d["board_x0"] = d["bay_x0"] + p["plug_bay"]
    # BlackPill along the -y wall (user's right), USB-C out the back
    d["yP"] = yC - in_hw + f + p["pill_w"] / 2
    d["px0"] = d["board_x0"] + p["board_front"]
    d["px1"] = d["px0"] + p["pill_l"]
    d["total_l"] = d["px1"] + p["usb_overhang"] + p["wall"]
    d["pill_z0"] = p["floor"] + p["pill_standoff"]
    d["pill_top"] = d["pill_z0"] + p["pill_t"]
    # TRRS breakout along the +y wall, jack edge at jx facing the core
    d["yT"] = yC + in_hw - f - p["trrs_w"] / 2
    d["jx"] = d["board_x0"] + p["board_front"]
    d["tx1"] = d["jx"] + p["trrs_l"]
    d["trrs_z0"] = p["floor"] + p["trrs_standoff"]
    d["trrs_top"] = d["trrs_z0"] + p["trrs_t"]
    d["jack_z"] = d["trrs_top"] + p["trrs_jack_z"]
    d["jack_top"] = d["trrs_top"] + p["trrs_jack_h"]
    d["collar_x"] = d["jx"] - p["trrs_overhang"]      # front of the jack collar
    d["board_gap"] = (d["yT"] - p["trrs_w"] / 2) - (d["yP"] + p["pill_w"] / 2)
    # Choc v1
    d["plate_bot"] = p["deck_top"] - p["choc_plate"]
    d["choc_bot"] = d["plate_bot"] - p["choc_below"]
    d["pin_bot"] = d["choc_bot"] - p["choc_pin"]
    d["cap_top"] = p["deck_top"] + p["choc_cap_h"]
    return d


def pill_xy(p, d, uv):
    """BlackPill coordinates (u from the USB edge, v from the centreline) -> body x, y."""
    u, v = uv
    return d["px1"] - u, d["yP"] - v


def key_xy(d, dx, dy):
    return d["bay_x0"] + dx, d["yC"] + dy


# ---------------------------------------------------------------- body
def outline(p, d, core_placed):
    core_fp = core_placed.trim_by_plane([0, 0, -1], -(p["floor"] + d["pocket_depth"])).project()
    core_part = core_fp.offset(p["core_clear"] + p["core_wall"], JoinType.Round)
    deck = rect(d["rear_x0"], d["yC"] - d["Wr"] / 2, d["total_l"], d["yC"] + d["Wr"] / 2)
    return smooth(core_part + deck, p["fillet"]), core_fp


def rear_zone(d):
    return rect(d["rear_x0"], -50, d["total_l"] + 5, d["W"] + 50)


def base_bottom(p, d, core_placed):
    H, Hr, f = d["H"], d["Hr"], p["fit"]
    yC, yP, yT = d["yC"], d["yP"], d["yT"]
    full, core_fp = outline(p, d, core_placed)
    zone = rear_zone(d)
    body = full.extrude(H) + (full ^ zone).extrude(Hr)

    body -= core_fp.offset(p["core_clear"], JoinType.Round).extrude(Hr + 2).translate([0, 0, p["floor"]])
    core_all = core_placed.project().offset(p["core_clear"], JoinType.Round)
    body -= (core_all ^ zone).extrude(Hr + 2).translate([0, 0, H])
    inner = full.offset(-p["wall"], JoinType.Round) ^ rect(d["core_x1"] - 6, -50, d["total_l"] + 5, d["W"] + 50)
    body -= inner.extrude(Hr + 2).translate([0, 0, p["floor"]])

    body += A.box(d["bay_x0"], yC - 13, p["floor"] - 0.01, d["bay_x0"] + p["stop_t"], yC + 13, p["floor"] + p["stop_h"])

    # ---- BlackPill mount (as v2, on the -y side)
    px0, px1, pz0, ptop = d["px0"], d["px1"], d["pill_z0"], d["pill_top"]
    hw = p["pill_w"] / 2
    for v in (-5.0, 5.0):
        body += A.box(px0 + 4, yP + v - 0.75, p["floor"] - 0.01, px1 - 4, yP + v + 0.75, pz0)
    ry0 = yP + hw + f                                 # divider rib between the boards
    body += A.box(px0 + 3, ry0, p["floor"] - 0.01, px1 - 12, ry0 + p["board_rib"], ptop)
    wall_in = px1 + p["usb_overhang"]
    lx0 = px1 - p["ledge"]
    for sgn in (-1, 1):
        ya, yb = yP + sgn * p["ledge_v"][0], yP + sgn * p["ledge_v"][1]
        body += A.box(lx0, min(ya, yb), ptop + 0.05, wall_in + 0.01, max(ya, yb), ptop + 1.25)
        body += tri_x(wall_in + 0.01, ptop + 1.25, -(wall_in - lx0), 1.2, min(ya, yb), max(ya, yb))
    body = _snap_tabs(p, body, px0 - f, [yP - p["snap_v"], yP + p["snap_v"]], p["snap_w"], ptop)

    # ---- TRRS breakout on the floor (+y side), jack facing the core
    jx, tx1, tz0 = d["jx"], d["tx1"], d["trrs_z0"]
    tw = p["trrs_w"] / 2
    mx, my = p["trrs_mh"]
    for sgn in (-1, 1):
        # front: a pad under each mounting hole and a peg through it (heat-stake the tip if it lifts)
        body += A.cyl_z(jx + mx, yT + sgn * my, p["floor"] - 0.01, tz0 - p["floor"] + 0.01, 4.0)
        body += A.cyl_z(jx + mx, yT + sgn * my, tz0, p["trrs_t"] + 0.8, p["trrs_peg_d"])
        # back: narrow strips at the corners, outside the pad row (pads at +-6.35 +- 0.9)
        ya, yb = sorted((yT + sgn * 7.5, yT + sgn * (tw - 0.2)))
        body += A.box(tx1 - 3.0, ya, p["floor"] - 0.01, tx1, yb, tz0)
    body += A.box(tx1 + f, yT - 5, p["floor"] - 0.01, tx1 + f + 2.0, yT + 5, d["trrs_top"] + 1.0)      # back stop

    # USB-C opening in the back wall
    slot = A.usb_slot(p, {"out_w": 2 * yP, "pill_z0": pz0})
    body -= slot.mirror([1, 0, 0]).translate([d["total_l"], 0, 0])

    if p["feet"]:
        fr = p["foot_d"] / 2 + 3
        cx = (d["core_x0"] + d["core_x1"]) / 2
        W, yr = d["W"], d["Wr"] / 2 - fr
        for x, y in ((cx - 8, fr), (cx - 8, W - fr), (d["total_l"] - fr, yC - yr), (d["total_l"] - fr, yC + yr)):
            body -= A.cyl_z(x, y, -1, p["foot_depth"] + 1, p["foot_d"])
    return body


def _snap_tabs(p, body, face_x, ys, w, pcb_top):
    """Thin cantilevers from a thinned floor; their hook reaches over a PCB front edge at face_x."""
    tx1, tx0 = face_x, face_x - p["snap_t"]
    for yc in ys:
        ya, yb = yc - w / 2, yc + w / 2
        body -= A.box(tx0 - 0.6, ya - 0.6, p["snap_root"], tx1 + 0.6, yb + 0.6, p["floor"] + 0.01)
        tab = A.box(tx0, ya, p["snap_root"] - 0.01, tx1, yb, pcb_top + 0.05 + 1.6)
        tab += tri_x(tx1 - 0.01, pcb_top + 0.05, p["hook"] + 0.01, 1.6, ya, yb)
        body += tab
    return body


# ---------------------------------------------------------------- deck (lid)
def key_geom(p, d):
    btn_top = d["pill_top"] + p["button_h"]
    tube_z0 = btn_top + p["key_flange_t"] + 1.5
    return btn_top, tube_z0


def post_xy(p, d):
    """Between the four keys, in the gap between the two boards."""
    xs = [d["bay_x0"] + dx for _, _, dx, _ in p["keys"]]
    return (min(xs) + max(xs)) / 2, (d["yP"] + p["pill_w"] / 2 + d["yT"] - p["trrs_w"] / 2) / 2


def base_lid(p, d, core_placed):
    Hr, dt = d["Hr"], p["deck_top"]
    full, _ = outline(p, d, core_placed)
    zone = rear_zone(d)
    core_all = core_placed.project().offset(p["core_clear"], JoinType.Round)
    lid = ((full ^ zone) - core_all).extrude(p["lid_t"]).translate([0, 0, Hr])
    f = p["lid_fit"]
    inner = full.offset(-p["wall"], JoinType.Round)
    ring = inner.offset(-f, JoinType.Round) - inner.offset(-f - 1.2, JoinType.Round)
    ring ^= rect(d["bay_x0"] + 4, -50, d["total_l"] + 5, d["W"] + 50)
    lid += ring.extrude(p["lid_lip_h"]).translate([0, 0, Hr - p["lid_lip_h"]])

    # BlackPill access: BOOT0 / NRST paper-clip holes, LED window, KEY plunger with guide tube
    holes = [("boot0_xy", p["poke_d"]), ("nrst_xy", p["poke_d"])]
    if p["key_access"]:
        holes.append(("led_xy", p["led_d"]))
    for k, dia in holes:
        x, y = pill_xy(p, d, p[k])
        lid -= A.cyl_z(x, y, Hr - 3, p["lid_t"] + 6, dia)
    if p["key_access"]:
        kx, ky = pill_xy(p, d, p["key_xy"])
        _, tube_z0 = key_geom(p, d)
        lid += A.cyl_z(kx, ky, tube_z0, Hr - tube_z0 + 0.01, p["key_hole_d"] + 2.4)
        lid -= A.cyl_z(kx, ky, tube_z0 - 1, Hr - tube_z0 + p["lid_t"] + 2, p["key_hole_d"])

    # post down to the floor between the keys
    if p["deck_post_d"] > 0:
        x, y = post_xy(p, d)
        lid += A.cyl_z(x, y, p["floor"] + 0.2, Hr - p["floor"] - 0.2 + 0.01, p["deck_post_d"])

    # Choc cutouts, plate thinned to choc_plate from below around each one
    c, r = p["choc_cut"], p["choc_cut"] / 2 + p["choc_recess"]
    for _pin, _w, dx, dy in p["keys"]:
        x, y = key_xy(d, dx, dy)
        lid -= A.box(x - c / 2, y - c / 2, Hr - 1, x + c / 2, y + c / 2, dt + 1)
        lid -= A.box(x - r, y - r, Hr - 1, x + r, y + r, d["plate_bot"])
    return lid


def base_key_plunger(p, d):
    btn_top, _ = key_geom(p, d)
    length = d["Hr"] + p["lid_t"] + p["key_stick_out"] - (btn_top - 0.3)   # 0.3 = pre-load
    return (A.cyl_z(0, 0, 0, length, p["key_pin_d"])
            + A.cyl_z(0, 0, 0, p["key_flange_t"], p["key_flange_d"]))


# ---------------------------------------------------------------- envelopes for checks
def pill_envelope(p, d):
    hw = p["pill_w"] / 2
    return A.box(d["px0"], d["yP"] - hw, d["pill_z0"], d["px1"], d["yP"] + hw, d["pill_top"] + p["pill_parts_h"])


def trrs_envelope(p, d):
    """Breakout PCB + jack body (6.4 wide, 14.2 long incl. the collar past the PCB edge)."""
    tw = p["trrs_w"] / 2
    return (A.box(d["jx"], d["yT"] - tw, d["trrs_z0"], d["tx1"], d["yT"] + tw, d["trrs_top"])
            + A.box(d["collar_x"], d["yT"] - 3.2, d["trrs_top"], d["collar_x"] + 14.2, d["yT"] + 3.2, d["jack_top"]))


def plug_envelopes(p, d):
    """Angled TRRS plug heads: one in the breakout's jack, one at the core's face (side picked by the user)."""
    hl, hw = p["plug_head"]
    cx = d["collar_x"]
    brk = A.box(cx - hl, d["yT"] - hw / 2, d["jack_z"] - hw / 2, cx, d["yT"] + hw / 2, d["jack_z"] + hw / 2)
    # core plug: on the BlackPill side of the bay, low (jack height on the core unknown: assume 3-13 mm)
    yc = d["yP"]
    core = A.box(d["bay_x0"] + p["stop_t"], yc - hw / 2, 3.0, d["bay_x0"] + p["stop_t"] + hl, yc + hw / 2, 13.0)
    return brk, core


def pcb_slabs(p, d):
    """Just the two PCBs (the body's ledges and hooks are meant to reach over them)."""
    hw, tw = p["pill_w"] / 2, p["trrs_w"] / 2
    brk = A.box(d["jx"], d["yT"] - tw, d["trrs_z0"], d["tx1"], d["yT"] + tw, d["trrs_top"])
    mx, my = p["trrs_mh"]
    for sgn in (-1, 1):
        brk -= A.cyl_z(d["jx"] + mx, d["yT"] + sgn * my, d["trrs_z0"] - 1, p["trrs_t"] + 2, p["trrs_mh_d"])
    return A.box(d["px0"], d["yP"] - hw, d["pill_z0"], d["px1"], d["yP"] + hw, d["pill_top"]) + brk


def choc_envelope(p, d, with_pins):
    """Switch housings below the plate (+ pin zone) and keycaps above it."""
    m = None
    c = p["choc_cut"] - 0.1
    cx, cy = p["choc_cap"]
    z0 = d["pin_bot"] if with_pins else d["choc_bot"]
    for _pin, _w, dx, dy in p["keys"]:
        x, y = key_xy(d, dx, dy)
        k = A.box(x - c / 2, y - c / 2, z0, x + c / 2, y + c / 2, d["plate_bot"] - 0.01)
        k += A.box(x - cx / 2, y - cy / 2, p["deck_top"] + 0.5, x + cx / 2, y + cy / 2, d["cap_top"])
        m = k if m is None else m + k
    return m


# ---------------------------------------------------------------- main
def build():
    core = V2.place_core(V2.load_core(), P)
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
    lid_print = lid.mirror([0, 0, 1]).translate([0, 0, p["deck_top"]])
    parts = {"base_bottom": bottom, "base_lid": lid_print, "base_assembly_preview": bottom + lid}
    if p["key_access"]:
        parts["base_key_plunger"] = base_key_plunger(p, d)
    elif (out / "base_key_plunger.stl").exists():
        (out / "base_key_plunger.stl").unlink()
    for name, m in parts.items():
        if m.status().name != "NoError" or m.is_empty():
            sys.exit(f"{name}: invalid geometry ({m.status()})")
        A.write_stl(m, out / f"{name}.stl")
        bb = m.bounding_box()
        print(f"{name:22s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm"
              f"  vol {m.volume()/1000:5.1f} cm³  -> stl/{name}.stl")

    # ---- checks
    bb = (bottom + lid).bounding_box()
    L, W = bb[3] - bb[0], bb[4] - bb[1]
    fits = L <= POCKET[0] and W <= POCKET[1]
    print(f"footprint {L:.1f} x {W:.1f} mm vs pocket {POCKET[0]:.0f} x {POCKET[1]:.0f}: {'OK' if fits else 'TOO BIG'}")
    if d["board_gap"] < 0.5:
        print(f"WARNING: boards overlap side by side (gap {d['board_gap']:.1f} mm)")
    room = d["in_hw"] - p["lid_fit"] - 1.2
    for pin, _w, dx, dy in p["keys"]:
        r = p["choc_cut"] / 2 + p["choc_recess"]
        if abs(dy) + r > room:
            print(f"WARNING: {pin} recess hits the lid lip (|dy| <= {room - r:.1f})")
        if dx - p["choc_cap"][0] / 2 < 0.5:
            print(f"WARNING: {pin} keycap reaches over the core")
    kx, ky = pill_xy(p, d, p["key_xy"])
    for pin, _w, dx, dy in p["keys"]:
        x, y = key_xy(d, dx, dy)
        if abs(kx - x) < p["choc_cap"][0] / 2 + 2.5 and abs(ky - y) < p["choc_cap"][1] / 2 + 2.5:
            print(f"{'WARNING' if p['key_access'] else 'note'}: onboard KEY at ({kx:.1f}, {ky:.1f}) is under the "
                  f"{pin} key{' (no plunger: re-flash with BOOT0 + NRST)' if not p['key_access'] else ''}")
        for k in ("boot0_xy", "nrst_xy"):
            bx, by = pill_xy(p, d, p[k])
            if abs(bx - x) < p["choc_cap"][0] / 2 + 1 and abs(by - y) < p["choc_cap"][1] / 2 + 1:
                print(f"WARNING: {k} hole is under the {pin} keycap")
    pill, trrs = pill_envelope(p, d), trrs_envelope(p, d)
    keys, keys_pins = choc_envelope(p, d, False), choc_envelope(p, d, True)
    brk_plug, core_plug = plug_envelopes(p, d)
    for what, a, b in (("core/body", core, bottom), ("core/lid", core, lid), ("body/lid", bottom, lid),
                       ("breakout plug/body", brk_plug, bottom), ("breakout plug/lid", brk_plug, lid),
                       ("breakout plug/core", brk_plug, core), ("core plug/breakout plug", core_plug, brk_plug),
                       ("core plug/body", core_plug, bottom), ("core plug/lid", core_plug, lid),
                       ("core plug/BlackPill", core_plug, pill),
                       ("BlackPill/lid", pill, lid), ("breakout/lid", trrs, lid),
                       ("PCBs/body", pcb_slabs(p, d), bottom),
                       ("keys/core", keys, core), ("keys/body", keys, bottom),
                       ("keys/BlackPill", keys, pill), ("keys/breakout", keys, trrs)):
        hit = (a ^ b).volume()
        print(f"{what:24s} overlap: {hit:.3f} mm³ {'OK' if hit < 0.5 else 'COLLISION'}")
    for what, top in (("BlackPill parts", d["pill_top"] + p["pill_parts_h"]), ("breakout jack", d["jack_top"])):
        print(f"{what:15s} top {top:.1f} mm: {d['choc_bot'] - top:.1f} mm under the Choc housings, "
              f"{d['pin_bot'] - top:.1f} mm under untrimmed pins")
    for what, env in (("BlackPill", pill), ("breakout", trrs)):
        hit = (keys_pins ^ env).volume()
        if hit > 0.5:
            print(f"NOTE: untrimmed Choc pins reach the {what}: trim them after soldering")
    pressed = d["cap_top"] - p["choc_travel"]
    print(f"keycaps pressed: top {pressed:.1f} mm, {pressed - p['deck_top']:.1f} above the deck")
    print(f"BOOT0/NRST holes at x = {pill_xy(p, d, p['boot0_xy'])[0]:.1f}; back keycaps end at "
          f"x = {d['bay_x0'] + max(k[2] for k in p['keys']) + p['choc_cap'][0] / 2:.1f}")
    print(f"core top {d['core_top']:.1f} mm; deck {p['deck_top']:.1f} mm, keycaps ≈ {d['cap_top']:.1f} mm "
          f"({d['core_top'] - d['cap_top']:.1f} below the crown); jack centre {d['jack_z']:.1f} mm; "
          f"body {L:.1f} x {W:.1f} mm, {d['Wr']:.1f} wide behind the core")


if __name__ == "__main__":
    main()
