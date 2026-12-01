"""A heap of plates, pipes and rubble."""

import math
import random

from themes.retro.derelict import derelict_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("debris_pile", "derelict", "props", footprint_cells=(1, 1))
SEED = 6301
RADIUS = 24
PEAK = 22
RUBBLE_KEYS = ("dhull", "dhull", "rust", "rust_dark", "ddeck", "steel_dark")


def _rubble(grid: VoxelGrid, rng: random.Random) -> None:
    for x in range(-RADIUS, RADIUS + 1):
        for y in range(-RADIUS, RADIUS + 1):
            d = math.hypot(x * 0.9, y)
            if d > RADIUS:
                continue
            height = int(PEAK * (1 - d / RADIUS) ** 0.8) + rng.randint(0, 4)
            if height > 0 and rng.random() < 0.97:
                grid.fill_box((x, y, 0), (x, y, height - 1), rng.choice(RUBBLE_KEYS))


def _plates(grid: VoxelGrid) -> None:
    for z in range(8):  # a slab jutting up out of the heap, leaning
        grid.fill_box((-12 + z // 2, -6, 14 + z), (-4 + z // 2, 6, 14 + z), "dhull")
    grid.fill_box((6, -14, 10), (18, -2, 12), "dhull")


def _pipes(grid: VoxelGrid) -> None:
    for x in range(-20, 12):  # long pipe lying across the heap, rising to its far end
        z = 12 + (x + 20) // 3
        grid.fill_box((x, 4, z), (x, 7, z + 3), "steel_dark")
    grid.fill_box((12, 4, 22), (14, 7, 24), "rust")  # broken flange at the end
    grid.fill_box((-6, -18, 6), (14, -15, 9), "steel")  # a second, short pipe at the front


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _rubble(grid, random.Random(SEED))
    _plates(grid)
    _pipes(grid)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
