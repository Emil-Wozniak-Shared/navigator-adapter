# Standalone base — v1 (superseded)

> [!NOTE]
> Kept for reference. **Print [v3](../base_v3/README.md) instead**: v1 is 171 mm long, its
> boards are held only by tape, and its buttons sit low (12 mm). The STLs and preview here
> are exactly the ones from commit 2914365 (the scripts only got path fixes).

![Base sections](base_preview.png)

```sh
uv run case/base_v1/navigator_base.py        # -> stl/base_bottom.stl, stl/base_lid.stl
uv run case/base_v1/render_base_preview.py   # -> base_preview.png
```

The first run downloads ZSA's Navigator design bundle (STL/Parasolid, from
<https://www.zsa.io/navigator>) to `case/vendor/` (git-ignored). The core pocket is
cut from the core's **real outline** with 0.3 mm clearance (`core_clear`). The script
checks that the core doesn't collide with the body.

Size: **171 × 49.5 mm**. The body is 12 mm tall; the core stands 28.5 mm above the desk.

| File | Print | Notes |
| --- | --- | --- |
| `base_bottom.stl` | open side up | core pocket, cable bay, electronics tray, 4 recesses for Ø8 rubber feet |
| `base_lid.stl` | flat top on the bed | covers bay + electronics; same holes and button sockets as the small lid |
| `key_plunger.stl` | flange down | the small case's part: `../stl/key_plunger.stl` |
| `base_assembly_preview.stl` | **don't print** | for viewing |

### How the core sits

* It drops into the pocket from above, the same way it sits in ZSA's shells. Friction
  and the pocket walls (8.8 mm deep) hold it. A 1.5 mm bar on the floor in front of
  the flat face stops it sliding toward the bay.
* The core's **flat face** (where its TRRS jacks are) opens straight into the cable bay.
  The simplified ZSA model has no jack holes, so the bay is left fully open on that side.

### Buttons

The four button sockets sit on the bay lid, **right behind the ball** (about 30 mm from
its centre), two on each side. The centre strip stays free for the core's TRRS plug.
Seen with the ball nearest to you:

| Position | Pin | Action |
| --- | --- | --- |
| front-left  | B15 | left click |
| front-right | B12 | right click |
| back-left   | B13 | middle click |
| back-right  | B14 | hold = drag-scroll |

Change positions in `base_buttons`, or actions in `keymaps/default/keymap.c`. The wires go
through the notch in the top of the partition (`wire_notch`) to the BlackPill. The
onboard KEY (left click, bootmagic) is still reachable through the plunger at the back.

### Cable

You need a **short TRRS cable**, 10–15 cm. The best is ZSA's short Navigator cable:
plug its **straight end into the core** and its **angled end into the adapter's
jack**, then coil the slack in the bay (40 × ~45 mm, 8.8 mm tall). If the plugs
don't fit, raise `bay_l`.

### Parameters (in addition to the small case's)

| Parameter | What | Default |
| --- | --- | --- |
| `core_clear` | gap around the core (raise if it's too tight) | 0.3 |
| `core_wall` | wall around the core pocket | 2.0 |
| `bay_l` | cable bay length | 40 |
| `stop_h` | height of the bar in front of the core face | 1.5 |
| `feet` | recesses for rubber feet | True |

The MEASURE values from the small case (button/LED/USB/jack positions) apply here too.
