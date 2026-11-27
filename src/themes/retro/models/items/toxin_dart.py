"""Toxin dart: an upright green vial body on four small fins, with a steel needle tip."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = item_info("toxin_dart")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-1, -1, 0), (0, 0, 1), "hull_dark")
    g.fill_box((-1, -1, 2), (0, 0, 7), "toxin_green")
    g.fill_box((-1, -1, 8), (0, 0, 8), "steel_dark")
    g.fill_box((-1, -1, 9), (-1, -1, 9), "steel")
    for x, y in ((-2, -1), (1, 0), (0, -2), (-1, 1)):  # fins
        g.fill_box((x, y, 0), (x, y, 2), "hull_dark")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
