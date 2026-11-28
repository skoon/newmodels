"""Cargo crane: a deck crane in one cell, a yellow column and striped boom with a counterweight, cable and hook."""

from themes.retro import details
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("cargo_crane", "station", "props", footprint_cells=(1, 1))
BOOM_Z = (81, 87)
HOOK_Y = (-28, -23)


def _column(g: VoxelGrid) -> None:
    g.fill_box((-20, 8, 0), (19, 29, 4), "hull_dark")  # deck plate at the back of the cell
    details.hazard_stripes(g, (-20, 8, 0), (19, 8, 4), period=4)
    g.fill_box((-5, 14, 5), (4, 23, BOOM_Z[0] - 1), "suit_yellow")
    for z in (30, 60):  # bands
        g.fill_box((-6, 13, z), (5, 24, z + 3), "rust_dark")


def _boom(g: VoxelGrid) -> None:
    z0, z1 = BOOM_Z
    g.fill_box((-3, -30, z0), (2, 19, z1), "suit_yellow")
    details.hazard_stripes(g, (-3, -30, z0), (2, -14, z1), period=6)
    g.fill_box((-6, 20, z0 - 3), (5, 29, z1 + 2), "hull_dark")  # counterweight


def _hook(g: VoxelGrid) -> None:
    y0, y1 = HOOK_Y
    g.fill_box((-1, -26, 41), (0, -25, BOOM_Z[0] - 1), "cable_black")
    g.fill_box((-3, y0, 34), (2, y1, 40), "steel_dark")  # hook block
    g.fill_box((-1, y0 + 2, 27), (0, y0 + 3, 33), "steel")
    g.fill_box((-1, y0, 27), (0, y0 + 1, 28), "steel")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    _column(g)
    _boom(g)
    _hook(g)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False)
