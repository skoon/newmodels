"""Breached derelict bulkhead: a ragged hole torn clean through the wall, arms and edges intact."""

import random

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles._wall import CORE, build_wall
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("wall_breached", "derelict", "tiles", footprint_cells=(1, 1), connects=("+X", "-X"))

HOLE_X = (-14, 14)
HOLE_Z = (24, 72)
RAGGED = 4  # how far an edge may bite back from the nominal rectangle
Y_RANGE = (-CORE - 4, CORE + 3)  # also clears face detail standing proud of the wall
SEED = 31


def _hole_columns() -> set[tuple[int, int]]:
    """(x, z) cells of the opening: the rectangle with each of its four edges eaten unevenly."""
    rng = random.Random(SEED)
    x_lo, x_hi = HOLE_X
    z_lo, z_hi = HOLE_Z
    left = {z: rng.randint(0, RAGGED) for z in range(z_lo, z_hi + 1)}
    right = {z: rng.randint(0, RAGGED) for z in range(z_lo, z_hi + 1)}
    floor = {x: rng.randint(0, RAGGED) for x in range(x_lo, x_hi + 1)}
    roof = {x: rng.randint(0, RAGGED) for x in range(x_lo, x_hi + 1)}
    return {
        (x, z)
        for x in range(x_lo, x_hi + 1)
        for z in range(z_lo, z_hi + 1)
        if x_lo + left[z] <= x <= x_hi - right[z] and z_lo + floor[x] <= z <= z_hi - roof[x]
    }


def build_clean() -> VoxelGrid:
    grid = build_wall(INFO.connects)
    for x, z in _hole_columns():
        grid.clear_box((x, Y_RANGE[0], z), (x, Y_RANGE[1], z))
    return recolour(grid, DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
