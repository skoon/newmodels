"""Derelict wall end cap: the station wall_end re-coloured."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import wall_end
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_wall_end",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=wall_end.INFO.connects,
)


def build_clean() -> VoxelGrid:
    return recolour(wall_end.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
