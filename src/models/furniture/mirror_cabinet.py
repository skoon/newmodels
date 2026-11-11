"""Tall mirror cabinet, back on the cell's +Y edge. Lit strip, so it powers.

A painted lower carcass with a recessed kick, two mirror doors above a mullion,
chrome pulls and a neon strip washing light down the glass.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -6, 5
FRONT, BACK = 2, 7
KICK_Z = 1
DOOR_Z = (14, 26)
STRIP_Z = 27
TOP_Z = 30
WEAR_RULES = wear_rules(
    {
        "steel_dark": ("rust",),
        "tech_white": ("grime", "tech_grey"),
        "chrome": ("grime",),
    },
    stain_count=11,
    chip_keys=frozenset({"steel_dark", "tech_white"}),
)


def _add_carcass(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT + 1, 0), (RIGHT, BACK, KICK_Z), "tech_grey")
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, TOP_Z), "steel_dark")
    g.recolor_box((LEFT, FRONT, 3), (RIGHT, FRONT, 12), "tech_white")
    g.recolor_box((LEFT, FRONT, 12), (RIGHT, FRONT, 12), "bezel")


def _add_doors(g: VoxelGrid) -> None:
    g.recolor_box((LEFT + 1, FRONT, DOOR_Z[0]), (RIGHT - 1, FRONT, DOOR_Z[1]), "chrome")
    for x in (LEFT, RIGHT, -1):
        g.recolor_box((x, FRONT, DOOR_Z[0]), (x, FRONT, DOOR_Z[1]), "bezel")
    for z in DOOR_Z:
        g.recolor_box((LEFT, FRONT, z), (RIGHT, FRONT, z), "bezel")
    for x0 in (-3, 1):
        g.fill_box((x0, FRONT - 1, 20), (x0 + 1, FRONT - 1, 22), "chrome")


def _add_light(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, STRIP_Z), (RIGHT, FRONT, STRIP_Z), "neon_cyan")
    g.fill_box((LEFT, FRONT, TOP_Z - 1), (RIGHT, BACK, TOP_Z), "steel_dark")
    g.set((RIGHT - 1, FRONT, 13), "led_green")


def _add_worn_detail(g: VoxelGrid) -> None:
    # chipped mirror corners and tape across the mullion
    g.clear_box((LEFT + 1, FRONT, DOOR_Z[1]), (LEFT + 2, FRONT, DOOR_Z[1]))
    g.clear_box((RIGHT - 1, FRONT, DOOR_Z[0]), (RIGHT - 1, FRONT, DOOR_Z[0] + 1))
    g.recolor_box((-1, FRONT, 18), (-1, FRONT, 20), "tape_grey")
    # rust bleeding down from the strip, tag on the painted lower panel
    g.recolor_box((LEFT, FRONT, 26), (RIGHT, FRONT, 26), "rust")
    for step in range(5):
        g.recolor_box((2 - step, FRONT, 5 + step), (2 - step, FRONT, 6 + step),
                      "graffiti_pink")
    g.recolor_box((LEFT, FRONT + 1, 0), (LEFT + 2, BACK, 0), "rust")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_carcass(g)
    _add_doors(g)
    _add_light(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("mirror_cabinet", _clean_grid(), WEAR_RULES, _add_worn_detail)
