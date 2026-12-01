"""Deck plate with an 8-voxel hazard band along its -Y edge (ledges, lifts, door thresholds)."""

from themes.retro import details
from themes.retro.conventions import HALF_CELL
from themes.retro.models.tiles import floor_plate
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("floor_hazard_edge", "station", "tiles", footprint_cells=(1, 1))

BAND = 8


def build_clean() -> VoxelGrid:
    grid = floor_plate.build_clean()
    lo = (-HALF_CELL, -HALF_CELL, -1)
    hi = (HALF_CELL - 1, -HALF_CELL + BAND - 1, -1)
    grid.fill_box((lo[0] + 1, lo[1] + 1, -1), (hi[0] - 1, hi[1], -1), "hull")
    details.hazard_stripes(grid, lo, hi)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
