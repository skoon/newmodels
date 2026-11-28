"""Data tape (lore log): a chunky cassette lying flat, with two dark reels and an amber read light."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = item_info("data_tape")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-6, -4, 0), (5, 3, 2), "hull_dark")  # shell
    g.fill_box((-4, -2, 2), (3, 1, 2), "suit_white")  # label
    for x0 in (-4, 2):  # reels in windows on the label
        g.fill_box((x0, -1, 2), (x0 + 1, 0, 2), "rubber")
    g.fill_box((-2, -4, 1), (1, -4, 1), "rust_dark")  # tape edge on the front
    g.set((5, -4, 2), "led_amber")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
