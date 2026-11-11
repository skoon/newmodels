"""Two-cell bar counter segment. Customers stand at -Y, the bartender at +Y.

Both ends are flush with the cell edges so segments chain into a longer bar.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 1)
WEAR_RULES = wear_rules(
    {
        "wood_dark": ("grime",),
        "wood_top": ("grime", "wood_dark"),
        "vend_base": ("grime",),
        "steel": ("rust",),
    },
    stain_count=24,
)

LEFT, RIGHT = -16, 15
FRONT, BACK = -3, 3
BOTTLE_KEYS = ("neon_cyan", "neon_yellow", "neon_magenta")


def _add_front(g: VoxelGrid) -> None:
    g.recolor_box((LEFT, FRONT, 17), (RIGHT, FRONT, 17), "neon_magenta")
    for x in (-8, 0, 8):
        g.recolor_box((x, FRONT, 2), (x, FRONT, 16), "vend_base")
    g.fill_box((LEFT, FRONT - 1, 3), (RIGHT, FRONT - 1, 3), "steel")


def _add_bottle_shelf(g: VoxelGrid) -> None:
    g.clear_box((-14, BACK, 6), (13, BACK, 14))
    g.recolor_box((-14, BACK - 1, 6), (13, BACK - 1, 14), "vend_glass")
    g.recolor_box((-14, BACK - 1, 10), (13, BACK - 1, 10), "wood_top")
    for index, x in enumerate(range(-13, 14, 3)):
        key = BOTTLE_KEYS[index % len(BOTTLE_KEYS)]
        g.recolor_box((x, BACK - 1, 11), (x, BACK - 1, 13), key)
        g.recolor_box((x + 1, BACK - 1, 6), (x + 1, BACK - 1, 8), BOTTLE_KEYS[(index + 1) % 3])


def _add_tap(g: VoxelGrid) -> None:
    g.fill_box((4, 0, 20), (4, 0, 22), "chrome")
    g.set((4, -1, 22), "chrome")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, 17), "wood_dark")
    g.fill_box((LEFT, FRONT, 0), (RIGHT, BACK, 1), "vend_base")
    g.fill_box((LEFT, FRONT - 1, 18), (RIGHT, BACK, 19), "wood_top")
    _add_front(g)
    _add_bottle_shelf(g)
    _add_tap(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("bar_counter", _clean_grid(), WEAR_RULES)
