"""Overgrown derelict console: the control_panel body, re-coloured, with creeping growth over its top
and spilling onto the floor in front of and beside it.

The back sits flush on the +Y cell edge like control_panel; placement shifts it onto the wall face.
"""

import math
import random

from themes.retro.conventions import HALF_CELL
from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.props import control_panel
from themes.retro.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

MARKERS = (Marker("light_screen", (0.0, float(control_panel.BOARD_FRONT - 2), 45.0)),)
INFO = AssetInfo(
    "overgrown_console",
    "derelict",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    lights=(LightSpec("light_screen", PALETTE["crt_green"].hex, 1.0, 2.5),),
)

SEED = 41
# (x, y, radius) clumps of growth on the console top and desk; the board top sits at TOP
TOP_CLUMPS = ((-16, 24, 9), (-2, 29, 8), (12, 27, 10), (-8, 17, 6), (16, 16, 6), (4, 20, 5))
FLOOR_CLUMPS = ((-26, 14, 6), (-14, 6, 7), (6, 4, 8), (20, 8, 6), (27, 20, 4))
FLOOR_Y_MIN = 0  # keep the spill clear of the open area behind the cell edge


def _tops(grid: VoxelGrid) -> dict[tuple[int, int], int]:
    tops: dict[tuple[int, int], int] = {}
    for x, y, z in (pos for pos, _ in grid.items()):
        if tops.get((x, y), -1) < z:
            tops[(x, y)] = z
    return tops


def _add_top_growth(grid: VoxelGrid, rng: random.Random) -> None:
    tops = _tops(grid)
    for (x, y), top in tops.items():
        for cx, cy, radius in TOP_CLUMPS:
            d = math.hypot(x - cx, y - cy)
            if d <= radius and rng.random() < 0.9 - 0.4 * d / radius:
                height = 1 + int(rng.random() * (3 - 2 * d / radius))
                grid.fill_box((x, y, top + 1), (x, y, top + height), "growth")
                break


def _add_floor_spill(grid: VoxelGrid, rng: random.Random) -> None:
    for cx, cy, radius in FLOOR_CLUMPS:
        for x in range(cx - radius, cx + radius + 1):
            for y in range(max(cy - radius, FLOOR_Y_MIN), cy + radius + 1):
                if not -HALF_CELL <= x < HALF_CELL or y >= HALF_CELL:
                    continue
                d = math.hypot(x - cx, y - cy)
                if d <= radius and (x, y, 0) not in grid and rng.random() < 0.95 - 0.5 * d / radius:
                    grid.fill_box((x, y, 0), (x, y, rng.randint(0, 1)), "growth")


def build_clean() -> VoxelGrid:
    grid = recolour(control_panel.build_clean(), DERELICT_RECOLOUR)
    rng = random.Random(SEED)
    _add_top_growth(grid, rng)
    _add_floor_spill(grid, rng)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
