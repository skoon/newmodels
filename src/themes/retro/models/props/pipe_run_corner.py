"""Floor pipe elbow: the straight run's three pipes bend through 90 degrees from +X to +Y."""

from themes.retro.conventions import HALF_CELL
from themes.retro.models.props._pipes import ELBOW_CENTRE, bracket, elbow_pipes, straight_pipes
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "pipe_run_corner", "station", "props", footprint_cells=(1, 1), connects=("+X", "+Y")
)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    straight_pipes(grid, ELBOW_CENTRE, HALF_CELL - 1, along="x")
    straight_pipes(grid, ELBOW_CENTRE, HALF_CELL - 1, along="y")
    elbow_pipes(grid)
    bracket(grid, 24, along="x")
    bracket(grid, 24, along="y")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
