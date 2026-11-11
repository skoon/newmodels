"""Trophy case: armored glass exhibition locker for seized villain weaponry and costumes."""

from themes.superhero.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Floor base frame (z=0..2, x=-6..5, y=-5..4)
    g.fill_box((-6, -5, 0), (5, 4, 2), "carbon_fiber")
    g.recolor_box((-6, -5, 0), (5, 4, 0), "armor_dark")

    # Corner pillars (z=3..19)
    for x0 in (-6, 4):
        for y0 in (-5, 3):
            g.fill_box((x0, y0, 3), (x0 + 1, y0 + 1, 19), "armor_silver")

    # Top armored cap (z=20..21)
    g.fill_box((-6, -5, 20), (5, 4, 21), "carbon_fiber")

    # Back panel
    g.fill_box((-5, 3, 3), (4, 4, 19), "armor_dark")

    # Dark reinforced glass walls (z=3..19)
    g.fill_box((-5, -5, 3), (4, -5, 19), "glass_dark")
    g.fill_box((-6, -4, 3), (-6, 2, 19), "glass_dark")
    g.fill_box((5, -4, 3), (5, 2, 19), "glass_dark")

    # Interior pedestal shelf (z=8)
    g.fill_box((-4, -3, 8), (3, 2, 8), "armor_silver")

    return furniture_variants("trophy_case", g, DEFAULT_WEAR_RULES)
