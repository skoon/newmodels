"""Station stairs: 8 steps of 4 voxels climbing toward +Y, hazard nosing and side stringers."""

from themes.retro import details
from themes.retro.conventions import ELEVATION_STEP_VOXELS, HALF_CELL
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("stairs", "station", "tiles", footprint_cells=(1, 1))

STEPS = 8
RISE = ELEVATION_STEP_VOXELS // STEPS  # 4
RUN = 2 * HALF_CELL // STEPS  # 8
STRINGER = 3
NOSING = 2


def _step_top(i: int) -> int:
    return RISE * (i + 1) - 1


def build_clean() -> VoxelGrid:
    lo, hi = -HALF_CELL, HALF_CELL - 1
    grid = VoxelGrid()
    for i in range(STEPS):
        y0 = lo + i * RUN
        top = _step_top(i)
        grid.fill_box((lo + STRINGER, y0, 0), (hi - STRINGER, y0 + RUN - 1, top), "hull")
        grid.recolor_box((lo + STRINGER, y0, top), (hi - STRINGER, y0 + RUN - 1, top), "grate")
        nosing = (lo + STRINGER, y0, top - 1), (hi - STRINGER, y0 + NOSING - 1, top)
        details.hazard_stripes(grid, *nosing)
        # stringers sit one voxel above each step so the edge reads as a rail
        for x0, x1 in ((lo, lo + STRINGER - 1), (hi - STRINGER + 1, hi)):
            grid.fill_box((x0, y0, 0), (x1, y0 + RUN - 1, top + 1), "hull_dark")
    for x in (lo, hi):
        details.rivet_row(grid, (x, lo + 4, 2), (x, hi - 4, 2), every=8)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
