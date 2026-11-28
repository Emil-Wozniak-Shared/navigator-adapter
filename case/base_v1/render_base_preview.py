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
import navigator_base as B  # noqa: E402
from render_preview import fill, board, finish  # noqa: E402

CASE, LID, CORE = "#4a7bd0", "#d08a4a", "#9e9e9e"


def main():
    p, d, core, bottom, lid = B.build()
    yC, H = d["yC"], d["H"]
    flip = lambda x, y: (x, -y)

    fig, axs = plt.subplots(3, 1, figsize=(15, 13), dpi=110)

    ax = axs[0]
    fill(ax, bottom.slice(p["floor"] + 0.8), CASE)
    fill(ax, core.slice(p["floor"] + 3), CORE)
    tx = d["part_x"] + p["trrs_end_wall"] + p["fit"]
    board(ax, tx, yC - p["trrs_w"] / 2, p["trrs_l"], p["trrs_w"], "TRRS\nbreakout")
    px = d["total_l"] - (d["pill_x0"] + p["pill_l"])
    board(ax, px, yC - p["pill_w"] / 2, p["pill_l"], p["pill_w"], "BlackPill   (USB-C →)")
    ax.text((d["bay_x0"] + d["part_x"]) / 2, yC, "cable bay", ha="center", va="center", fontsize=9)
    finish(ax, "Top section at z = 2.4: grey = Navigator core (ZSA model), blue = body", "x (mm)", "y (mm)")

    ax = axs[1]
    for m, col in ((bottom, CASE), (lid, LID), (core, CORE)):
        fill(ax, m.rotate([90, 0, 0]).slice(yC), col, flip)
    finish(ax, "Long section on the centreline (core cut through the ball cup)", "x (mm)", "z (mm)")

    ax = axs[2]
    fill(ax, bottom.project(), CASE)
    fill(ax, lid.slice(H + p["lid_t"] / 2), LID)
    fill(ax, core.slice(20), CORE)
    for pin, what, dx, dy in p["base_buttons"]:
        x, y = d["bay_x0"] + dx, yC + dy
        ax.annotate(f"{pin}\n{what}", (x, y), (x + (14 if dx > 10 else 3), y + (6 if dy > 0 else -9)),
                    fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5))
    finish(ax, "Top view: lid on, core crown (z = 20); buttons right behind the ball", "x (mm)", "y (mm)")

    fig.suptitle(f"Navigator standalone base: {d['total_l']:.0f} × {d['Wc']:.1f} mm, body {H + p['lid_t']:.1f} mm tall, "
                 f"core top {core.bounding_box()[5]:.1f} mm", fontsize=12)
    fig.tight_layout()
    out = HERE / "base_preview.png"
    fig.savefig(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
