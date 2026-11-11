"""Leaning ladder towel rack, mounted to the cell's +Y wall. Unpowered.

Two uprights on cast feet, four rungs, braces into the wall and towels thrown
over two of the rungs.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -6, 5
FRONT, BACK = 2, 7
TOP_Z = 29
RUNGS = (7, 14, 21, 28)
WEAR_RULES = wear_rules(
    {
        "pipe_steel": ("rust",),
        "chrome_dark": ("rust",),
        "tech_white": ("grime", "tech_grey"),
        "seat_red": ("grime",),
    },
    stain_count=9,
    chip_keys=frozenset({"tech_white"}),
)


def _add_frame(g: VoxelGrid) -> None:
    for x0 in (LEFT, RIGHT - 1):
        g.fill_box((x0, 3, 0), (x0 + 1, 4, TOP_Z), "pipe_steel")
        g.fill_box((x0, FRONT, 0), (x0 + 1, 5, 1), "chrome_dark")
        g.fill_box((x0, 5, 24), (x0 + 1, BACK, 26), "pipe_steel")
    for z in RUNGS:
        g.fill_box((LEFT, 3, z), (RIGHT, 4, z), "pipe_steel")


def _add_towels(g: VoxelGrid) -> None:
    g.fill_box((-5, 2, 14), (0, 5, 15), "tech_white")
    g.fill_box((-5, 2, 9), (0, 3, 13), "tech_white")
    g.fill_box((-5, 4, 10), (0, 5, 13), "tech_white")
    g.fill_box((-3, 2, 21), (2, 5, 22), "seat_red")
    g.fill_box((-3, 2, 17), (2, 3, 20), "seat_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    for x0 in (LEFT, RIGHT - 1):
        g.recolor_box((x0, 3, 0), (x0 + 1, 4, 5), "rust")
    g.recolor_box((-1, 2, 10), (1, 2, 12), "grime")
    g.recolor_box((0, 2, 17), (1, 2, 18), "tape_grey")
    # frayed hem on the white towel
    g.clear_box((-4, 2, 9), (-2, 2, 9))
    for step in range(4):
        g.recolor_box((-3 + step, 2, 20 + step), (-3 + step, 2, 20 + step),
                      "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_towels(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("towel_rack", _clean_grid(), WEAR_RULES, _add_worn_detail)
