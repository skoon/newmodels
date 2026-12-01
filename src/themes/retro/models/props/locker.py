"""Locker: a wall-mounted pair of tall hull lockers with vent slits, handles and a hazard kick plate.

The back sits flush on the +Y cell edge (y = 31); placement shifts it onto the wall face.
"""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("locker", "station", "props", footprint_cells=(1, 1), mount="wall")
LO_X, HI_X = -14, 13
BACK = HALF_CELL - 1
FRONT = BACK - 15
TOP = 83
DOORS = ((LO_X + 2, -2), (1, HI_X - 2))  # x span of each door


def _door(g: VoxelGrid, x0: int, x1: int, handle_x: int) -> None:
    for z in range(70, 79, 3):
        g.recolor_box((x0 + 1, FRONT, z), (x1 - 1, FRONT, z), "subfloor")
    g.fill_box((handle_x, FRONT - 1, 38), (handle_x, FRONT - 1, 46), "steel")
    g.recolor_box((x0 + 1, FRONT, 60), (x1 - 1, FRONT, 62), "rust_dark")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((LO_X, FRONT, 0), (HI_X, BACK, TOP), "hull")
    g.recolor_box((LO_X, FRONT, 0), (HI_X, BACK, 2), "hazard_black")
    g.recolor_box((LO_X, FRONT, TOP), (HI_X, BACK, TOP), "hull_dark")
    g.recolor_box((-1, FRONT, 3), (0, FRONT, TOP - 1), "hull_dark")  # door seam
    (lx0, lx1), (rx0, rx1) = DOORS
    _door(g, lx0, lx1, lx1 - 1)
    _door(g, rx0, rx1, rx0 + 1)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False)
