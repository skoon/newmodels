"""Stim injector: an upright pen with a glowing green dose window, a grip band and a cap."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = item_info("stim_injector")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-1, -1, 0), (1, 1, 8), "suit_white")
    g.fill_box((-1, -1, 0), (1, 1, 1), "hull_dark")
    g.fill_box((-1, -1, 3), (1, 1, 6), "toxin_green")
    g.fill_box((0, 0, 3), (0, 0, 6), "suit_white")  # core stays white; the window is the outside
    g.fill_box((-1, -1, 9), (1, 1, 11), "medical_red")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
