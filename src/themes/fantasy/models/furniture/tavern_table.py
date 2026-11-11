"""Tavern table: heavy rustic oak table with chunky square legs and breadboard ends."""

from themes.fantasy.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # 4 thick timber legs: x=-6..-5, 4..5; y=-5..-4, 3..4; z=0..6
    for x0 in (-6, 4):
        for y0 in (-5, 3):
            g.fill_box((x0, y0, 0), (x0 + 1, y0 + 1, 6), "wood_dark")

    # Stretcher rails between legs
    g.fill_box((-6, -5, 5), (5, -4, 6), "wood_dark")
    g.fill_box((-6, 3, 5), (5, 4, 6), "wood_dark")
    g.fill_box((-6, -5, 5), (-5, 4, 6), "wood_dark")
    g.fill_box((4, -5, 5), (5, 4, 6), "wood_dark")

    # Thick oak tabletop (z=7..8)
    g.fill_box((-7, -6, 7), (6, 5, 8), "oak_brown")
    # Wood grain variation on tabletop
    g.recolor_box((-7, -6, 8), (6, -6, 8), "timber_light")
    g.recolor_box((-7, 5, 8), (6, 5, 8), "timber_light")
    g.recolor_box((-1, -6, 8), (0, 5, 8), "wood_dark")

    return furniture_variants("tavern_table", g, DEFAULT_WEAR_RULES)
