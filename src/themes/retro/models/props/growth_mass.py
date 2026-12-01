"""A wall-high mass of growth swallowing fragments of hull plate; it blocks the cell like a wall."""

import math
import random

from themes.retro.derelict import derelict_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("growth_mass", "derelict", "props", footprint_cells=(1, 1))
SEED = 6601
PEAK = 94  # top voxel; a wall is 96 tall
RX, RY = 27, 25


def _plates(grid: VoxelGrid) -> None:
    """Plate fragments standing in the growth, their edges poking out past it."""
    for z in range(0, 70):
        x = -30 + z // 7
        grid.fill_box((x, -12, z), (x + 2, 8, z), "dhull")
    for z in range(0, 52):
        x = 26 - z // 9
        grid.fill_box((x, -4, z), (x + 2, 18, z), "dhull")
    grid.fill_box((-14, -30, 0), (10, -28, 40), "dhull")


def _profile(d: float) -> int:
    """Column height at normalised distance ``d`` from the centre: a broad wall-high core tapering at the rim."""
    core = 0.7
    if d <= core:
        return PEAK
    return int(PEAK * (1 - ((d - core) / (1 - core)) ** 2))


def _mass(grid: VoxelGrid, rng: random.Random) -> None:
    for x in range(-RX, RX + 1):
        for y in range(-RY, RY + 1):
            d = math.hypot(x / RX, y / RY)
            if d >= 1:
                continue
            top = _profile(d) - rng.randint(0, 5)
            for z in range(top + 1):
                if (x, y, z) not in grid:
                    grid.set((x, y, z), "growth")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _plates(grid)
    _mass(grid, random.Random(SEED))
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
