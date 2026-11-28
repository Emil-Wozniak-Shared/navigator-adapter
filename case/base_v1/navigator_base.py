#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy"]
# ///
"""
BASE V1 (superseded by ../base_v2): inline layout, 171 mm long. Kept for reference.

Standalone trackball body: Navigator core pocket + cable bay + adapter electronics, inline.

    uv run case/base_v1/navigator_base.py   # -> case/base_v1/stl/base_*.stl
    uv run case/base_v1/navigator_base.py --list   # parameters + derived sizes

Top view (x →):

    ┌───────────┬───────────┬──────────────────────────┐
    │  ╭─────╮  │  cable    │ [jack] TRRS │ BlackPill   │◄ USB-C
    │ │ core  │►│  bay      │             │             │
    │  ╰─────╯  │  (lid)    │                           │
    └───────────┴───────────┴──────────────────────────┘

The pocket is cut from the core's real outline, taken from ZSA's Navigator design
bundle (https://www.zsa.io/navigator). The bundle is downloaded to case/vendor/ on
first run and is not committed. The core's flat face, where its TRRS jacks are, opens
into the cable bay. A short TRRS cable goes from the core into the adapter's breakout
jack, which faces the bay through the partition wall. The adapter tray and lid are the
ones from adapter_case.py, turned around so that USB-C comes out at the back.

Parts (print without supports):
  base_bottom.stl    one-piece body: core pocket, cable bay, electronics tray
  base_lid.stl       lid over bay + electronics (flipped: flat top on the bed)
  key_plunger.stl    same as for the small case (from adapter_case.py)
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
    bay_l=40.0,           # cable bay length (straight plug ~25 mm + 90° plug ~15 mm)
    stop_h=1.5,           # low bar in front of the core's flat face: keeps it in the pocket
    stop_t=1.6,
    fillet=3.0,           # rounding of the body outline
    feet=True, foot_d=8.5, foot_depth=0.8,   # recesses for stick-on rubber feet
    # Buttons on the bay lid, right behind the ball: (pin, action, dx from the core face, dy
    # from the centreline). +y is the user's left when the ball is nearest to you.
    # The centre strip stays free: the core's TRRS plug comes out there.
    base_buttons=(
        ("B15", "left click",   7.0, 16.0),
        ("B12", "right click",  7.0, -16.0),
        ("B13", "middle click", 19.0, 13.0),
        ("B14", "drag-scroll",  19.0, -13.0),
    ),
    wire_notch=(8.0, 5.0, 3.0),   # partition notch for button wires: y offset, width, depth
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
    d = A.derived(p)                                  # tray sizes (out_l, out_w, out_h, ...)
    bb = core_placed.bounding_box()
    d["H"] = d["out_h"]                               # common body height (= tray height)
    d["pocket_depth"] = d["H"] - p["floor"]
    d["core_x0"], d["core_x1"] = bb[0], bb[3]         # x1 = flat face
    d["Wc"] = (bb[4] - bb[1]) + 2 * (p["core_clear"] + p["core_wall"])
    d["yC"] = d["Wc"] / 2
    d["bay_x0"] = d["core_x1"] + p["core_clear"]      # bay starts at the core face
    d["part_x"] = d["bay_x0"] + p["bay_l"]            # partition = tray's jack end wall
    d["tray_dx"] = d["part_x"] + d["out_l"]           # mirror(x) then translate by this
    d["tray_dy"] = d["yC"] - d["out_w"] / 2
    d["total_l"] = d["part_x"] + d["out_l"]
    return d


def place_tray_part(m, d):
    return m.mirror([1, 0, 0]).translate([d["tray_dx"], d["tray_dy"], 0])


# ---------------------------------------------------------------- body outline
def outline(p, d, core_placed):
    core_fp = core_placed.trim_by_plane([0, 0, -1], -(p["floor"] + d["pocket_depth"])).project()
    core_part = core_fp.offset(p["core_clear"] + p["core_wall"], JoinType.Round)
    bay = (rect(d["core_x1"] - 12, d["yC"] - d["Wc"] / 2, d["bay_x0"] + 8, d["yC"] + d["Wc"] / 2)
           + rect(d["part_x"], d["yC"] - d["out_w"] / 2, d["part_x"] + 1, d["yC"] + d["out_w"] / 2)).hull()
    tray = rect(d["part_x"], d["yC"] - d["out_w"] / 2, d["total_l"], d["yC"] + d["out_w"] / 2)
    return smooth(core_part + bay, p["fillet"]) + tray, core_fp


# ---------------------------------------------------------------- parts
def base_bottom(p, d, core_placed):
    H = d["H"]
    full, core_fp = outline(p, d, core_placed)
    r = p["corner_r"]
    front = (full ^ rect(-1, -1, d["part_x"] + r, d["Wc"] + 1)).extrude(H)

    # core pocket (the core's own footprint + clearance), open on top
    front -= (core_fp.offset(p["core_clear"], JoinType.Round).extrude(H + 2)
              .translate([0, 0, p["floor"]]))
    # cable bay: inside of the outline between core face and partition
    inner = full.offset(-p["wall"], JoinType.Round)
    bay_cs = inner ^ rect(d["core_x1"] - 6, -1, d["part_x"], d["Wc"] + 1)
    front -= bay_cs.extrude(H + 2).translate([0, 0, p["floor"]])
    # where the tray overlaps, clear its cavity (the tray adds its own features back)
    t_in = d["in_w"] / 2
    front -= A.box(d["part_x"] + p["trrs_end_wall"], d["yC"] - t_in, p["floor"],
                   d["part_x"] + r + 2, d["yC"] + t_in, H + 2)

    # low stop bar in front of the core's flat face
    front += A.box(d["core_x1"] + p["core_clear"], d["yC"] - 13, p["floor"] - 0.01,
                   d["core_x1"] + p["core_clear"] + p["stop_t"], d["yC"] + 13, p["floor"] + p["stop_h"])

    tray = place_tray_part(A.bottom(p, A.derived(p)), d)
    body = front + tray

    # re-cut the jack hole through the partition (the front solid overlapped it)
    jz = d["trrs_z0"] + p["trrs_t"] + p["trrs_jack_z"]
    body -= A.cyl_x(d["part_x"] - 1, d["yC"] - p["trrs_jack_y"], jz, p["trrs_end_wall"] + 2, p["trrs_hole_d"])

    ny, nw, nd = p["wire_notch"]
    body -= A.box(d["part_x"] - 1, d["yC"] + ny - nw / 2, H - nd, d["part_x"] + p["trrs_end_wall"] + 1,
                  d["yC"] + ny + nw / 2, H + 1)

    if p["feet"]:
        fr = p["foot_d"] / 2 + 3
        cx = (d["core_x0"] + d["core_x1"]) / 2
        spots = [(cx - 8, d["yC"] - d["Wc"] / 2 + fr), (cx - 8, d["yC"] + d["Wc"] / 2 - fr),
                 (d["total_l"] - fr - 1, d["yC"] - d["out_w"] / 2 + fr - 1),
                 (d["total_l"] - fr - 1, d["yC"] + d["out_w"] / 2 - fr + 1)]
        for x, y in spots:
            body -= A.cyl_z(x, y, -1, p["foot_depth"] + 1, p["foot_d"])
    return body


def base_lid(p, d, core_placed):
    H = d["H"]
    full, _ = outline(p, d, core_placed)
    r = p["corner_r"]
    # plate over the bay, up to (and overlapping) the tray lid
    plate_cs = full ^ rect(d["bay_x0"], -1, d["part_x"] + r + 1, d["Wc"] + 1)
    plate = plate_cs.extrude(p["lid_t"]).translate([0, 0, H])
    # lip along the bay's side walls only (not at the core face, not near the jack)
    f = p["lid_fit"]
    ring = (full.offset(-p["wall"] - f, JoinType.Round)
            - full.offset(-p["wall"] - f - 1.2, JoinType.Round))
    ring ^= rect(d["bay_x0"] + 4, -1, d["part_x"] - 4, d["Wc"] + 1)
    lip = ring.extrude(p["lid_lip_h"]).translate([0, 0, H - p["lid_lip_h"]])
    # the tray lid without its own button sockets (they move to the bay, near the ball)
    tray_lid = place_tray_part(A.lid(dict(p, ext_buttons=False), A.derived(p)), d)
    lid = plate + lip + tray_lid
    # let the button wires pass the tray lid's lip behind the partition notch
    lid -= A.box(d["part_x"], d["yC"] - 14, H - p["lid_lip_h"] - 1, d["part_x"] + 4, d["yC"] + 14, H)

    s = p["tact_body"]
    for _pin, _what, dx, dy in p["base_buttons"]:
        x, y = d["bay_x0"] + dx, d["yC"] + dy
        sock_o = A.box(x - s / 2 - 1, y - s / 2 - 1, H - p["tact_socket_depth"], x + s / 2 + 1, y + s / 2 + 1, H + 0.01)
        sock_i = A.box(x - s / 2, y - s / 2, H - p["tact_socket_depth"] - 1, x + s / 2, y + s / 2, H + 0.02)
        lid = lid + (sock_o - sock_i)
        lid -= A.cyl_z(x, y, H - 1, p["lid_t"] + 2, p["tact_stem_d"])
    return lid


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
    lid_print = lid.mirror([0, 0, 1]).translate([0, 0, d["H"] + p["lid_t"]])
    parts = {"base_bottom": bottom, "base_lid": lid_print,
             "base_assembly_preview": bottom + lid}
    for name, m in parts.items():
        if m.status().name != "NoError" or m.is_empty():
            sys.exit(f"{name}: invalid geometry ({m.status()})")
        A.write_stl(m, out / f"{name}.stl")
        bb = m.bounding_box()
        print(f"{name:22s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm"
              f"  vol {m.volume()/1000:5.1f} cm³  -> stl/{name}.stl")
    # does the core fit?  (clearance check: core must not intersect the body)
    hit = (core ^ bottom).volume()
    print(f"core/body overlap: {hit:.3f} mm³ {'OK' if hit < 0.5 else 'COLLISION'}")
    print(f"core top {core.bounding_box()[5]:.1f} mm above the desk; rest of the body {d['H'] + p['lid_t']:.1f} mm")


if __name__ == "__main__":
    main()
