"""Station support pillar: 24x24 column with a flared base and cap and a clamped cable."""

from themes.retro import details
from themes.retro.conventions import WALL_HEIGHT_VOXELS
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("pillar", "station", "tiles", footprint_cells=(1, 1))

TOP = WALL_HEIGHT_VOXELS - 1
HALF = 12  # shaft spans -12..11


def _square(grid: VoxelGrid, half: int, z0: int, z1: int, key: str) -> None:
    grid.fill_box((-half, -half, z0), (half - 1, half - 1, z1), key)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _square(grid, HALF, 0, TOP, "hull")
    for face in ("-y", "+y", "-x", "+x"):
        lo, hi = (-HALF, -HALF, 14), (HALF - 1, HALF - 1, 81)
        details.panel_seams(grid, lo, hi, spacing=12, axis_face=face)
    # flared base: hazard plinth, then a dark step
    _square(grid, HALF + 4, 0, 5, "hull")
    details.hazard_stripes(grid, (-HALF - 4, -HALF - 4, 0), (HALF + 3, HALF + 3, 5))
    _square(grid, HALF + 2, 6, 9, "hull_dark")
    _square(grid, HALF + 1, 10, 12, "hull")
    # flared cap mirrors the base
    _square(grid, HALF + 1, TOP - 12, TOP - 10, "hull")
    _square(grid, HALF + 2, TOP - 9, TOP - 6, "hull_dark")
    _square(grid, HALF + 4, TOP - 5, TOP, "hull_dark")
    grid.recolor_box((-HALF, -HALF, TOP), (HALF - 1, HALF - 1, TOP), "hull")
    # a vertical cable down the -Y face, held by clamps
    grid.fill_box((4, -HALF - 2, 13), (5, -HALF - 1, TOP - 13), "cable_black")
    for z in (24, 48, 72):
        grid.fill_box((2, -HALF - 3, z), (7, -HALF - 1, z + 1), "hull_dark")
    for z in (18, 78):
        for x in (-HALF, HALF - 1):
            details.rivet_row(grid, (x, -HALF - 1, z), (x, -HALF - 1, z), every=1)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
