#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d>=3.0", "numpy", "matplotlib"]
# ///
"""Exact 2D sections of the riser under base v3 (feet at mid travel) -> riser_preview.png."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent))     # shared helpers in case/
import navigator_riser as NR  # noqa: E402
from render_preview import fill, finish  # noqa: E402

CASE, LID, CORE, RISER, CAP = "#4a7bd0", "#d08a4a", "#9e9e9e", "#2e7d32", "#b02e2e"
BOLT = "#555555"


def main():
    r, rd, p, d, core, bottom, lid, rs, cp = NR.build()
    e = (rd["e0"] + rd["e1"]) / 2
    zr = r["cap_h"] + e
    zb = zr + r["riser_h"]
    caps = None
    for x, y in rd["feet"]:
        c = cp.translate([x, y, 0])
        caps = c if caps is None else caps + c
    parts = ((caps, CAP), (rs.translate([0, 0, zr]), RISER), (bottom.translate([0, 0, zb]), CASE),
             (lid.translate([0, 0, zb]), LID), (core.translate([0, 0, zb]), CORE))
    bolt_z0 = r["cap_h"] - r["bolt_head_h"]
    bolt_z1 = r["cap_h"] + rd["bolt_l"]

    fig = plt.figure(figsize=(13, 10), dpi=110)
    gs = fig.add_gridspec(2, 3)

    ax = fig.add_subplot(gs[0, :])
    y = rd["feet"][1][1]
    for m, col in parts:
        fill(ax, m.rotate([90, 0, 0]).slice(y), col, lambda a, b: (a, -b))
    for x, _ in (rd["feet"][1], rd["feet"][3]):
        ax.add_patch(plt.Rectangle((x - 2, bolt_z0), 4, bolt_z1 - bolt_z0, fc=BOLT, ec="none", zorder=6))
    ax.axhline(0, color="#888", lw=1)
    finish(ax, f"Long section through the left feet (y = {y:.1f}); feet at mid travel, e = {e:.1f} mm",
           "x (mm)", "z (mm)")

    ax = fig.add_subplot(gs[1, 0])
    x = rd["feet"][0][0]
    for m, col in parts:
        fill(ax, m.rotate([0, 90, 0]).slice(-x), col, lambda a, b: (b, a))
    for _, yy in rd["feet"][:2]:
        ax.add_patch(plt.Rectangle((yy - 2, bolt_z0), 4, bolt_z1 - bolt_z0, fc=BOLT, ec="none", zorder=6))
    ax.axhline(0, color="#888", lw=1)
    finish(ax, f"Cross-section at the front feet (x = {x:.1f})", "y (mm)", "z (mm)")

    ax = fig.add_subplot(gs[1, 1:])
    fill(ax, rs.project(), RISER)
    fill(ax, rs.slice(r["riser_h"] + 0.3), "#1b5e20")
    for xx, yy in rd["feet"]:
        ax.add_patch(plt.Circle((xx, yy), r["cap_d"] / 2, fc="none", ec=CAP, lw=1.2, ls="--", zorder=6))
    finish(ax, "Top view: riser (dark: lip and pegs; dashed: caps)", "x (mm)", "y (mm)")

    crown = d["core_top"]
    fig.suptitle(f"Navigator base v3 riser: {r['riser_h']:.0f} mm block on 4 M4 feet (M4 × {rd['bolt_l']} bolts)\n"
                 f"lift {rd['lift0']:.1f}–{rd['lift1']:.1f} mm, ball crown {crown + rd['lift0']:.1f}–"
                 f"{crown + rd['lift1']:.1f} mm", fontsize=12)
    fig.tight_layout()
    out = HERE / "riser_preview.png"
    fig.savefig(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
