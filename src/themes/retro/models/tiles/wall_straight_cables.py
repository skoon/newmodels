"""Straight bulkhead with three sagging cable runs clamped along the -Y face."""

from themes.retro.models.tiles._wall import add_pipe, build_wall
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "wall_straight_cables", "station", "tiles", footprint_cells=(1, 1), connects=("+X", "-X")
)


def build_clean() -> VoxelGrid:
    grid = build_wall(INFO.connects, cables=True)
    add_pipe(grid)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
