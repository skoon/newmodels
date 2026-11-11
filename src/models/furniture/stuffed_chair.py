"""Stuffed armchair: vinyl cushions on a dark wood frame. Unpowered.

Faces -Y like the rest of the furniture. Chunky rolled arms and a tall tufted
back, so it reads as the beat-up chair in a back room rather than office kit.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
SEAT_TOP_Z = 9  # seated surface: 0.50 m
LEFT, RIGHT = -7, 6
FRONT, BACK = -6, 6
ARM_TOP_Z = 13
BACK_TOP_Z = 17
WEAR_RULES = wear_rules(
    {
        "seat_red": ("grime", "wood_dark"),
        "wood_dark": ("grime",),
        "wood_top": ("grime",),
    },
    stain_count=8,
    chip_keys=frozenset({"seat_red"}),
)


def _add_frame(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 3), (RIGHT, BACK, SEAT_TOP_Z - 2), "wood_dark")
    for x0 in (LEFT, RIGHT - 1):
        for y0 in (FRONT, BACK - 1):
            g.fill_box((x0, y0, 0), (x0 + 1, y0 + 1, 2), "wood_dark")


def _add_seat(g: VoxelGrid) -> None:
    g.fill_box((LEFT + 3, FRONT, SEAT_TOP_Z - 1), (RIGHT - 3, BACK - 3, SEAT_TOP_Z),
               "seat_red")
    # piping along the front edge of the cushion
    g.recolor_box((LEFT + 3, FRONT, SEAT_TOP_Z), (RIGHT - 3, FRONT, SEAT_TOP_Z), "wood_dark")


def _add_back(g: VoxelGrid) -> None:
    g.fill_box((LEFT + 1, BACK - 3, SEAT_TOP_Z - 1), (RIGHT - 1, BACK, BACK_TOP_Z), "seat_red")
    mid = BACK - 3
    for x in range(LEFT + 3, RIGHT - 2, 4):
        for z in (12, 15):
            g.recolor_box((x, mid, z), (x + 1, mid, z), "wood_dark")
    g.recolor_box((LEFT + 1, mid, BACK_TOP_Z), (RIGHT - 1, BACK, BACK_TOP_Z), "wood_dark")


def _add_arms(g: VoxelGrid) -> None:
    for x0 in (LEFT, RIGHT - 2):
        g.fill_box((x0, FRONT, SEAT_TOP_Z - 1), (x0 + 2, BACK - 2, ARM_TOP_Z), "seat_red")
        # drop the outer top row so the arm reads as a rounded roll
        g.clear_box((x0, FRONT, ARM_TOP_Z), (x0, BACK - 2, ARM_TOP_Z))


def _add_worn_detail(g: VoxelGrid) -> None:
    # torn arm: the outer layer is ripped away and the stuffing shows through
    g.clear_box((RIGHT, FRONT, 11), (RIGHT, FRONT + 2, 12))
    g.recolor_box((RIGHT - 1, FRONT, 11), (RIGHT - 1, FRONT + 2, 12), "shoe_white")
    # cigarette burns on the cushion, a taped split across the back
    g.recolor_box((1, -1, SEAT_TOP_Z), (3, 0, SEAT_TOP_Z), "grime")
    g.recolor_box((-3, BACK - 3, 14), (1, BACK - 3, 14), "tape_grey")
    g.recolor_box((2, BACK - 3, 15), (2, BACK - 3, 15), "tape_grey")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_seat(g)
    _add_back(g)
    _add_arms(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("stuffed_chair", _clean_grid(), WEAR_RULES, _add_worn_detail)
