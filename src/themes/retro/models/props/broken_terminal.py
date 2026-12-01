"""Broken CRT terminal: the crt_terminal body, re-coloured, with a dead dark screen and a bezel crack."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.props import crt_terminal
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("broken_terminal", "derelict", "props", footprint_cells=(1, 1))
SCREEN_FRONT_Y = -5
CRACK = ((-3, 44), (-2, 41), (-4, 38), (-1, 35), (-2, 32), (0, 30), (3, 33), (5, 36), (3, 39), (6, 42), (8, 44))


def _crack(grid: VoxelGrid) -> None:
    """A jagged bezel-coloured crack across the glass, joined step by step."""
    for (x0, z0), (x1, z1) in zip(CRACK, CRACK[1:]):
        steps = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(steps + 1):
            x, z = x0 + (x1 - x0) * i // steps, z0 + (z1 - z0) * i // steps
            grid.set((x, SCREEN_FRONT_Y, z), "bezel")


def build_clean() -> VoxelGrid:
    grid = recolour(crt_terminal.build_clean(), {**DERELICT_RECOLOUR, "crt_green": "crt_green_dim"})
    _crack(grid)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
