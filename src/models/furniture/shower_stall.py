"""Corner shower stall in one cell, backing onto the cell's +Y edge. Unpowered.

A raised tray with a lip and drain, tiled back wall, glass side panels and a
curtain bunched over on the left so the fittings stay visible from the front.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -7, 6
FRONT, BACK = -7, 7
TRAY_Z = 2  # deck, 0.11 m up
TRAY_TOP_Z = 3
TILE_TOP_Z = 30
GLASS_TOP_Z = 28
CURTAIN_Z = (18, 28)
WEAR_RULES = wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime", "rust"),
        "pipe_steel": ("rust",),
        "chrome": ("rust",),
    },
    stain_count=12,
    chip_keys=frozenset({"tech_white"}),
)


def _add_tray(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 0), (RIGHT, BACK - 1, TRAY_Z), "tech_white")
    g.fill_box((LEFT, FRONT, TRAY_TOP_Z), (RIGHT, FRONT, TRAY_TOP_Z), "tech_white")
    g.fill_box((LEFT, FRONT, TRAY_TOP_Z), (LEFT, BACK - 1, TRAY_TOP_Z), "tech_white")
    g.fill_box((RIGHT, FRONT, TRAY_TOP_Z), (RIGHT, BACK - 1, TRAY_TOP_Z), "tech_white")
    g.recolor_box((LEFT + 2, FRONT + 2, TRAY_Z), (RIGHT - 2, BACK - 2, TRAY_Z), "tech_grey")
    g.recolor_box((-1, -2, TRAY_Z), (0, -1, TRAY_Z), "steel_dark")
    g.set((-1, -2, TRAY_Z), "chrome")
    g.set((0, -2, TRAY_Z), "chrome")


def _add_wall(g: VoxelGrid) -> None:
    g.fill_box((LEFT, BACK - 1, TRAY_TOP_Z), (RIGHT, BACK, TILE_TOP_Z), "tech_grey")
    for x in (-3, 1):
        g.recolor_box((x, BACK - 1, TRAY_TOP_Z), (x, BACK - 1, TILE_TOP_Z), "bezel")
    for z in (12, 21):
        g.recolor_box((LEFT, BACK - 1, z), (RIGHT, BACK - 1, z), "bezel")


def _add_glass(g: VoxelGrid) -> None:
    # screens cover the back half of each side so the stall stays walk-in
    for x in (LEFT, RIGHT):
        g.fill_box((x, -1, TRAY_TOP_Z), (x, BACK - 2, GLASS_TOP_Z), "vend_glass")
        g.fill_box((x, -1, TRAY_TOP_Z), (x, -1, GLASS_TOP_Z), "chrome")
        g.fill_box((x, BACK - 2, TRAY_TOP_Z), (x, BACK - 2, GLASS_TOP_Z), "chrome")


def _add_curtain(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, GLASS_TOP_Z + 1), (RIGHT, FRONT, GLASS_TOP_Z + 1), "pipe_steel")
    for x0, x1 in ((-6, -1),):
        g.fill_box((x0, FRONT, CURTAIN_Z[0]), (x1, FRONT, CURTAIN_Z[1]), "tape_grey")
    for x in (LEFT + 2, LEFT + 5, -4):
        g.recolor_box((x, FRONT, CURTAIN_Z[0]), (x, FRONT, CURTAIN_Z[1]), "tech_grey")


def _add_fittings(g: VoxelGrid) -> None:
    g.fill_box((0, 4, 24), (0, BACK - 2, 24), "chrome")
    g.fill_box((-1, 3, 23), (1, 4, 24), "chrome")
    g.fill_box((-1, BACK - 2, 16), (0, BACK - 2, 16), "chrome")
    for x in (-3, 2):
        g.fill_box((x, BACK - 2, 16), (x, BACK - 2, 16), "chrome")
    g.fill_box((-4, 4, 13), (1, 5, 13), "bezel")
    g.set((-3, 4, 14), "seat_red")
    g.set((-2, 4, 14), "tech_white")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((LEFT + 2, FRONT + 2, TRAY_Z), (RIGHT - 2, -2, TRAY_Z), "grime")
    g.recolor_box((-1, -2, TRAY_Z), (0, -1, TRAY_Z), "rust")
    # crack through the left panel, patched with tape
    g.clear_box((LEFT, -1, 10), (LEFT, -1, 14))
    g.recolor_box((LEFT, -2, 12), (LEFT, 0, 12), "tape_grey")
    for step in range(4):
        g.recolor_box((-5 + step, FRONT, 1 + step), (-5 + step, FRONT, 2 + step),
                      "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_tray(g)
    _add_wall(g)
    _add_glass(g)
    _add_curtain(g)
    _add_fittings(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("shower_stall", _clean_grid(), WEAR_RULES, _add_worn_detail)
