"""Floor pipe run along X: three pipes with hazard bands, on brackets every 32 voxels."""

from themes.retro.conventions import HALF_CELL
from themes.retro.models.props._pipes import bracket, straight_pipes
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "pipe_run_straight", "station", "props", footprint_cells=(1, 1), connects=("+X", "-X")
)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    straight_pipes(grid, -HALF_CELL, HALF_CELL - 1, along="x")
    for x in (-16, 16):  # every 32, offset from the cell edges so spacing holds across joins
        bracket(grid, x, along="x")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
