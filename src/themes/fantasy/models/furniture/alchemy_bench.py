"""Alchemy bench: stone-topped workbench with glassware, potion flasks, and grimoire."""

from themes.fantasy.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Sturdy oak base with cabinets (z=0..7)
    g.fill_box((-7, -5, 0), (6, 5, 7), "oak_brown")
    # Base kickboard
    g.recolor_box((-7, -5, 0), (6, 5, 0), "wood_dark")
    # Brass drawer handles
    g.recolor_box((-4, -5, 4), (-3, -5, 4), "aged_brass")
    g.recolor_box((2, -5, 4), (3, -5, 4), "aged_brass")

    # Dungeon stone countertop (z=8)
    g.fill_box((-7, -6, 8), (6, 5, 8), "dungeon_stone")

    # Alchemical glassware / Flask 1 (Green Potion on left: x=-5..-4, y=-2..-1, z=9..10)
    g.fill_box((-5, -2, 9), (-4, -1, 10), "potion_green")
    g.fill_box((-5, -2, 11), (-5, -2, 11), "aged_brass")  # stopper

    # Flask 2 (Red Potion on right: x=3..4, y=-3..-2, z=9..10)
    g.fill_box((3, -3, 9), (4, -2, 10), "potion_red")
    g.fill_box((3, -3, 11), (3, -3, 11), "aged_brass")  # stopper

    # Open leather-bound grimoire in center (x=-2..1, y=-1..2, z=9)
    g.fill_box((-2, -1, 9), (1, 2, 9), "parchment")
    g.fill_box((-3, -1, 9), (-3, 2, 9), "leather_brown")
    g.fill_box((2, -1, 9), (2, 2, 9), "leather_brown")

    return furniture_variants("alchemy_bench", g, DEFAULT_WEAR_RULES)
