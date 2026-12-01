"""Grappler (station mini-boss): a hovering weathered block with three green eyes and four cable arms with claws.

Each arm is four jointed cable segments hanging from a lower corner of the body, ending in a claw hub with two
separate jaws, so the M2c animator can swing the arms and close the claws. It idles with the arms hanging and the
claws just above the floor.
"""

from math import ceil, dist

from themes.retro.palette import PALETTE
from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec, Vec3

INFO = AssetInfo(
    "grappler",
    "station",
    "enemies",
    footprint_cells=(2, 2),
    rig="hover",
    lights=(LightSpec("light_eyes", PALETTE["eye_green"].hex, 1.2, 3.0),),
)

BODY_X = 20  # body spans -20..19 on x
BODY_Y = 16  # and -16..15 on y
BODY_Z = (56, 83)
EYE_Z = (64, 69)
EYE_XS = (-15, -3, 9)  # left edge of each 6-wide eye socket
THICK = 4
# arm -> (sign x, sign y); the Grappler faces -Y, so front is -y and its left is +x
ARMS: dict[str, tuple[int, int]] = {"fl": (1, -1), "fr": (-1, -1), "bl": (1, 1), "br": (-1, 1)}
# joint points of one arm in the (+x, +y) quadrant: shoulder under the body corner, then drooping out and down
_JOINTS: tuple[Vec3, ...] = ((16.0, 12.0, 56.0), (26.0, 20.0, 50.0), (32.0, 26.0, 38.0), (34.0, 28.0, 26.0), (34.0, 28.0, 16.0))
CLAW_TOP = 15
CLAW_HUB_Z = (11, 15)
JAW_Z = (3, 10)


def _joint(arm: str, i: int) -> Vec3:
    sx, sy = ARMS[arm]
    x, y, z = _JOINTS[i]
    return (sx * x, sy * y, z)


def _segment(a: Vec3, b: Vec3, keys: tuple[str, str], taken: set[tuple[int, int, int]]) -> VoxelGrid:
    """A THICK x THICK cable from ``a`` to ``b`` in alternating link colours, skipping taken voxels."""
    grid = VoxelGrid()
    steps = max(1, ceil(dist(a, b) * 2))
    for i in range(steps + 1):
        t = i / steps
        px, py, pz = (a[k] + (b[k] - a[k]) * t for k in range(3))
        x0, y0, z0 = round(px - THICK / 2), round(py - THICK / 2), round(pz - THICK / 2)
        key = keys[(i // 6) % 2]  # a link every few steps
        for x in range(x0, x0 + THICK):
            for y in range(y0, y0 + THICK):
                for z in range(z0, z0 + THICK):
                    if (x, y, z) not in taken and (x, y, z) not in grid:
                        grid.set((x, y, z), key)
    return grid


def _body() -> VoxelGrid:
    g = VoxelGrid()
    z0, z1 = BODY_Z
    g.fill_box((-BODY_X, -BODY_Y, z0), (BODY_X - 1, BODY_Y - 1, z1), "hull")
    g.fill_box((-BODY_X, -BODY_Y, z0), (BODY_X - 1, BODY_Y - 1, z0 + 2), "hull_dark")
    g.fill_box((-BODY_X + 3, -BODY_Y + 3, z1), (BODY_X - 4, BODY_Y - 4, z1), "hull_dark")
    for x in (-BODY_X, BODY_X - 1):  # rusted vertical edges
        for y in (-BODY_Y, BODY_Y - 1):
            g.fill_box((x, y, z0 + 3), (x, y, z1 - 1), "rust_dark")
    for side in (-1, 1):  # side pods, as in ref_scene.jpg
        x0 = BODY_X if side > 0 else -BODY_X - 5
        g.fill_box((x0, -8, 62), (x0 + 4, 7, 78), "hull")
        g.fill_box((x0, -8, 62), (x0 + 4, 7, 63), "rust")
    # three eye sockets on the front: bezel rings standing proud, green lenses in front of them
    e0, e1 = EYE_Z
    for x0 in EYE_XS:
        g.fill_box((x0, -BODY_Y - 1, e0 - 1), (x0 + 5, -BODY_Y - 1, e1 + 1), "bezel")
        g.fill_box((x0 + 1, -BODY_Y - 2, e0), (x0 + 4, -BODY_Y - 2, e1), "eye_green")
    return g


def _claw_hub(arm: str) -> VoxelGrid:
    x, y, _ = _joint(arm, 4)
    g = VoxelGrid()
    z0, z1 = CLAW_HUB_Z
    g.fill_box((round(x) - 3, round(y) - 3, z0), (round(x) + 2, round(y) + 2, z1), "steel_dark")
    return g


def _jaw(arm: str, side: int) -> VoxelGrid:
    """One claw jaw: a steel prong hanging from the hub on the ``side`` (±1 in x) that hooks in at the tip."""
    x, y, _ = _joint(arm, 4)
    cx, cy = round(x), round(y)
    g = VoxelGrid()
    z0, z1 = JAW_Z
    outer = cx + 2 if side > 0 else cx - 3
    g.fill_box((outer, cy - 1, z0 + 2), (outer, cy, z1), "steel")
    inner = cx + 1 if side > 0 else cx - 2
    g.fill_box((inner, cy - 1, z0), (inner, cy, z0 + 2), "steel")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    body = _body()
    parts: dict[str, VoxelGrid] = {"body": body}
    taken = {pos for pos, _ in body.items()}
    for arm in ARMS:
        for i in range(1, 5):
            seg = _segment(_joint(arm, i - 1), _joint(arm, i), ("cable_black", "steel_dark"), taken)
            taken |= {pos for pos, _ in seg.items()}
            parts[f"arm_{arm}_{i}"] = seg
        for name, grid in ((f"claw_{arm}", _claw_hub(arm)), (f"jaw_{arm}_l", _jaw(arm, 1)), (f"jaw_{arm}_r", _jaw(arm, -1))):
            grid = VoxelGrid({pos: key for pos, key in grid.items() if pos not in taken})
            taken |= {pos for pos, _ in grid.items()}
            parts[name] = grid
    return parts


def _rig() -> tuple[dict[str, Vec3], dict[str, str | None], tuple[Marker, ...]]:
    pivots: dict[str, Vec3] = {"body": (0.0, 0.0, float(BODY_Z[0] + 14))}
    parents: dict[str, str | None] = {"body": None}
    markers = [Marker("light_eyes", (0.0, float(-BODY_Y - 3), float(sum(EYE_Z)) / 2), parent="body")]
    for arm in ARMS:
        for i in range(1, 5):
            pivots[f"arm_{arm}_{i}"] = _joint(arm, i - 1)
            parents[f"arm_{arm}_{i}"] = "body" if i == 1 else f"arm_{arm}_{i - 1}"
        x, y, _ = _joint(arm, 4)
        pivots[f"claw_{arm}"] = (x, y, float(CLAW_TOP))
        parents[f"claw_{arm}"] = f"arm_{arm}_4"
        for jaw in ("l", "r"):
            pivots[f"jaw_{arm}_{jaw}"] = (x, y, float(CLAW_HUB_Z[0]))
            parents[f"jaw_{arm}_{jaw}"] = f"claw_{arm}"
        markers.append(Marker(f"claw_{arm}_tip", (x, y, float(JAW_Z[0])), parent=f"claw_{arm}"))
    return pivots, parents, tuple(markers)


def build() -> list[ModelSpec]:
    pivots, parents, markers = _rig()
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots=pivots,
        parents=parents,
        markers=markers,
    )
