"""Street noodle cart in a two-cell footprint.

Customers order from -Y; the vendor works behind the counter at +Y. A lit sign
hangs from the canopy over the front so the cart reads from across the street.
Both ends run flush with the cell edges so carts can line up along a wall.
"""

from dataclasses import replace

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 1)
COUNTER_TOP_Z = 13  # counter surface: 0.72 m, bar-stool height
WEAR_RULES = wear_rules(
    {
        "wood_dark": ("grime",),
        "wood_top": ("grime", "wood_dark"),
        "vend_base": ("rust", "grime"),
        "vend_panel": ("grime",),
        "post_grey": ("rust", "grime"),
    },
    stain_count=22,
    chip_keys=frozenset({"wood_dark", "vend_panel"}),
)

LEFT, RIGHT = -16, 15
FRONT, BACK = -6, 3
SIGN_Z = (18, 23)
GLYPH_X0S = (-12, -3, 8)
GLYPH_W = 6
# The canopy roof hides the counter from the default elevated preview camera,
# so this piece is previewed from closer to counter height.
PREVIEW_DIR = (1.0, -1.0, 0.16)


def _add_cart(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, 12), "wood_dark")
    g.fill_box((LEFT + 1, FRONT, 0), (RIGHT - 1, BACK - 1, 1), "vend_base")
    for x in (LEFT, RIGHT):
        g.fill_box((x, FRONT, 2), (x, BACK, 12), "post_grey")
    # slatted skirt with a lighter top rail and a neon underglow
    for x in range(LEFT + 3, RIGHT - 1, 4):
        g.recolor_box((x, FRONT, 3), (x, FRONT, 11), "vend_panel")
    g.recolor_box((LEFT, FRONT, 12), (RIGHT, FRONT, 12), "wood_top")
    g.recolor_box((LEFT, FRONT, 2), (RIGHT, FRONT, 2), "neon_cyan")
    g.fill_box((LEFT, FRONT - 1, COUNTER_TOP_Z), (RIGHT, BACK, COUNTER_TOP_Z), "wood_top")


def _add_canopy(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT - 2, 26), (RIGHT, BACK, 27), "post_grey")
    for x in (LEFT, RIGHT):
        for y in (FRONT, BACK):
            g.fill_box((x, y, COUNTER_TOP_Z + 1), (x, y, 25), "post_grey")
    for x in range(LEFT + 4, RIGHT - 2, 6):
        g.set((x, -1, 25), "neon_yellow")


def _add_sign(g: VoxelGrid) -> None:
    g.fill_box((LEFT + 1, FRONT - 2, SIGN_Z[0]), (RIGHT - 1, FRONT - 2, SIGN_Z[1]), "bezel")
    g.fill_box((LEFT + 1, FRONT - 2, SIGN_Z[0] - 1), (RIGHT - 1, FRONT - 2, SIGN_Z[0] - 1),
               "neon_cyan")
    for x in (LEFT + 6, RIGHT - 6):
        g.fill_box((x, FRONT - 2, SIGN_Z[1] + 1), (x, FRONT - 2, 25), "post_grey")
    for x0 in GLYPH_X0S:
        g.recolor_box((x0, FRONT - 2, 19), (x0 + GLYPH_W - 1, FRONT - 2, 22), "neon_magenta")
        # gaps so each block reads as a character rather than a bright rectangle
        g.recolor_box((x0 + 2, FRONT - 2, 19), (x0 + 2, FRONT - 2, 22), "bezel")
        g.recolor_box((x0, FRONT - 2, 21), (x0 + GLYPH_W - 1, FRONT - 2, 21), "bezel")


def _add_back_shelf(g: VoxelGrid) -> None:
    g.fill_box((LEFT + 1, BACK, 14), (RIGHT - 1, BACK, 20), "vend_panel")
    g.recolor_box((LEFT + 1, BACK, 20), (RIGHT - 1, BACK, 20), "steel")
    for index, x in enumerate(range(LEFT + 3, RIGHT - 3, 4)):
        key = ("neon_yellow", "neon_cyan", "led_green")[index % 3]
        g.fill_box((x, BACK - 1, 14), (x, BACK - 1, 16), key)


def _add_counter(g: VoxelGrid) -> None:
    # stock pot with a glowing broth
    g.fill_box((-9, -3, 14), (-5, 0, 15), "steel")
    g.recolor_box((-9, -3, 15), (-5, 0, 15), "chrome")
    g.recolor_box((-8, -2, 16), (-6, -1, 16), "neon_yellow")
    # chopping board and a stack of bowls
    g.fill_box((-2, -3, 14), (1, 0, 14), "scrap_brown")
    g.fill_box((4, -2, 14), (6, 0, 15), "tech_white")
    # price screen angled at the street side
    g.fill_box((10, -2, 14), (12, -2, 14), "steel_dark")
    g.fill_box((9, -2, 15), (13, -2, 18), "bezel")
    g.recolor_box((10, -2, 16), (12, -2, 16), "neon_cyan")
    g.recolor_box((10, -2, 17), (11, -2, 17), "vend_glass")


def _add_worn_detail(g: VoxelGrid) -> None:
    # spray tag across the right end panel
    for step in range(6):
        g.recolor_box((RIGHT, 1 - step, 4 + step), (RIGHT, 1 - step, 4 + step), "graffiti_pink")
        g.recolor_box((RIGHT, -2 + step, 4 + step), (RIGHT, -2 + step, 4 + step),
                      "graffiti_pink")
    # taped repair and a clipped cable on the front skirt
    g.recolor_box((-4, FRONT, 6), (1, FRONT, 6), "tape_grey")
    g.recolor_box((-4, FRONT, 7), (-2, FRONT, 7), "tape_grey")
    g.recolor_box((2, FRONT, 3), (2, FRONT, 8), "cable_black")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_cart(g)
    _add_canopy(g)
    _add_sign(g)
    _add_back_shelf(g)
    _add_counter(g)
    return g


def build() -> list[ModelSpec]:
    specs = furniture_variants("noodle_stand", _clean_grid(), WEAR_RULES, _add_worn_detail)
    return [replace(spec, preview_dir=PREVIEW_DIR) for spec in specs]
