"""Derelict bulkhead: the station wall_straight re-coloured into cold, faded steel."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import wall_straight
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_wall_straight", "derelict", "tiles", footprint_cells=(1, 1), connects=("+X", "-X")
)


def build_clean() -> VoxelGrid:
    return recolour(wall_straight.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
