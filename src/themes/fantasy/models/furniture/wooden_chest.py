"""Wooden chest: iron-bound oak treasure chest with curved lid and lockplate."""

from themes.fantasy.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Main oak chest body (fits well within 1x1 cell: -8..7)
    g.fill_box((-6, -4, 0), (5, 3, 6), "oak_brown")
    # Curved wooden lid
    g.fill_box((-6, -4, 7), (5, 3, 7), "oak_brown")
    g.fill_box((-5, -3, 8), (4, 2, 8), "oak_brown")

    # Forged iron corner bands and ribs
    g.recolor_box((-6, -4, 0), (-6, 3, 7), "forged_iron")
    g.recolor_box((5, -4, 0), (5, 3, 7), "forged_iron")
    g.recolor_box((-1, -4, 0), (0, 3, 8), "forged_iron")

    # Front lockplate and keyhole
    g.recolor_box((-1, -4, 4), (0, -4, 5), "aged_brass")
    g.recolor_box((0, -4, 4), (0, -4, 4), "aged_iron")

    # Base rim feet
    g.recolor_box((-6, -4, 0), (5, 3, 0), "aged_iron")

    return furniture_variants("wooden_chest", g, DEFAULT_WEAR_RULES)
