"""Two-cell sofa flush with both cell edges, back on the cell's +Y edge.

Vinyl cushions on a dark frame with squared arms, a tufted back and a crest
rail, so it lines up next to the stuffed chair.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 1)
LEFT, RIGHT = -16, 15
FRONT, BACK = -6, 7
SEAT_TOP_Z = 9  # 0.50 m, matches the stuffed chair
BACK_TOP_Z = 16
WEAR_RULES = wear_rules(
    {
        "seat_red": ("grime", "wood_dark"),
        "wood_dark": ("grime", "wood_top"),
        "tech_white": ("grime",),
    },
    stain_count=18,
    chip_keys=frozenset({"seat_red", "wood_dark"}),
)


def _add_frame(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 4), (RIGHT, BACK, 5), "wood_dark")
    for x0 in (-13, 11):
        for y0 in (-5, 5):
            g.fill_box((x0, y0, 0), (x0 + 1, y0 + 1, 3), "wood_dark")
    for x0 in (LEFT, RIGHT - 2):
        g.fill_box((x0, FRONT, 6), (x0 + 2, BACK, 13), "seat_red")
    g.fill_box((LEFT, 3, 6), (RIGHT, BACK, BACK_TOP_Z), "seat_red")
    g.fill_box((LEFT, 3, BACK_TOP_Z + 1), (RIGHT, BACK, BACK_TOP_Z + 1), "wood_dark")


def _add_seat(g: VoxelGrid) -> None:
    g.fill_box((-13, FRONT, 6), (12, 3, SEAT_TOP_Z), "seat_red")
    g.recolor_box((0, FRONT, SEAT_TOP_Z), (0, 3, SEAT_TOP_Z), "wood_dark")
    for x in (-9, -3, 3, 9):
        g.recolor_box((x, 3, 12), (x, 3, 13), "wood_dark")
        g.recolor_box((x, 3, 15), (x, 3, 15), "wood_dark")
    g.fill_box((9, -4, 10), (12, -1, 12), "tech_white")
    g.recolor_box((9, -4, 12), (12, -1, 12), "tech_grey")


def _add_worn_detail(g: VoxelGrid) -> None:
    # split seam torn open at the left arm, stuffing showing
    g.clear_box((-15, -4, 10), (-14, -2, 11))
    g.recolor_box((-15, -3, 10), (-14, -2, 10), "shoe_white")
    g.recolor_box((2, FRONT, SEAT_TOP_Z), (6, 1, SEAT_TOP_Z), "tape_grey")
    g.recolor_box((-6, -3, 4), (-3, 0, 4), "grime")
    g.recolor_box((4, 3, 15), (7, 3, 15), "rust")
    for step in range(6):
        g.recolor_box((13 - step, FRONT, 4 + step), (13 - step, FRONT, 4 + step),
                      "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_seat(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("sofa", _clean_grid(), WEAR_RULES, _add_worn_detail)
