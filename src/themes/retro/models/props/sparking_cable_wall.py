"""Torn cables hanging from a wall bracket, their severed ends spitting sparks."""

from themes.retro.conventions import HALF_CELL
from themes.retro.derelict import derelict_variants
from themes.retro.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

BACK = HALF_CELL - 1  # 31: flush with the wall face
INFO = AssetInfo(
    "sparking_cable_wall",
    "derelict",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    lights=(LightSpec("light_spark", PALETTE["spark_white"].hex, 1.2, 2.0),),
)
MARKERS = (Marker("light_spark", (0.0, float(BACK - 8), 42.0)),)
BRACKET_Z = (74, 79)
# (x, lowest z, key, y offset from the wall of the hanging run); cables sway a little as they fall
CABLES = (
    (-14, 52, "cable_black", 4),
    (-8, 40, "cable_red", 6),
    (-2, 58, "cable_yellow", 5),
    (4, 3, "cable_black", 7),
    (10, 48, "cable_red", 5),
    (15, 60, "cable_yellow", 4),
)


def _bracket(grid: VoxelGrid) -> None:
    grid.fill_box((-18, BACK - 2, BRACKET_Z[0]), (18, BACK, BRACKET_Z[1]), "dhull")
    grid.fill_box((-18, BACK - 3, BRACKET_Z[0]), (18, BACK - 3, BRACKET_Z[0] + 1), "rust")
    for x in (-16, 16):
        grid.set((x, BACK - 3, BRACKET_Z[1] - 1), "steel")


def _cable(grid: VoxelGrid, x: int, z_end: int, key: str, depth: int) -> None:
    for z in range(BRACKET_Z[0] - 1, z_end - 1, -1):
        y = BACK - depth + (1 if (BRACKET_Z[0] - z) // 6 % 2 else 0)
        grid.fill_box((x, y, z), (x + 1, y, z), key)


def _sparks(grid: VoxelGrid, x: int, z_end: int, depth: int) -> None:
    y = BACK - depth
    grid.fill_box((x, y, z_end - 2), (x + 1, y, z_end - 1), "spark_white")
    grid.set((x - 1, y, z_end - 3), "spark_white")
    grid.set((x + 2, y, z_end - 1), "spark_white")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _bracket(grid)
    for x, z_end, key, depth in CABLES:
        _cable(grid, x, z_end, key, depth)
        _sparks(grid, x, z_end, depth)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
