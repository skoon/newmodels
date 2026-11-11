"""Grand throne: carved high-backed oak and stone royal throne with cloth cushion and glowing runic crest."""

from themes.fantasy.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Stone plinth base (z=0..1)
    g.fill_box((-6, -5, 0), (5, 6, 1), "dungeon_stone")
    g.recolor_box((-6, -5, 0), (5, 6, 0), "stone_dark")

    # Throne seat frame & armrests (z=2..6)
    g.fill_box((-5, -4, 2), (4, 5, 4), "oak_brown")
    # Armrests on left and right
    g.fill_box((-5, -4, 5), (-4, 5, 6), "wood_dark")
    g.fill_box((3, -4, 5), (4, 5, 6), "wood_dark")
    # Gold finials on armrest fronts
    g.recolor_box((-5, -4, 6), (-4, -4, 6), "gold_coin")
    g.recolor_box((3, -4, 6), (4, -4, 6), "gold_coin")

    # Royal blue velvet seat cushion
    g.fill_box((-3, -3, 4), (2, 4, 4), "royal_blue")

    # High carved throne backrest (z=4..20, against the back)
    g.fill_box((-5, 4, 4), (4, 6, 20), "oak_brown")
    # Royal blue padded backrest inlay
    g.fill_box((-3, 4, 5), (2, 4, 16), "royal_blue")

    # Carved stone peak on throne backrest (z=18..22)
    g.fill_box((-4, 5, 18), (3, 6, 22), "dungeon_stone")
    # Glowing arcane crest / jewel at the top of the throne (emissive rune)
    g.fill_box((-1, 5, 20), (0, 5, 21), "rune_glow_cyan")

    return furniture_variants("grand_throne", g, DEFAULT_WEAR_RULES)
