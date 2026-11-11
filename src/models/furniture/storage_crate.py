"""Braced shipping crate in one cell. Unpowered, freestanding.

Planked sides in dark timber with steel corner braces, a battened lid and a
stencilled shipping mark.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -7, 6
FRONT, BACK = -7, 6
TOP_Z = 12
LID_Z = 13
WEAR_RULES = wear_rules(
    {
        "wood_dark": ("grime", "wood_top"),
        "steel_dark": ("rust",),
        "tape_grey": ("grime",),
    },
    stain_count=10,
    chip_keys=frozenset({"wood_dark"}),
)


def _add_box(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 0), (RIGHT, BACK, TOP_Z), "wood_dark")
    for z in (3, 7, 11):
        g.recolor_box((LEFT, FRONT, z), (RIGHT, BACK, z), "wood_top")
    for x0, y0 in ((LEFT, FRONT), (RIGHT - 1, FRONT), (LEFT, BACK - 1), (RIGHT - 1, BACK - 1)):
        g.fill_box((x0, y0, 0), (x0 + 1, y0 + 1, TOP_Z), "steel_dark")
    g.fill_box((LEFT, FRONT, LID_Z), (RIGHT, BACK, LID_Z), "wood_top")
    g.clear_box((LEFT, FRONT, LID_Z), (LEFT + 1, FRONT + 1, LID_Z))
    g.clear_box((RIGHT - 1, BACK - 1, LID_Z), (RIGHT, BACK, LID_Z))
    for x0 in (-4, 3):
        g.recolor_box((x0, FRONT, LID_Z), (x0 + 1, BACK, LID_Z), "steel_dark")


def _add_marks(g: VoxelGrid) -> None:
    g.recolor_box((-5, FRONT, 8), (-2, FRONT, 9), "tech_white")
    g.recolor_box((1, FRONT, 5), (4, FRONT, 6), "tape_grey")
    g.recolor_box((-5, FRONT, 1), (-4, FRONT, 2), "graffiti_pink")


def _add_worn_detail(g: VoxelGrid) -> None:
    # slat broken out of the front and a lid plank split
    g.clear_box((-1, FRONT, 3), (2, FRONT, 3))
    g.clear_box((1, BACK, LID_Z), (3, BACK, LID_Z))
    g.recolor_box((LEFT, FRONT, 0), (RIGHT, BACK, 1), "rust")
    g.recolor_box((4, FRONT, 8), (6, FRONT, 10), "grime")
    g.recolor_box((-3, BACK, 7), (0, BACK, 9), "tape_grey")
    for step in range(4):
        g.recolor_box((-2 + step, BACK, 1 + step), (-2 + step, BACK, 2 + step),
                      "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_box(g)
    _add_marks(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("storage_crate", _clean_grid(), WEAR_RULES, _add_worn_detail)
