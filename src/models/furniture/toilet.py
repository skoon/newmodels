"""Toilet in a single cell, tank on the cell's +Y edge. Unpowered.

Bowl sits on a bolted plinth, water in the well, seat ring on top and a supply
riser running up the wall side.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -4, 3
FRONT, BACK = -6, 7
BOWL_Z = (4, 8)
SEAT_Z = 9
TANK_TOP_Z = 13
LID_Z = 14
WELL = ((-2, -4), (1, 1))
WEAR_RULES = wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "pipe_steel": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=9,
    chip_keys=frozenset({"tech_white"}),
)


def _add_bowl(g: VoxelGrid) -> None:
    g.fill_box((-3, -4, 0), (2, 2, 3), "steel_dark")
    g.fill_box((LEFT, FRONT, BOWL_Z[0]), (RIGHT, 3, BOWL_Z[1]), "tech_white")
    for x in (LEFT, RIGHT):
        g.clear_box((x, FRONT, BOWL_Z[0]), (x, FRONT, BOWL_Z[1]))
    g.clear_box((*WELL[0], BOWL_Z[1] - 1), (*WELL[1], BOWL_Z[1]))
    g.recolor_box((*WELL[0], BOWL_Z[1] - 2), (*WELL[1], BOWL_Z[1] - 2), "vend_glass")
    g.fill_box((LEFT, FRONT, SEAT_Z), (RIGHT, 3, SEAT_Z), "tech_white")
    g.clear_box((*WELL[0], SEAT_Z), (*WELL[1], SEAT_Z))


def _add_tank(g: VoxelGrid) -> None:
    g.fill_box((LEFT, 3, BOWL_Z[1]), (RIGHT, BACK, TANK_TOP_Z), "tech_white")
    g.fill_box((LEFT, 3, LID_Z), (RIGHT, BACK, LID_Z), "tech_grey")
    g.recolor_box((-1, 3, 11), (0, 3, 12), "chrome")


def _add_fittings(g: VoxelGrid) -> None:
    g.fill_box((RIGHT + 1, BACK, 0), (RIGHT + 1, BACK, 10), "pipe_steel")
    g.recolor_box((RIGHT + 1, BACK, 6), (RIGHT + 1, BACK, 6), "chrome")
    g.fill_box((RIGHT + 2, BACK, 6), (RIGHT + 2, BACK, 6), "chrome")
    # paper roll hanging off a bracket beside the seat
    g.fill_box((-6, 1, 9), (-5, 2, 10), "tech_white")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-2, -3, 3), (1, 1, 3), "grime")
    g.recolor_box((*WELL[0], BOWL_Z[1] - 2), (*WELL[1], BOWL_Z[1] - 2), "grime")
    g.recolor_box((-3, 3, 10), (0, 3, 10), "tape_grey")
    for step in range(4):
        g.recolor_box((RIGHT, -4 + step, 5 + step), (RIGHT, -4 + step, 5 + step),
                      "graffiti_pink")
    g.clear_box((2, -3, SEAT_Z), (2, -2, SEAT_Z))


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_bowl(g)
    _add_tank(g)
    _add_fittings(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("toilet", _clean_grid(), WEAR_RULES, _add_worn_detail)
