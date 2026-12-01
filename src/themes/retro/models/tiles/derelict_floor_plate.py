"""Derelict deck plate: the station floor_plate in faded, rusted deck colours."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import floor_plate
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_floor_plate",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=floor_plate.INFO.connects,
)


def build_clean() -> VoxelGrid:
    return recolour(floor_plate.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
