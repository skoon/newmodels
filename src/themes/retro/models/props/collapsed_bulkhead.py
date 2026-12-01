"""Fallen bulkhead plates: two slabs leaning against each other and a third lying flat, rust at the edges."""

import random

from themes.retro.derelict import derelict_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("collapsed_bulkhead", "derelict", "props", footprint_cells=(2, 1))
SEED = 6101
THICKNESS = 3


def _leaning_plate(
    grid: VoxelGrid, rng: random.Random, *, x0: int, run_per_z: float, height: int, y_lo: int, y_hi: int
) -> None:
    """A plate whose foot sits at x0 and whose top leans ``run_per_z`` voxels in x per voxel of height."""
    for y in range(y_lo, y_hi + 1):
        edge = y in (y_lo, y_hi)
        top = height - (rng.randint(0, 9) if edge or rng.random() < 0.25 else 0)
        for z in range(top + 1):
            x = x0 + int(z * run_per_z)
            key = "rust" if z >= top - 1 or edge else "dhull"
            grid.fill_box((x, y, z), (x + THICKNESS - 1, y, z), key)


def _flat_plate(grid: VoxelGrid) -> None:
    grid.fill_box((30, -15, 0), (56, 14, 2), "dhull")
    grid.fill_box((30, -15, 0), (56, -15, 2), "rust")
    grid.fill_box((30, 8, 3), (40, 14, 5), "dhull")  # a corner propped on rubble
    grid.fill_box((44, -12, 3), (46, -10, 4), "rust_dark")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    rng = random.Random(SEED)
    _leaning_plate(grid, rng, x0=-48, run_per_z=0.55, height=80, y_lo=-18, y_hi=18)
    _leaning_plate(grid, rng, x0=-6, run_per_z=0.45, height=58, y_lo=-16, y_hi=16)
    _flat_plate(grid)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
