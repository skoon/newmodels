"""Floor cable tray along X: a low grate trough carrying tied bundles of coloured cable."""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo("cable_tray", "station", "props", footprint_cells=(1, 1), connects=("+X", "-X"))

INNER = (-10, 9)  # trough floor across y
WALL = 2
TOP = 6
CABLES: tuple[tuple[int, int, float, str], ...] = (
    (-6, 4, 2.0, "cable_black"),
    (-1, 4, 2.0, "cable_red"),
    (4, 4, 2.0, "cable_yellow"),
    (-3, 3, 1.0, "cable_black"),
    (7, 3, 1.0, "cable_red"),
)
TIE_EVERY = 16


def build_clean() -> VoxelGrid:
    lo_x, hi_x = -HALF_CELL, HALF_CELL - 1
    y0, y1 = INNER
    grid = VoxelGrid()
    grid.fill_box((lo_x, y0, 0), (hi_x, y1, 1), "grate")
    for wy0, wy1 in ((y0 - WALL, y0 - 1), (y1 + 1, y1 + WALL)):
        grid.fill_box((lo_x, wy0, 0), (hi_x, wy1, TOP - 1), "grate")
        grid.fill_box((lo_x, wy0, TOP), (hi_x, wy1, TOP), "hull_dark")
    for y, zc, r, key in CABLES:
        fill_cylinder(grid, (y, zc), lo_x, hi_x, r, key, axis="x")
    for x in range(lo_x + TIE_EVERY // 2, hi_x + 1, TIE_EVERY):
        grid.fill_box((x, y0, 2), (x, y1, 2), "hull_dark")
        grid.fill_box((x, y0 - WALL, TOP), (x, y1 + WALL, TOP), "rust_dark")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
