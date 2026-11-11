"""Wall-hung washbasin with a mirror, back on the cell's +Y edge. Unpowered.

The basin floats on two brackets with the waste pipe running down to the floor,
a splashback and framed mirror behind it, and the faucet arching over the bowl.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -5, 4
FRONT, BACK = -6, 7
BASIN_TOP_Z = 15  # rim: 0.88 m
MIRROR_Z = (20, 28)
INNER = ((LEFT + 1, FRONT + 1), (RIGHT - 1, 1))
WEAR_RULES = wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime", "rust"),
        "pipe_steel": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=10,
    chip_keys=frozenset({"tech_white"}),
)


def _add_basin(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 12), (RIGHT, 2, BASIN_TOP_Z), "tech_white")
    g.clear_box((*INNER[0], BASIN_TOP_Z - 1), (*INNER[1], BASIN_TOP_Z))
    g.recolor_box((*INNER[0], BASIN_TOP_Z - 2), (*INNER[1], BASIN_TOP_Z - 2), "tech_grey")
    g.recolor_box((-1, -2, BASIN_TOP_Z - 2), (0, -1, BASIN_TOP_Z - 2), "chrome")
    for x0, x1 in ((LEFT, LEFT + 1), (RIGHT - 1, RIGHT)):
        g.fill_box((x0, -3, 10), (x1, -1, 11), "steel_dark")
    g.fill_box((-4, FRONT + 1, 11), (3, FRONT + 1, 11), "chrome")


def _add_fittings(g: VoxelGrid) -> None:
    g.fill_box((0, 2, 16), (0, 2, 19), "chrome")
    g.fill_box((0, -2, 19), (0, 2, 19), "chrome")
    g.fill_box((0, -2, 17), (0, -2, 18), "chrome")
    for x in (-3, 3):
        g.fill_box((x, 2, 16), (x, 2, 17), "chrome")
    g.fill_box((LEFT, -5, 16), (LEFT, -4, 17), "tech_white")
    g.set((LEFT, -4, 18), "chrome")


def _add_wall(g: VoxelGrid) -> None:
    g.fill_box((LEFT, 6, 12), (RIGHT, BACK, 18), "tech_white")
    g.fill_box((LEFT, 6, 18), (RIGHT, 6, 29), "steel_dark")
    g.recolor_box((LEFT + 1, 6, MIRROR_Z[0]), (RIGHT - 1, 6, MIRROR_Z[1]), "chrome")


def _add_plumbing(g: VoxelGrid) -> None:
    g.fill_box((-1, -3, 0), (1, -1, 0), "steel_dark")
    g.fill_box((0, -2, 1), (0, -2, 5), "pipe_steel")
    g.fill_box((0, -2, 6), (0, BACK, 6), "pipe_steel")


def _add_worn_detail(g: VoxelGrid) -> None:
    # limescale ring in the bowl, tape over a split, rusted drain
    g.recolor_box((-3, -4, BASIN_TOP_Z - 2), (2, 0, BASIN_TOP_Z - 2), "grime")
    g.recolor_box((-4, FRONT, 13), (-1, FRONT, 13), "tape_grey")
    g.recolor_box((-1, -2, 12), (0, -1, 12), "rust")
    for x, z in ((-4, 13), (-3, 13), (-2, 13), (-2, 14), (-1, 14), (0, 14), (0, 15), (1, 15)):
        g.recolor_box((x, FRONT, z), (x, FRONT, z), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_basin(g)
    _add_fittings(g)
    _add_wall(g)
    _add_plumbing(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("sink", _clean_grid(), WEAR_RULES, _add_worn_detail)
