"""Derelict wall cross: the station wall_cross re-coloured."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import wall_cross
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_wall_cross",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=wall_cross.INFO.connects,
)


def build_clean() -> VoxelGrid:
    return recolour(wall_cross.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
