"""Rotted derelict floor grate: two or three ragged holes punched down to the dark subfloor."""

import math
import random

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import floor_grate
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("floor_grate_holed", "derelict", "tiles", footprint_cells=(1, 1))

# (centre x, centre y, radius) inside the 24-voxel open area; far enough apart not to merge
HOLES = ((-12, 8, 6.0), (10, -14, 5.0), (12, 14, 4.0))
SEED = 17
INNER = 27  # the frame is 4 deep, so holes stay inside +/-INNER


def build_clean() -> VoxelGrid:
    grid = floor_grate.build_clean()
    rng = random.Random(SEED)
    for cx, cy, radius in HOLES:
        phase = rng.random() * math.tau
        wobble = [rng.uniform(-1.5, 1.5) for _ in range(5)]
        for x in range(cx - 9, cx + 10):
            for y in range(cy - 9, cy + 10):
                if abs(x) > INNER or abs(y) > INNER:
                    continue
                angle = math.atan2(y - cy, x - cx) + phase
                edge = radius + wobble[int(angle / math.tau * 5) % 5]
                if math.hypot(x - cx, y - cy) <= edge:
                    grid.clear_box((x, y, -3), (x, y, -1))
    return recolour(grid, DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
