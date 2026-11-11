"""Steel staff locker in one cell, back on the cell's +Y edge. Unpowered.

Two vented doors with chrome pulls and a blank nameplate, standing on a plinth
so it lines up with the counter and rack pieces.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -7, 6
FRONT, BACK = 0, 7
TOP_Z = 30
WEAR_RULES = wear_rules(
    {
        "post_grey": ("grime", "rust"),
        "steel_dark": ("rust",),
        "chrome": ("grime",),
    },
    stain_count=12,
    chip_keys=frozenset({"post_grey", "steel_dark"}),
)


def _add_body(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT + 1, 0), (RIGHT, BACK, 1), "steel_dark")
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, TOP_Z), "post_grey")
    g.recolor_box((LEFT, FRONT, 3), (RIGHT, FRONT, TOP_Z - 1), "steel_dark")
    g.recolor_box((-1, FRONT, 3), (-1, FRONT, TOP_Z - 1), "bezel")


def _add_details(g: VoxelGrid) -> None:
    for x0 in (-5, 1):
        g.clear_box((x0, FRONT, 26), (x0 + 1, FRONT, 27))
    for x in (-2, 1):
        g.fill_box((x, FRONT - 1, 15), (x, FRONT - 1, 17), "chrome")
    g.recolor_box((-4, FRONT, 22), (-1, FRONT, 23), "tech_white")
    g.recolor_box((1, FRONT, 11), (4, FRONT, 11), "bezel")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((LEFT, FRONT, 6), (RIGHT, FRONT, 9), "rust")
    g.recolor_box((-2, FRONT, 18), (1, FRONT, 19), "tape_grey")
    g.recolor_box((LEFT, FRONT + 1, 0), (RIGHT, FRONT + 2, 1), "rust")
    g.clear_box((4, FRONT, 24), (5, FRONT, 25))
    for step in range(5):
        g.recolor_box((-6 + step, FRONT, 4 + step), (-6 + step, FRONT, 5 + step),
                      "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_body(g)
    _add_details(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("locker", _clean_grid(), WEAR_RULES, _add_worn_detail)
