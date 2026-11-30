#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy"]
# ///
"""
Height-adjustable riser for base v3: a block under the body on 4 M4 levelling feet.

    uv run case/base_v3/navigator_riser.py          # -> case/base_v3/stl/riser*.stl
    uv run case/base_v3/navigator_riser.py --list   # parameters + derived sizes

Side view (the ball is on the left):

          ╭ball╮
      ┌───┴────┴────────── base v3 (unchanged) ─────────┐
     ┌┴─────────────────────────────────────────────────┴┐ <- lip (open at the USB-C end)
     │ ▒                    riser                      ▒ │    pegs on top fit the body's
     │ ▒  <- bolt tube (travel)                        ▒ │    rubber-foot recesses
     │ █  <- M4 heat-set insert, from below            █ │
     └─┬─────────────────────────────────────────────────┬─┘
       ┃  <- M4 hex bolt                                 ┃     e = exposed bolt = adjustment
      [▓] <- knurled cap, bolt head pressed into it      [▓]
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ desk

Turning a cap screws its bolt in or out of the insert. The bolt goes up into a blind
tube, so all 4 feet stay inside the body's footprint (the 130 x 55 mm ZSA pocket).
Setting the feet differently tilts the base. Height range:

    lift = riser_h + cap_h + e,   e from e_min to e_max (printed by the script)

Parts (print without supports):
  riser.stl        bottom (insert holes) on the bed; 15 % infill is fine, >= 3 walls
  riser_cap.stl    x4, flat side on the bed, hex pocket up
  riser_assembly_preview.stl   don't print: body + lid + riser + caps at mid travel
"""
import importlib.util
import math
import sys
from pathlib import Path

from manifold3d import CrossSection, JoinType, Manifold

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))     # shared helpers in case/
import adapter_case as A  # noqa: E402

_spec = importlib.util.spec_from_file_location("base_v3", HERE / "navigator_base.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

R = dict(
    riser_h=17.0,         # riser block height (the body sits on its top)
    riser_fit=0.3,        # gap between the body and the lip (per side)
    riser_wall=2.0,       # lip wall thickness (sets the footprint: body + 2 x (fit + wall))
    riser_lip=3.0,        # lip height above the riser top
    lip_open=15.0,        # lip removed over this length at the USB-C end
    peg_clear=0.3,        # pegs: body foot recess minus this (diameter)
    peg_h=0.6,            # peg height (the recesses are foot_depth = 0.8 deep)
    # M4 heat-set insert (common size: M4 x 8.1, OD 5.6-6.0). MEASURE the one you buy.
    insert_d=5.6,         # hole for the insert
    insert_l=8.1,         # insert length (hole depth = this + 0.5)
    insert_chamfer=0.5,   # lead-in at the hole mouth (fights elephant foot)
    tube_d=4.6,           # clearance tube above the insert for the bolt
    tube_top=1.5,         # solid material left above each tube
    min_engage=8.1,       # bolt must reach this far into the riser (= through the insert)
    # M4 hex bolt (ISO 4017, fully threaded) + printed cap
    bolt_af=7.0,          # head across flats
    bolt_head_h=2.8,
    hex_fit=0.1,          # pocket = across flats + this (press fit; add a drop of CA if loose)
    cap_d=16.0,           # cap diameter (knurled)
    cap_h=5.0,            # cap height (head pocket on top, rubber foot recess below)
    knurl_n=24, knurl_d=1.6,
    foot_d=8.5, foot_depth=0.8,   # recess for a stick-on Ø8 rubber foot under each cap
    foot_inset=5.0,       # foot centre to the riser's outer edge (insert wall >= 1.6 mm)
    e_min=0.5,            # smallest gap between a cap and the riser
    bolt_lengths=(12, 16, 20, 25, 30),   # stock lengths to choose from
)


def derived(r, p, d, core):
    """Foot positions (as far out as the inserts and the pocket allow), heights and the bolt to buy."""
    rd = {}
    full, _ = B.outline(p, d, core)
    rd["outer"] = outer = full.offset(r["riser_fit"] + r["riser_wall"], JoinType.Round)
    yC = d["yC"]
    cap_max = B.POCKET[1] / 2 - r["cap_d"] / 2       # caps stay inside the pocket width

    def half_width(x):                                # riser half-width at x (about yC)
        b = (outer ^ B.rect(x - 0.05, -50, x + 0.05, d["W"] + 50)).bounds()
        return min(yC - b[1], b[3] - yC)

    cx = (d["core_x0"] + d["core_x1"]) / 2          # widest point of the core end
    xr = outer.bounds()[2] - r["foot_inset"]
    yf = min(half_width(cx) - r["foot_inset"], cap_max)
    yr = min(half_width(xr - r["insert_d"] / 2 - 1.6) - r["foot_inset"], cap_max)
    rd["feet"] = [(cx, yC - yf), (cx, yC + yf), (xr, yC - yr), (xr, yC + yr)]
    # the body's rubber-foot recesses (pegs on the riser top keep the body from sliding)
    fr = p["foot_d"] / 2 + 3
    W, yb = d["W"], d["Wr"] / 2 - fr
    rd["pegs"] = [(cx - 8, fr), (cx - 8, W - fr), (d["total_l"] - fr, yC - yb), (d["total_l"] - fr, yC + yb)]
    hole = r["insert_l"] + 0.5
    rd["tube_z1"] = r["riser_h"] - r["tube_top"]
    if rd["tube_z1"] <= hole:
        sys.exit(f"riser_h {r['riser_h']} leaves no room above the insert (needs > {hole + r['tube_top']:.1f})")
    # e (exposed bolt) limits for a bolt of length Lb (shank, head inside the cap):
    #   bolt tip in the riser = Lb - e;  min_engage <= Lb - e <= tube_z1
    best = None
    for lb in r["bolt_lengths"]:
        e0, e1 = max(r["e_min"], lb - rd["tube_z1"]), lb - r["min_engage"]
        if e1 > e0 and (best is None or e1 - e0 > best[2] - best[1] + 1e-6):
            best = (lb, e0, e1)
    if best is None:
        sys.exit("no stock bolt length fits: check riser_h, insert_l, bolt_lengths")
    rd["bolt_l"], rd["e0"], rd["e1"] = best
    rd["lift0"] = r["riser_h"] + r["cap_h"] + rd["e0"]
    rd["lift1"] = r["riser_h"] + r["cap_h"] + rd["e1"]
    rd["travel"] = rd["e1"] - rd["e0"]
    return rd


def riser(r, p, d, core, rd):
    full, _ = B.outline(p, d, core)
    seat = full.offset(r["riser_fit"], JoinType.Round)
    outer = rd["outer"]
    h = r["riser_h"]
    m = outer.extrude(h)
    lip = (outer - seat) - B.rect(d["total_l"] - r["lip_open"], -50, d["total_l"] + 50, d["W"] + 50)
    m += lip.extrude(r["riser_lip"]).translate([0, 0, h - 0.01])
    peg = p["foot_d"] - r["peg_clear"]
    hole = r["insert_l"] + 0.5
    c = r["insert_chamfer"]
    if p["feet"]:
        for x, y in rd["pegs"]:
            m += A.cyl_z(x, y, h - 0.01, r["peg_h"] + 0.01, peg)
    for x, y in rd["feet"]:
        m -= A.cyl_z(x, y, -1, hole + 1, r["insert_d"])
        m -= Manifold.cylinder(c + 1, r["insert_d"] / 2 + c + 1, r["insert_d"] / 2 - 0.01, 48).translate([x, y, -1])
        m -= A.cyl_z(x, y, hole - 0.01, rd["tube_z1"] - hole + 0.01, r["tube_d"])
    return m


def cap(r):
    k = CrossSection.circle(r["cap_d"] / 2, 96)
    for i in range(r["knurl_n"]):
        a = 2 * math.pi * i / r["knurl_n"]
        k -= CrossSection.circle(r["knurl_d"] / 2, 16).translate([r["cap_d"] / 2 * math.cos(a), r["cap_d"] / 2 * math.sin(a)])
    m = k.extrude(r["cap_h"])
    hex_r = (r["bolt_af"] + r["hex_fit"]) / 2 / math.cos(math.pi / 6)
    pocket = CrossSection.circle(hex_r, 6).extrude(r["bolt_head_h"] + 1)
    m -= pocket.translate([0, 0, r["cap_h"] - r["bolt_head_h"]])
    m -= A.cyl_z(0, 0, -1, r["foot_depth"] + 1, r["foot_d"])
    return m


def build():
    p, d, core, bottom, lid = B.build()
    r = R
    rd = derived(r, p, d, core)
    return r, rd, p, d, core, bottom, lid, riser(r, p, d, core, rd), cap(r)


def main():
    r, rd, p, d, core, bottom, lid, rs, cp = build()
    if "--list" in sys.argv:
        for k, v in {**r, **rd}.items():
            if k == "outer":
                continue
            print(f"{k:16s} {v}")
        return
    out = HERE / "stl"
    out.mkdir(exist_ok=True)
    e_mid = (rd["e0"] + rd["e1"]) / 2
    z_r = r["cap_h"] + e_mid
    caps = None
    for x, y in rd["feet"]:
        c = cp.translate([x, y, 0])
        caps = c if caps is None else caps + c
    assembly = caps + rs.translate([0, 0, z_r]) + (bottom + lid).translate([0, 0, z_r + r["riser_h"]])
    parts = {"riser": rs, "riser_cap": cp, "riser_assembly_preview": assembly}
    for name, m in parts.items():
        if m.status().name != "NoError" or m.is_empty():
            sys.exit(f"{name}: invalid geometry ({m.status()})")
        A.write_stl(m, out / f"{name}.stl")
        bb = m.bounding_box()
        print(f"{name:24s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm"
              f"  vol {m.volume()/1000:5.1f} cm³  -> stl/{name}.stl")

    # ---- checks
    bb = rs.bounding_box()
    L, W = bb[3] - bb[0], bb[4] - bb[1]
    fits = L <= B.POCKET[0] and W <= B.POCKET[1]
    print(f"riser footprint {L:.1f} x {W:.1f} mm vs pocket {B.POCKET[0]:.0f} x {B.POCKET[1]:.0f}: "
          f"{'OK' if fits else 'TOO BIG'}")
    outer = rd["outer"]
    caps_fp = None
    for x, y in rd["feet"]:
        boss = CrossSection.circle(r["insert_d"] / 2 + 1.6, 48).translate([x, y])
        if (boss - outer).area() > 0.01:
            print(f"WARNING: insert at ({x:.1f}, {y:.1f}) has < 1.6 mm wall to the riser's edge")
        c = CrossSection.circle(r["cap_d"] / 2, 48).translate([x, y])
        caps_fp = c if caps_fp is None else caps_fp + c
    cb = (outer + caps_fp).bounds()
    cl, cw = cb[2] - cb[0], cb[3] - cb[1]
    if cl > B.POCKET[0] or cw > B.POCKET[1]:
        print(f"WARNING: with the caps the footprint is {cl:.1f} x {cw:.1f} mm, over the pocket")
    hit = (rs.translate([0, 0, z_r]) ^ bottom.translate([0, 0, z_r + r["riser_h"]])).volume()
    print(f"riser/body overlap: {hit:.3f} mm³ {'OK' if hit < 0.5 else 'COLLISION (pegs vs foot recesses?)'}")
    print(f"bolt: M4 x {rd['bolt_l']} hex (ISO 4017), exposed e {rd['e0']:.1f}-{rd['e1']:.1f} mm "
          f"(travel {rd['travel']:.1f})")
    crown = d["core_top"]
    print(f"lift {rd['lift0']:.1f}-{rd['lift1']:.1f} mm -> ball crown {crown + rd['lift0']:.1f}-{crown + rd['lift1']:.1f} mm "
          f"(was {crown:.1f}); keycaps {d['cap_top'] + rd['lift0']:.1f}-{d['cap_top'] + rd['lift1']:.1f}")
    fy = sorted(y for _, y in rd["feet"][:2])
    half = (fy[1] - fy[0]) / 2 + r["cap_d"] / 2
    print(f"tip ratio at the ball end (crown / half stance to the caps' outer edge): "
          f"{(crown + rd['lift0']) / half:.2f}-{(crown + rd['lift1']) / half:.2f} (today {crown / (d['W'] / 2):.2f})")
    fx = [x for x, _ in rd["feet"]]
    span = max(fx) - min(fx)
    print(f"tilt per mm of foot difference: {math.degrees(math.atan(1 / span)):.2f}° front/back "
          f"({span:.0f} mm apart), {math.degrees(math.atan(1 / (fy[1] - fy[0]))):.2f}° side to side")


if __name__ == "__main__":
    main()
