"""Derelict floor grate: the station floor_grate, intact but rusted through its colour."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import floor_grate
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_floor_grate",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=floor_grate.INFO.connects,
)


def build_clean() -> VoxelGrid:
    return recolour(floor_grate.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
