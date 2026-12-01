"""Derelict bulkhead with a live crack: a jagged line of spark-white voxels that flashes when powered."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles._wall import CORE, build_wall
from themes.retro.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

INFO = AssetInfo(
    "wall_sparking",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=("+X", "-X"),
    lights=(LightSpec("light_spark", PALETTE["spark_white"].hex, 1.2, 2.0),),
)

CRACK_Z0 = 30
CRACK_X = (-4, -2, 0, 1, 3, 2, 0, -1, 1, 3)  # x where each STEP-high section of the crack starts
STEP = 4
LIGHT_Z = CRACK_Z0 + len(CRACK_X) * STEP // 2
MARKER = Marker("light_spark", (0.0, float(-CORE - 3), float(LIGHT_Z)))


def _crack_points() -> list[tuple[int, int]]:
    """(x, z) of the zigzag crack, bottom to top: a sideways jog, then a vertical run, per section."""
    points: list[tuple[int, int]] = []
    for i, x in enumerate(CRACK_X):
        z = CRACK_Z0 + i * STEP
        nxt = CRACK_X[i + 1] if i + 1 < len(CRACK_X) else x
        sign = 1 if nxt >= x else -1
        points += [(x + j * sign, z) for j in range(abs(nxt - x) + 1)]
        points += [(nxt, z + k) for k in range(1, STEP)]
    return points


def build_clean() -> VoxelGrid:
    grid = build_wall(INFO.connects)
    for x, z in _crack_points():
        grid.fill_box((x, -CORE, z), (x, -CORE + 1, z), "spark_white")
    return recolour(grid, DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=True, markers=(MARKER,))
