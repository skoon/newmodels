"""Low coffee table with a magazine shelf and bar clutter. Unpowered, freestanding."""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -7, 6
FRONT, BACK = -7, 6
TOP_Z = 11
WEAR_RULES = wear_rules(
    {
        "wood_top": ("grime", "wood_dark"),
        "steel_dark": ("rust",),
        "chrome": ("grime",),
    },
    stain_count=10,
    chip_keys=frozenset({"wood_top"}),
)


def _add_frame(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 10), (RIGHT, BACK, TOP_Z), "wood_top")
    g.recolor_box((LEFT, FRONT, 10), (RIGHT, BACK, 10), "steel_dark")
    for x0 in (LEFT, RIGHT - 1):
        for y0 in (FRONT, BACK - 1):
            g.fill_box((x0, y0, 0), (x0 + 1, y0 + 1, 9), "steel_dark")
    g.fill_box((-5, -5, 4), (4, 4, 4), "wood_dark")
    g.fill_box((LEFT, FRONT, 5), (LEFT + 1, FRONT + 1, 9), "steel_dark")


def _add_clutter(g: VoxelGrid) -> None:
    g.fill_box((-1, -3, TOP_Z + 1), (2, 0, TOP_Z + 1), "tape_grey")
    g.recolor_box((0, -2, TOP_Z + 1), (1, -1, TOP_Z + 1), "tech_white")
    g.fill_box((-4, -5, TOP_Z + 1), (-3, -4, TOP_Z + 2), "tech_white")
    g.set((-4, -5, TOP_Z + 2), "chrome")
    g.fill_box((3, -5, TOP_Z + 1), (4, -4, TOP_Z + 2), "vend_glass")
    g.set((3, -5, TOP_Z + 2), "chrome")
    g.fill_box((-6, 3, TOP_Z + 1), (-5, 4, TOP_Z + 1), "chrome")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-3, 1, TOP_Z), (0, 3, TOP_Z), "grime")
    g.recolor_box((2, FRONT, TOP_Z), (5, FRONT, TOP_Z), "tape_grey")
    g.recolor_box((LEFT, FRONT, 0), (LEFT + 1, FRONT + 1, 9), "rust")
    for step in range(5):
        g.recolor_box((-6 + step, FRONT, 8 + step), (-6 + step, FRONT, 9 + step),
                      "graffiti_pink")
    g.clear_box((4, 4, 4), (4, 5, 4))


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_clutter(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("coffee_table", _clean_grid(), WEAR_RULES, _add_worn_detail)
