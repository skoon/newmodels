"""Station floor grate: a riveted 4-voxel frame around open slats over a dark subfloor."""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("floor_grate", "station", "tiles", footprint_cells=(1, 1))

FRAME = 4
SLAT = 3
GAP = 2


def build_clean() -> VoxelGrid:
    lo, hi = -HALF_CELL, HALF_CELL - 1
    inner_lo, inner_hi = lo + FRAME, hi - FRAME
    grid = VoxelGrid()
    # frame: dark body with a hull top; the outermost voxel is left recessed like floor_plate
    for x in range(lo, hi + 1):
        for y in range(lo, hi + 1):
            if inner_lo <= x <= inner_hi and inner_lo <= y <= inner_hi:
                continue
            grid.fill_box((x, y, -4), (x, y, -2), "hull_dark")
            if lo < x < hi and lo < y < hi:
                grid.set((x, y, -1), "hull")
    grid.fill_box((inner_lo, inner_lo, -4), (inner_hi, inner_hi, -4), "subfloor")
    # slats run along y; gaps between them stay empty down to the subfloor
    for x in range(inner_lo, inner_hi + 1):
        if (x - inner_lo) % (SLAT + GAP) < SLAT:
            grid.fill_box((x, inner_lo, -2), (x, inner_hi, -1), "grate")
    # cross supports under the slats
    for y in (-16, 0, 16):
        grid.fill_box((inner_lo, y, -3), (inner_hi, y + 1, -3), "hull_dark")
    for cx in (lo + 2, hi - 2):
        for cy in (lo + 2, hi - 2):
            grid.set((cx, cy, -1), "rust_dark")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
