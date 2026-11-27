"""Spider drone: a small hull cube on four thin splayed legs, one big red optic and an antenna."""

from math import ceil, dist

from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3

INFO = AssetInfo("spider_drone", "station", "enemies", footprint_cells=(1, 1), rig="multileg")

HALF = 10  # body spans -10..9 on x and y
BODY_Z = (11, 24)  # 14 tall, centred near z 18
EYE_Z = (15, 20)
HIP_Z = 16.0
KNEE_RISE = 10.0
KNEE_OUT = 7.0
FOOT_OUT = 5.0
THICK = 2
# corner -> (sign x, sign y); the drone faces -Y, so front is -y and left is +x
CORNERS: dict[str, tuple[int, int]] = {"fl": (1, -1), "fr": (-1, -1), "bl": (1, 1), "br": (-1, 1)}


def _hip(corner: str) -> Vec3:
    sx, sy = CORNERS[corner]
    return (float(sx * HALF), float(sy * HALF), HIP_Z)


def _knee(corner: str) -> Vec3:
    sx, sy = CORNERS[corner]
    hx, hy, hz = _hip(corner)
    return (hx + sx * KNEE_OUT, hy + sy * KNEE_OUT, hz + KNEE_RISE)


def _foot(corner: str) -> Vec3:
    sx, sy = CORNERS[corner]
    kx, ky, _ = _knee(corner)
    return (kx + sx * FOOT_OUT, ky + sy * FOOT_OUT, 0.0)


def _segment(a: Vec3, b: Vec3, key: str, taken: set[tuple[int, int, int]]) -> VoxelGrid:
    """A THICK x THICK voxel strut from corner-space point ``a`` to ``b``, skipping taken voxels."""
    grid = VoxelGrid()
    steps = max(1, ceil(dist(a, b) * 2))
    for i in range(steps + 1):
        t = i / steps
        px, py, pz = (a[k] + (b[k] - a[k]) * t for k in range(3))
        x0, y0 = round(px - THICK / 2), round(py - THICK / 2)
        z0 = max(0, round(pz - THICK / 2))
        for x in range(x0, x0 + THICK):
            for y in range(y0, y0 + THICK):
                for z in range(z0, z0 + THICK):
                    if (x, y, z) not in taken:
                        grid.set((x, y, z), key)
    return grid


def _body() -> VoxelGrid:
    g = VoxelGrid()
    z0, z1 = BODY_Z
    g.fill_box((-HALF, -HALF, z0), (HALF - 1, HALF - 1, z1), "hull")
    g.fill_box((-HALF, -HALF, z0), (HALF - 1, HALF - 1, z0 + 1), "hull_dark")
    g.fill_box((-HALF + 2, -HALF + 2, z1), (HALF - 3, HALF - 3, z1), "hull_dark")
    # the optic: a dark bezel ring standing proud of the front with a big red lens
    e0, e1 = EYE_Z
    g.fill_box((-4, -HALF - 1, e0 - 1), (3, -HALF - 1, e1 + 1), "bezel")
    g.fill_box((-3, -HALF - 2, e0), (2, -HALF - 1, e1), "eye_red")
    # antenna with a tip
    g.fill_box((5, 5, z1 + 1), (5, 5, z1 + 5), "steel")
    g.fill_box((5, 5, z1 + 6), (5, 5, z1 + 6), "led_red")
    for cx, cy in ((-HALF, -HALF), (HALF - 1, -HALF), (-HALF, HALF - 1), (HALF - 1, HALF - 1)):
        g.fill_box((cx, cy, z0 + 3), (cx, cy, z1 - 3), "rust_dark")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    body = _body()
    parts: dict[str, VoxelGrid] = {"body": body}
    taken = {pos for pos, _ in body.items()}
    for corner in CORNERS:
        upper = _segment(_hip(corner), _knee(corner), "rust_dark", taken)
        taken |= {pos for pos, _ in upper.items()}
        lower = _segment(_knee(corner), _foot(corner), "rust_dark", taken)
        taken |= {pos for pos, _ in lower.items()}
        lower.fill_box(*_foot_pad(corner), "hull_dark")
        taken |= {pos for pos, _ in lower.items()}
        parts[f"leg_{corner}_upper"] = upper
        parts[f"leg_{corner}_lower"] = lower
    return parts


def _foot_pad(corner: str) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    """A 4x4 dark pad under the foot."""
    fx, fy, _ = _foot(corner)
    return (round(fx) - 2, round(fy) - 2, 0), (round(fx) + 1, round(fy) + 1, 0)


def build() -> list[ModelSpec]:
    pivots: dict[str, Vec3] = {"body": (0.0, 0.0, 18.0)}
    parents: dict[str, str | None] = {"body": None}
    for corner in CORNERS:
        pivots[f"leg_{corner}_upper"] = _hip(corner)
        pivots[f"leg_{corner}_lower"] = _knee(corner)
        parents[f"leg_{corner}_upper"] = "body"
        parents[f"leg_{corner}_lower"] = f"leg_{corner}_upper"
    muzzle = Marker("muzzle", (0.0, float(-HALF - 3), 18.0), parent="body")
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots=pivots,
        parents=parents,
        markers=(muzzle,),
    )
