#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy", "matplotlib"]
# ///
"""Exact 2D sections of the integrated base, with the Navigator core overlaid -> base_preview.png (next to this script)."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent))     # shared helpers in case/
import adapter_case as A  # noqa: E402
import navigator_base as B  # noqa: E402
from render_preview import fill, board, finish  # noqa: E402

CASE, LID, CORE = "#4a7bd0", "#d08a4a", "#9e9e9e"


def main():
    p, d, core, bottom, lid = B.build()
    yC, Hr = d["yC"], d["Hr"]
    flip = lambda x, y: (x, -y)
    hw, tw = p["pill_w"] / 2, p["trrs_w"] / 2
    pcb = A.box(d["px0"], yC - hw, d["pill_z0"], d["px1"], yC + hw, d["pill_top"])
    hit = (pcb ^ bottom).volume()
    print(f"BlackPill PCB/body overlap {hit:.3f} mm³ {'OK' if hit < 0.05 else 'COLLISION'}")

    fig = plt.figure(figsize=(13, 15), dpi=110)
    gs = fig.add_gridspec(3, 3)
    ax = fig.add_subplot(gs[0, :])
    fill(ax, bottom.slice(p["floor"] + 0.8), CASE)
    fill(ax, bottom.slice(d["pill_top"] + 0.6), "#2f5aa8")
    fill(ax, core.slice(p["floor"] + 3), CORE)
    board(ax, d["px0"], yC - hw, p["pill_l"], p["pill_w"], "")
    ax.text(d["px1"] - 12, yC, "BlackPill\n(floor)\nUSB-C →", ha="center", va="center", fontsize=7, color="#2e7d32")
    board(ax, d["jx"], yC - tw, p["trrs_l"], p["trrs_w"], "TRRS\n(under lid)", color="#b02e2e")
    ax.text((d["bay_x0"] + d["cradle_x0"]) / 2 - 6, yC, "cable bay", ha="center", va="center", fontsize=9)
    finish(ax, "Top section at z = 2.4 (dark: snap tabs, guides and ledges above the PCB)", "x (mm)", "y (mm)")

    ax = fig.add_subplot(gs[1, :])
    for m, col in ((bottom, CASE), (lid, LID), (core, CORE)):
        fill(ax, m.rotate([90, 0, 0]).slice(yC), col, flip)
    board(ax, d["px0"], d["pill_z0"], p["pill_l"], p["pill_t"], "")
    ax.text(d["px0"] + 30, d["pill_z0"] - 1.0, "BlackPill", ha="center", va="top", fontsize=7, color="#2e7d32")
    board(ax, d["jx"], d["trrs_pcb_bot"], p["trrs_l"], p["trrs_t"], "", color="#b02e2e")
    board(ax, d["jx"], d["trrs_pcb_top"], 12, p["trrs_jack_h"], "jack", color="#b02e2e")
    finish(ax, "Long section on the centreline: BlackPill on the floor, breakout clipped under the lid",
           "x (mm)", "z (mm)")

    ax = fig.add_subplot(gs[2, 0])
    xm = d["jx"] + p["trrs_l"] / 2
    for m, col in ((bottom, CASE), (lid, LID)):
        fill(ax, m.rotate([0, 90, 0]).slice(-xm), col, lambda a, b: (b, a))
    board(ax, yC - hw, d["pill_z0"], p["pill_w"], p["pill_t"], "")
    board(ax, yC - tw, d["trrs_pcb_bot"], p["trrs_w"], p["trrs_t"], "", color="#b02e2e")
    finish(ax, "Cross-section through the hooks", "y (mm)", "z (mm)")

    ax = fig.add_subplot(gs[2, 1:])
    fill(ax, bottom.project(), CASE)
    fill(ax, lid.slice(Hr + p["lid_t"] / 2), LID)
    fill(ax, core.slice(20), CORE)
    for pin, what, dx, dy in p["base_buttons"]:
        x, y = d["bay_x0"] + dx, yC + dy
        ax.annotate(f"{pin}\n{what}", (x, y), (x + (8 if dx > 10 else -6), y + (9 if dy > 0 else -14)),
                    fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5))
    finish(ax, f"Top view: lid on (buttons at z = {Hr + p['lid_t']:.1f})", "x (mm)", "y (mm)")

    fig.suptitle(f"Navigator standalone base: {d['total_l']:.0f} mm long; ball {d['Wc']:.1f}, bay {p['bay_w']:.0f}, box {d['Ws']:.1f} mm wide; "
                 f"{Hr + p['lid_t']:.1f} mm tall behind the core, core top {d['core_top']:.1f} mm", fontsize=12)
    fig.tight_layout()
    out = HERE / "base_preview.png"
    fig.savefig(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
