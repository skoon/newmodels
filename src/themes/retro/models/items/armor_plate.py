"""Armour plate: a curved hull-grey chest plate lying face up, a rust-orange band across it and a cyan status LED."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = item_info("armor_plate")

HALF_X = 9  # 18 voxels wide (~0.5 m)
HALF_Y = 6  # 13 voxels deep (~0.35 m)


def _rise(x: int) -> int:
    """How far the plate curves up toward its left and right edges."""
    return (abs(x) * 3) // HALF_X


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    for x in range(-HALF_X, HALF_X):
        z = _rise(x)
        g.fill_box((x, -HALF_Y, z), (x, HALF_Y, z + 1), "hull")
        g.set((x, -HALF_Y, z + 1), "hull_dark")  # rolled bottom edge
        g.set((x, HALF_Y, z + 1), "hull_dark")  # rolled top edge
        g.recolor_box((x, -1, z + 1), (x, 1, z + 1), "suit_orange")  # band across the middle
    g.fill_box((-1, 3, 2), (0, 4, 2), "led_cyan")  # status LED
    g.fill_box((-6, -4, 2), (-6, -4, 2), "steel")  # rivets
    g.fill_box((5, -4, 2), (5, -4, 2), "steel")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
