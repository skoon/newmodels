"""Neon shop sign hung on the cell's +Y wall. Powered, so it has off variants.

A black housing with a magenta chevron and cyan border tubes, fed by a conduit
running down the wall to a junction box on the floor.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -7, 6
FRONT, BACK = 3, 7
SIGN_Z = (12, 27)
GLYPH_Y = FRONT - 1
WEAR_RULES = wear_rules(
    {
        "rack_black": ("grime", "rust"),
        "steel_dark": ("rust",),
        "cable_black": ("grime",),
    },
    stain_count=9,
    chip_keys=frozenset({"rack_black"}),
)


def _add_housing(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, SIGN_Z[0]), (RIGHT, BACK, SIGN_Z[1]), "rack_black")
    for z in SIGN_Z:
        g.recolor_box((LEFT, FRONT, z), (RIGHT, BACK, z), "bezel")
    for x in (LEFT, RIGHT):
        g.recolor_box((x, FRONT, SIGN_Z[0]), (x, BACK, SIGN_Z[1]), "bezel")


def _add_tubes(g: VoxelGrid) -> None:
    for x in (LEFT + 1, RIGHT - 1):
        g.fill_box((x, GLYPH_Y, SIGN_Z[0] + 2), (x, GLYPH_Y, SIGN_Z[1] - 2), "neon_cyan")
    for z in (SIGN_Z[0] + 2, SIGN_Z[1] - 2):
        g.fill_box((LEFT + 1, GLYPH_Y, z), (RIGHT - 1, GLYPH_Y, z), "neon_cyan")
    for step in range(6):
        g.set((-3 + step, GLYPH_Y, 15 + step), "neon_magenta")
        g.set((-3 + step, GLYPH_Y, 24 - step), "neon_magenta")
    for x in (-5, 3):
        g.set((x, GLYPH_Y, SIGN_Z[0] + 4), "led_amber")
        g.set((x, GLYPH_Y, SIGN_Z[1] - 4), "led_amber")


def _add_conduit(g: VoxelGrid) -> None:
    g.fill_box((-6, BACK - 1, 0), (-5, BACK, SIGN_Z[0] - 1), "cable_black")
    g.fill_box((-7, BACK - 2, 0), (-4, BACK, 2), "steel_dark")
    g.recolor_box((-7, BACK - 2, 2), (-4, BACK, 2), "tech_grey")
    for z in (5, 9):
        g.recolor_box((-6, BACK - 1, z), (-5, BACK, z), "pipe_steel")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.clear_box((1, GLYPH_Y, 17), (2, GLYPH_Y, 19))  # dead segment of the chevron
    g.recolor_box((-6, BACK - 1, 6), (-5, BACK, 7), "tape_grey")
    g.recolor_box((LEFT, FRONT, SIGN_Z[1]), (RIGHT, FRONT, SIGN_Z[1]), "rust")
    g.recolor_box((-7, BACK - 2, 0), (-4, BACK, 0), "rust")
    for step in range(4):
        g.recolor_box((3 - step, FRONT, SIGN_Z[0] + 1 + step),
                      (3 - step, FRONT, SIGN_Z[0] + 1 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_conduit(g)
    _add_housing(g)
    _add_tubes(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("neon_sign", _clean_grid(), WEAR_RULES, _add_worn_detail)
