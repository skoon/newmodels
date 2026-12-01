"""Derelict pillar: the station pillar re-coloured."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import pillar
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_pillar",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    connects=pillar.INFO.connects,
)


def build_clean() -> VoxelGrid:
    return recolour(pillar.build_clean(), DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
