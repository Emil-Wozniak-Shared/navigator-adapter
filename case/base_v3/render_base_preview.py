#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy", "matplotlib"]
# ///
"""Exact 2D sections of base v3, with the Navigator core overlaid -> base_preview.png (next to this script)."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent))     # shared helpers in case/
import navigator_base as B  # noqa: E402
from render_preview import fill, board, finish  # noqa: E402

CASE, LID, CORE = "#4a7bd0", "#d08a4a", "#9e9e9e"
PILL, TRRS, CHOC = "#2e7d32", "#b02e2e", "#7a4fb0"


def choc(ax, p, d, u):
    """One Choc v1 in a lengthwise or cross section, centred at u (≈ shapes, see MEASURE)."""
    c, dt = p["choc_cut"], p["deck_top"]
    ax.add_patch(Rectangle((u - c / 2, d["choc_bot"]), c, dt - d["choc_bot"], fc="none", ec=CHOC, lw=1.2, zorder=6))
    ax.add_patch(Rectangle((u - 7.5, dt), 15, 2.8, fc="none", ec=CHOC, lw=1.2, zorder=6))
    ax.add_patch(Rectangle((u - 8.5, d["cap_top"] - 2.5), 17, 2.5, fc="#c9a9ef", ec=CHOC, lw=1, zorder=6))
    for du in (-2.5, 2.5):
        ax.plot([u + du, u + du], [d["choc_bot"], d["pin_bot"]], color=CHOC, lw=0.8, zorder=6)


def main():
    p, d, core, bottom, lid = B.build()
    yC, yP, yT = d["yC"], d["yP"], d["yT"]
    flip = lambda x, y: (x, -y)
    hw, tw = p["pill_w"] / 2, p["trrs_w"] / 2

    fig = plt.figure(figsize=(13, 17), dpi=110)
    gs = fig.add_gridspec(4, 3)

    ax = fig.add_subplot(gs[0, :])
    fill(ax, bottom.slice(p["floor"] + 0.8), CASE)
    fill(ax, bottom.slice(d["pill_top"] + 0.6), "#2f5aa8")
    fill(ax, core.slice(p["floor"] + 3), CORE)
    board(ax, d["px0"], yP - hw, p["pill_l"], p["pill_w"], "BlackPill (floor)   USB-C →")
    board(ax, d["jx"], yT - tw, p["trrs_l"], p["trrs_w"], "TRRS\nbreakout", color=TRRS)
    ax.annotate("jack", (d["jx"], yT), (d["bay_x0"] + 2, yT + 6), fontsize=7, color=TRRS,
                arrowprops=dict(arrowstyle="->", color=TRRS, lw=0.8))
    ax.text(d["bay_x0"] + p["plug_bay"] / 2, yC - 8, "plug\nbay", ha="center", va="center", fontsize=8)
    finish(ax, "Top section at z = 2.4 (dark: snap tabs, guides, ledges and back stop above the PCBs)",
           "x (mm)", "y (mm)")

    for row, (yy, label) in enumerate(((yP, "through the BlackPill and the right keys (B12, B14)"),
                                       (yT, "through the breakout and the left keys (B15, B13)")), start=1):
        ax = fig.add_subplot(gs[row, :])
        for m, col in ((bottom, CASE), (lid, LID), (core, CORE)):
            fill(ax, m.rotate([90, 0, 0]).slice(yy), col, flip)
        if yy == yP:
            board(ax, d["px0"], d["pill_z0"], p["pill_l"], p["pill_t"], "")
            ax.add_patch(Rectangle((d["px0"], d["pill_top"]), p["pill_l"], p["pill_parts_h"], fc="none",
                                   ec=PILL, lw=0.8, ls=":", zorder=5))
            ax.text(d["px0"] + 40, d["pill_z0"] - 0.8, "BlackPill (dotted: tallest parts)", ha="center",
                    va="top", fontsize=7, color=PILL)
        else:
            board(ax, d["jx"], d["trrs_z0"], p["trrs_l"], p["trrs_t"], "", color=TRRS)
            board(ax, d["jx"], d["trrs_top"], 12, 5.2, "jack", color=TRRS)
        for _pin, _w, dx, dy in p["keys"]:
            if (dy > 0) == (yy > yC):
                choc(ax, p, d, d["bay_x0"] + dx)
        ax.axhline(d["core_top"], color="#6b9e78", lw=0.8, ls="--")
        finish(ax, f"Long section {label}", "x (mm)", "z (mm)")

    ax = fig.add_subplot(gs[3, 0])
    xm = d["bay_x0"] + p["keys"][0][2]
    for m, col in ((bottom, CASE), (lid, LID)):
        fill(ax, m.rotate([0, 90, 0]).slice(-xm), col, lambda a, b: (b, a))
    board(ax, yP - hw, d["pill_z0"], p["pill_w"], p["pill_t"], "")
    board(ax, yT - tw, d["trrs_z0"], p["trrs_w"], p["trrs_t"], "", color=TRRS)
    board(ax, yT - 3.5, d["trrs_top"], 7, 5.2, "", color=TRRS)
    for _pin, _w, dx, dy in p["keys"][:2]:
        choc(ax, p, d, yC + dy)
    finish(ax, "Cross-section at the front keys", "y (mm)", "z (mm)")

    ax = fig.add_subplot(gs[3, 1:])
    fill(ax, bottom.project(), CASE)
    fill(ax, lid.slice(p["deck_top"] - 0.3), LID)
    fill(ax, core.slice(20), CORE)
    cx, cy = p["choc_cap"]
    for pin, what, dx, dy in p["keys"]:
        x, y = B.key_xy(d, dx, dy)
        ax.add_patch(Rectangle((x - cx / 2, y - cy / 2), cx, cy, fc="none", ec=CHOC, lw=1, ls="--", zorder=5))
        ax.text(x, y, f"{pin}\n{what}", ha="center", va="center", fontsize=7, zorder=6)
    finish(ax, f"Top view: deck on (dashed: keycaps, top ≈ {d['cap_top']:.1f})", "x (mm)", "y (mm)")

    bb = bottom.bounding_box()
    fig.suptitle(f"Navigator base v3: {bb[3] - bb[0]:.0f} × {bb[4] - bb[1]:.1f} mm ({d['Wr']:.1f} behind the core) (pocket {B.POCKET[0]:.0f} × "
                 f"{B.POCKET[1]:.0f})\ndeck {p['deck_top']:.0f} mm, keycaps ≈ {d['cap_top']:.1f}, "
                 f"core top {d['core_top']:.1f} mm", fontsize=12)
    fig.tight_layout()
    out = HERE / "base_preview.png"
    fig.savefig(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
