"""Bulkhead crossing: arms to all four cell edges."""

from themes.retro.models.tiles._wall import build_wall
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "wall_cross", "station", "tiles", footprint_cells=(1, 1), connects=("+X", "-X", "+Y", "-Y")
)


def build_clean() -> VoxelGrid:
    return build_wall(INFO.connects)


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
