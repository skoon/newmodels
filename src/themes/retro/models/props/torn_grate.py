"""A floor grate ripped up and propped on its torn flange, one edge still bolted to the deck."""

import random

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("torn_grate", "derelict", "props", footprint_cells=(1, 1))
SEED = 6201
X_LO, X_HI = -20, 19
Y_LO, Y_HI = -16, 15
RISE = 30  # height of the raised edge
BAR = 2  # bars are 2 voxels wide on a 4-voxel pitch


def _is_bar(x: int, y: int) -> bool:
    return x % 4 < BAR or y % 4 < BAR


def _slab(grid: VoxelGrid, rng: random.Random) -> None:
    for y in range(Y_LO, Y_HI + 1):
        z = (y - Y_LO) * RISE // (Y_HI - Y_LO)
        for x in range(X_LO, X_HI + 1):
            torn_edge = y > Y_HI - 3 and rng.random() < 0.3
            if _is_bar(x, y) and not torn_edge:
                grid.fill_box((x, y, z), (x, y, z + 1), "grate")


def _flange(grid: VoxelGrid) -> None:
    grid.fill_box((X_LO - 2, Y_LO - 4, 0), (X_HI + 2, Y_LO - 1, 1), "dhull")
    for x in range(X_LO, X_HI, 8):
        grid.fill_box((x, Y_LO - 4, 2), (x + 1, Y_LO - 3, 3), "steel")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _slab(grid, random.Random(SEED))
    _flange(grid)
    return recolour(grid, DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
