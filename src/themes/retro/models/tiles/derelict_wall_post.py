"""Derelict free-standing wall post: the station wall_post re-coloured."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import wall_post
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_wall_post",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=wall_post.INFO.connects,
)


def build_clean() -> VoxelGrid:
    return recolour(wall_post.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
