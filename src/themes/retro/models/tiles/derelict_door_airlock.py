"""Derelict airlock door: the station door_airlock, every part re-coloured; pivots and markers unchanged."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles import door_airlock
from themes.retro.models.tiles._door import status_marker
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "derelict_door_airlock",
    "derelict",
    "tiles",
    footprint_cells=(1, 1),
    rig="door",
    connects=door_airlock.INFO.connects,
    lights=door_airlock.INFO.lights,
)


def build_parts() -> dict[str, VoxelGrid]:
    station = door_airlock.build_parts()
    return {name: recolour(grid, DERELICT_RECOLOUR) for name, grid in station.items()}


def build() -> list[ModelSpec]:
    return derelict_variants(
        INFO,
        build_parts(),
        power_variants=True,
        pivots={"leaf": (0.0, 0.0, 0.0)},
        parents={"leaf": "frame"},
        markers=(status_marker(),),
    )
