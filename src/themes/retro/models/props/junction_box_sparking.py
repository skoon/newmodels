"""Wall junction box with its door hanging open and a live arc jumping inside."""

from themes.retro.conventions import HALF_CELL
from themes.retro.derelict import derelict_variants
from themes.retro.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

BACK = HALF_CELL - 1  # 31: flush with the wall face
FRONT = BACK - 9
INFO = AssetInfo(
    "junction_box_sparking",
    "derelict",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    lights=(LightSpec("light_spark", PALETTE["spark_white"].hex, 1.2, 2.0),),
)
MARKERS = (Marker("light_spark", (0.0, float(FRONT - 2), 60.0)),)
LO_X, HI_X, LO_Z, HI_Z = -14, 14, 40, 80
ARC_X = (0, 2, -1, 3, 0, -2, 1, 3, 0, 2)  # x of each arc step, bottom to top


def _box(grid: VoxelGrid) -> None:
    grid.fill_box((LO_X, FRONT, LO_Z), (HI_X, BACK, HI_Z), "dhull")
    grid.clear_box((LO_X + 3, FRONT, LO_Z + 3), (HI_X - 3, BACK - 3, HI_Z - 3))
    grid.fill_box((LO_X + 3, BACK - 3, LO_Z + 3), (HI_X - 3, BACK - 3, HI_Z - 3), "bezel")
    grid.fill_box((LO_X, FRONT, LO_Z), (HI_X, FRONT, LO_Z + 1), "rust")


def _conduit(grid: VoxelGrid) -> None:
    """A feed pipe running down the wall to the floor."""
    grid.fill_box((-9, BACK - 2, 0), (-7, BACK, LO_Z - 1), "steel_dark")
    grid.fill_box((-10, BACK - 3, 0), (-6, BACK - 3, 2), "rust")


def _door(grid: VoxelGrid) -> None:
    """Hinged on the +X edge and swung out forward, hanging a little off true."""
    for i, y in enumerate(range(FRONT, FRONT - 11, -1)):
        x = HI_X + 1 + i // 3
        grid.fill_box((x, y, LO_Z), (x + 1, y, HI_Z - i // 2), "dhull")
    grid.fill_box((HI_X + 1, FRONT, LO_Z), (HI_X + 1, FRONT, HI_Z), "steel_dark")


def _wiring(grid: VoxelGrid) -> None:
    y = BACK - 4
    for x, key in ((-8, "cable_red"), (-4, "cable_yellow"), (4, "cable_black"), (8, "cable_red")):
        grid.fill_box((x, y, LO_Z + 4), (x, y, LO_Z + 14), key)
        grid.fill_box((x, y, HI_Z - 14), (x, y, HI_Z - 4), key)
    grid.fill_box((-2, y, LO_Z + 15), (2, y, LO_Z + 17), "steel")
    grid.fill_box((-2, y, HI_Z - 17), (2, y, HI_Z - 15), "steel")


def _arc(grid: VoxelGrid) -> None:
    y = BACK - 5
    z0 = LO_Z + 18
    for i, x in enumerate(ARC_X):
        grid.fill_box((x, y, z0 + i * 2), (x, y, z0 + i * 2 + 1), "spark_white")
        if i:
            lo, hi = sorted((ARC_X[i - 1], x))
            grid.fill_box((lo, y, z0 + i * 2), (hi, y, z0 + i * 2), "spark_white")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _box(grid)
    _conduit(grid)
    _wiring(grid)
    _arc(grid)
    _door(grid)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
