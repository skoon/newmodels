"""Derelict blast door: the station door_blast, every part re-coloured; pivots and markers unchanged."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import door_blast
from themes.retro.models.tiles._door import status_marker
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_door_blast",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    rig="door",
    connects=door_blast.INFO.connects,
    lights=door_blast.INFO.lights,
)


def build_parts() -> dict[str, VoxelGrid]:
    station = door_blast.build_parts("led_green")
    return {name: recolour(grid, DERELICT_RECOLOUR) for name, grid in station.items()}


def build() -> list[ModelSpec]:
    return derelict_variants(
        INFO,
        build_parts(),
        power_variants=True,
        pivots={"leaf_l": (-10.0, 0.0, 0.0), "leaf_r": (10.0, 0.0, 0.0)},
        parents={"leaf_l": "frame", "leaf_r": "frame"},
        markers=(status_marker(),),
    )
