"""Station deck plate: four riveted 32x32 plates split by recessed seams."""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("floor_plate", "station", "tiles", footprint_cells=(1, 1))

# plate spans per axis: a 2-voxel seam down the middle and 1 voxel at each cell edge,
# so neighbouring tiles also meet with a 2-voxel seam
_SPANS: tuple[tuple[int, int], ...] = ((-HALF_CELL + 1, -2), (1, HALF_CELL - 2))


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    grid.fill_box((-HALF_CELL, -HALF_CELL, -4), (HALF_CELL - 1, HALF_CELL - 1, -2), "hull_dark")
    for x0, x1 in _SPANS:
        for y0, y1 in _SPANS:
            grid.fill_box((x0, y0, -1), (x1, y1, -1), "deck")
            for cx, cy in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):
                grid.set((cx, cy, -1), "rust_dark")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
