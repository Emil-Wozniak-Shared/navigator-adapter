#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy", "matplotlib"]
# ///
"""
Draw exact 2D sections of the case model, with the boards overlaid, to docs/case_preview.png.

    uv run case/render_preview.py
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adapter_case as C  # noqa: E402

CASE, LID, PART = "#4a7bd0", "#d08a4a", "#2b2b2b"


def fill(ax, cs, color, transform=lambda x, y: (x, y)):
    """Fill a section as one compound path; contour orientation encodes holes and islands."""
    verts, codes = [], []
    for poly in cs.to_polygons():
        xs, ys = transform(poly[:, 0], poly[:, 1])
        pts = list(zip(xs, ys))
        verts += pts + [pts[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
    if verts:
        ax.add_patch(PathPatch(MPath(verts, codes), fc=color, ec="k", lw=0.5, zorder=2))


def board(ax, x0, y0, w, h, label, color="#2e7d32"):
    ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec=color, lw=1.4, ls="--", zorder=5))
    ax.text(x0 + w / 2, y0 + h / 2, label, ha="center", va="center", fontsize=7, color=color, zorder=6)


def finish(ax, title, xlabel, ylabel):
    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.margins(0.04)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.tick_params(labelsize=7)
    ax.grid(True, lw=0.3, alpha=0.5)


def main():
    p, d = C.P, C.derived(C.P)
    bottom, lid = C.bottom(p, d), C.lid(p, d)
    yc = d["out_w"] / 2
    pill_top = d["pill_z0"] + p["pill_t"]
    trrs_top = d["trrs_z0"] + p["trrs_t"]

    fig, axs = plt.subplots(3, 2, figsize=(15, 11), dpi=110,
                            gridspec_kw=dict(width_ratios=[3.3, 1]))

    # 1. Top section of the tray just above the floor: rails, pads, stops
    ax = axs[0, 0]
    fill(ax, bottom.slice(p["floor"] + 0.8), CASE)
    board(ax, d["pill_x0"], yc - p["pill_w"] / 2, p["pill_l"], p["pill_w"], "BlackPill")
    board(ax, d["trrs_x0"], yc - p["trrs_w"] / 2, p["trrs_l"], p["trrs_w"], "TRRS\nbreakout")
    finish(ax, f"Tray, section at z = {p['floor'] + 0.8:.1f} (rails, pads, stops)", "x (mm)", "y (mm)")

    # 2. Long section through the centreline (assembled)
    ax = axs[1, 0]
    flip = lambda x, y: (x, -y)  # after rotating +90° about x, section y' = -z
    for m, col in ((bottom, CASE), (lid, LID)):
        fill(ax, m.rotate([90, 0, 0]).slice(yc), col, flip)
    board(ax, d["pill_x0"], d["pill_z0"], p["pill_l"], p["pill_t"], "")
    board(ax, d["pill_x0"] - p["usb_overhang"], pill_top, 7.5, 3.2, "USB-C", PART)
    board(ax, d["trrs_x0"], d["trrs_z0"], p["trrs_l"], p["trrs_t"], "")
    board(ax, d["trrs_x1"] - 12, trrs_top, 12, 5.0, "jack", PART)
    if p["ext_buttons"]:
        for ex in p["ext_x"]:
            x = d["pill_x0"] + ex
            board(ax, x - 3, d["out_h"] - p["tact_body_h"], 6, p["tact_body_h"], "", "#8e24aa")
    finish(ax, "Long section on the centreline: dashed = boards, purple = tact switches",
           "x (mm)", "z (mm)")

    # 3. Lid from above (assembled position): holes
    ax = axs[2, 0]
    fill(ax, lid.slice(d["out_h"] + p["lid_t"] / 2), LID)
    board(ax, d["pill_x0"], yc - p["pill_w"] / 2, p["pill_l"], p["pill_w"], "")
    labels = {"led_xy": "LED", "boot0_xy": "BOOT0", "nrst_xy": "NRST", "key_xy": "KEY"}
    for k, t in labels.items():
        x, y = d["pill_x0"] + p[k][0], yc + p[k][1]
        ax.annotate(t, (x, y), (x, y + (7 if p[k][1] >= 0 else -8)), fontsize=7, ha="center",
                    arrowprops=dict(arrowstyle="-", lw=0.5))
    if p["ext_buttons"]:
        for i, ex in enumerate(p["ext_x"]):
            ax.annotate(f"B1{2 + i}", (d["pill_x0"] + ex, yc), (d["pill_x0"] + ex, yc + 8),
                        fontsize=7, ha="center", arrowprops=dict(arrowstyle="-", lw=0.5))
    finish(ax, "Lid top view (holes at MEASURE positions: verify on your board)", "x (mm)", "y (mm)")

    # 4/5. End walls (section inside each end wall), looking from outside
    endx = lambda m, x: m.rotate([0, 90, 0]).slice(-x)   # (x,y,z) -> section at given x
    to_yz = lambda a, b: (b, a)                          # polygon coords are (z, y)
    ax = axs[0, 1]
    for m, col in ((bottom, CASE), (lid, LID)):
        fill(ax, endx(m, p["wall"] / 2), col, to_yz)
    finish(ax, f"USB-C end ({p['usb_cut_w']}×{p['usb_cut_h']} opening)", "y (mm)", "z (mm)")
    ax = axs[1, 1]
    for m, col in ((bottom, CASE), (lid, LID)):
        fill(ax, endx(m, d["out_l"] - p["trrs_end_wall"] / 2), col, to_yz)
    finish(ax, f"TRRS end (Ø{p['trrs_hole_d']} jack hole)", "y (mm)", "z (mm)")

    # 6. KEY plunger
    ax = axs[2, 1]
    k = C.key_plunger(p, d)
    fill(ax, k.rotate([90, 0, 0]).slice(0), "#888", flip)
    finish(ax, "KEY plunger (side)", "x (mm)", "z (mm)")

    fig.suptitle(f"Navigator adapter case: outer {d['out_l']:.1f} × {d['out_w']:.1f} × "
                 f"{d['out_h'] + p['lid_t']:.1f} mm   (blue = tray, orange = lid)", fontsize=12)
    fig.tight_layout()
    out = HERE.parent / "docs" / "case_preview.png"
    fig.savefig(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
