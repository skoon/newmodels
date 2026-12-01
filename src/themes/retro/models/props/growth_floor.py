"""Low patches of alien growth creeping across the deck; short enough to walk over."""

import math
import random

from themes.retro.derelict import derelict_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("growth_floor", "derelict", "props", footprint_cells=(1, 1))
SEED = 6501
MAX_HEIGHT = 7
# (x, y, radius) of each patch
PATCHES = ((-16, -12, 11), (8, -16, 8), (14, 6, 12), (-10, 14, 9), (-24, 2, 6), (0, 0, 7), (24, -4, 5))


def _patch(grid: VoxelGrid, rng: random.Random, cx: int, cy: int, radius: int) -> None:
    for x in range(cx - radius, cx + radius + 1):
        for y in range(cy - radius, cy + radius + 1):
            d = math.hypot(x - cx, y - cy)
            if d > radius or not -32 <= x < 32 or not -32 <= y < 32:
                continue
            falloff = 1 - d / radius
            if rng.random() < 0.35 + 0.65 * falloff:
                height = 1 + int(falloff * (MAX_HEIGHT - 1)) + rng.randint(-1, 1)
                grid.fill_box((x, y, 0), (x, y, max(0, min(MAX_HEIGHT - 1, height - 1))), "growth")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    rng = random.Random(SEED)
    for cx, cy, radius in PATCHES:
        _patch(grid, rng, cx, cy, radius)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
