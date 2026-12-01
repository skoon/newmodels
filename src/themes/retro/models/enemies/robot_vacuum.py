"""Robot vacuum: a squat round cleaner with a front bumper ring, a brush underneath and one status light."""

from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec, Vec3

INFO = AssetInfo("robot_vacuum", "station", "enemies", footprint_cells=(1, 1), rig="wheeled")

RADIUS = 13  # the shell; the bumper sits just outside it
BODY_Z = (2, 9)
BUMPER_Z = (3, 7)
# the vacuum faces -Y, so the bumper wraps the front half


def _r2(x: int, y: int) -> float:
    return (x + 0.5) ** 2 + (y + 0.5) ** 2


def _body() -> VoxelGrid:
    g = VoxelGrid()
    z0, z1 = BODY_Z
    for x in range(-RADIUS, RADIUS):
        for y in range(-RADIUS, RADIUS):
            r2 = _r2(x, y)
            if r2 > RADIUS**2:
                continue
            g.fill_box((x, y, z0), (x, y, z0), "hull_dark")
            g.fill_box((x, y, z0 + 1), (x, y, z1 - 1), "hull")
            g.set((x, y, z1), "corp_cream" if r2 <= (RADIUS - 2) ** 2 else "hull")
    # two drive wheels peeking out under the shell
    for x0 in (-10, 8):
        g.fill_box((x0, -2, 0), (x0 + 1, 1, 1), "rubber")
    return g


def _brush() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-6, -8, 0), (5, -6, 1), "cable_black")
    g.fill_box((-9, -10, 0), (-8, -9, 0), "suit_yellow")
    return g


def _bumper() -> VoxelGrid:
    g = VoxelGrid()
    z0, z1 = BUMPER_Z
    outer = (RADIUS + 2) ** 2
    for x in range(-RADIUS - 2, RADIUS + 2):
        for y in range(-RADIUS - 2, 0):
            if RADIUS**2 < _r2(x, y) <= outer:
                g.fill_box((x, y, z0), (x, y, z1), "rubber")
    return g


def _light() -> VoxelGrid:
    g = VoxelGrid()
    z = BODY_Z[1] + 1
    g.fill_box((-2, -6, z), (1, -3, z), "bezel")
    g.fill_box((-1, -5, z + 1), (0, -4, z + 1), "led_green")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    return {"body": _body(), "brush": _brush(), "bumper": _bumper(), "light": _light()}


def build() -> list[ModelSpec]:
    pivots: dict[str, Vec3] = {
        "body": (0.0, 0.0, 5.0),
        "brush": (-0.5, -7.0, 1.0),
        "bumper": (0.0, 0.0, 5.0),
        "light": (-0.5, -4.5, 10.5),
    }
    parents: dict[str, str | None] = {"body": None, "brush": "body", "bumper": "body", "light": "body"}
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots=pivots,
        parents=parents,
    )
