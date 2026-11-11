"""Slatted bench, two cells wide, backing onto the wall.

Both ends are flush with the cell edges so benches chain into a long platform
row along a station wall. Backrest sits on the cell's +Y edge.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 1)
SEAT_TOP_Z = 8  # 0.44 m
LEFT, RIGHT = -16, 15
FRONT, BACK = -4, 7
BACK_TOP_Z = 15
SEAT_SLAT_Y0S = (-4, 0, 4)
LEG_X0S = (-14, -1, 12)
WEAR_RULES = wear_rules(
    {
        "wood_top": ("grime", "wood_dark"),
        "steel_dark": ("rust",),
        "pipe_steel": ("rust",),
    },
    stain_count=18,
    chip_keys=frozenset({"wood_top"}),
)


def _add_frame(g: VoxelGrid) -> None:
    for x0 in LEG_X0S:
        g.fill_box((x0, -3, 0), (x0 + 1, 6, 6), "steel_dark")
    g.fill_box((LEFT, FRONT, 6), (RIGHT, BACK, 6), "steel_dark")
    g.fill_box((LEFT, FRONT, 3), (RIGHT, FRONT, 3), "pipe_steel")


def _add_seat(g: VoxelGrid) -> None:
    for y0 in SEAT_SLAT_Y0S:
        g.fill_box((LEFT, y0, 7), (RIGHT, y0 + 2, SEAT_TOP_Z), "wood_top")


def _add_back(g: VoxelGrid) -> None:
    g.fill_box((LEFT, BACK - 1, 9), (RIGHT, BACK, BACK_TOP_Z), "wood_top")
    for x0 in LEG_X0S:
        g.recolor_box((x0, BACK - 1, 9), (x0 + 1, BACK - 1, BACK_TOP_Z), "steel_dark")


def _add_worn_detail(g: VoxelGrid) -> None:
    # spray tag across the backrest, seen from the aisle
    for step in range(7):
        g.recolor_box((-9 + step, BACK - 1, 10 + step), (-9 + step, BACK - 1, 11 + step),
                      "graffiti_pink")
    # tape over a split slat and a couple of ground-in blobs of old gum
    g.recolor_box((2, 0, SEAT_TOP_Z), (5, 1, SEAT_TOP_Z), "tape_grey")
    g.recolor_box((-6, -2, SEAT_TOP_Z), (-5, -1, SEAT_TOP_Z), "grime")
    g.recolor_box((8, -3, SEAT_TOP_Z), (8, -2, SEAT_TOP_Z), "grime")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_seat(g)
    _add_back(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("bench", _clean_grid(), WEAR_RULES, _add_worn_detail)
