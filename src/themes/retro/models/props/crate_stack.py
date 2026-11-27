"""Crate stack for one cell: a large crate, a small crate on top of it and a short crate beside it.

The beside crate is 16 voxels, not 24: a 44-voxel crate with caps leaves only 18 voxels of a
64-voxel cell free, so a 24-voxel crate cannot stand next to it inside one cell.
"""

from themes.retro.models.props import crate_large, crate_small
from themes.retro.models.props._crate import build_crate
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import stamp

INFO = AssetInfo("crate_stack", "shared", "props", footprint_cells=(1, 1))

LARGE_OFFSET = (-9, 0, 0)
TOP_OFFSET = (-6, 2, crate_large.SIZE)
BESIDE_SIZE = 16
BESIDE_OFFSET = (22, -12, 0)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    stamp(grid, crate_large.build_clean(), LARGE_OFFSET)
    stamp(grid, crate_small.build_clean(), TOP_OFFSET)
    stamp(grid, build_crate(BESIDE_SIZE), BESIDE_OFFSET)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
