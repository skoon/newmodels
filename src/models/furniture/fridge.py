"""Glass-door display fridge in a single cell, back on the cell's +Y edge.

The door is a cold-lit product window: the pane shows stocked shelves behind
two panes split by a mullion, with a lit brand strip over the top. Emissive, so
the batch also gets powered-off twins.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
LEFT, RIGHT = -7, 6
FRONT, BACK = -6, 7
DOOR_Y = FRONT
WINDOW_Z = (8, 27)
HEADER_Z = (29, 31)
SHELF_ZS = (10, 15, 19, 23)
HANDLE_X = RIGHT - 1
PRODUCT_KEYS = ("neon_cyan", "led_green", "neon_cyan", "neon_magenta", "neon_cyan",
                "led_green")
WEAR_RULES = wear_rules(
    {
        "tech_grey": ("rust", "grime"),
        "steel_dark": ("rust",),
        "vend_base": ("rust",),
    },
    stain_count=12,
    chip_keys=frozenset({"tech_grey"}),
)


def _add_shell(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 0), (RIGHT, BACK, 0), "vend_base")
    g.fill_box((LEFT, FRONT, 1), (RIGHT, BACK, 32), "tech_grey")
    for x in (LEFT, RIGHT):
        g.recolor_box((x, FRONT, 1), (x, BACK, 32), "steel_dark")
    g.recolor_box((LEFT, FRONT, 1), (RIGHT, FRONT, 32), "steel_dark")
    g.recolor_box((LEFT, FRONT, 1), (RIGHT, FRONT, 2), "vend_base")


def _add_window(g: VoxelGrid) -> None:
    for x0, x1 in ((LEFT + 2, -2), (0, RIGHT - 3)):
        g.clear_box((x0, DOOR_Y, WINDOW_Z[0]), (x1, DOOR_Y, WINDOW_Z[1]))
    g.recolor_box((LEFT + 2, DOOR_Y + 1, WINDOW_Z[0]), (RIGHT - 3, DOOR_Y + 1, WINDOW_Z[1]),
                  "vend_glass")
    for index, z in enumerate(SHELF_ZS):
        g.recolor_box((LEFT + 2, DOOR_Y + 1, z), (RIGHT - 3, DOOR_Y + 1, z), "vend_shelf")
        for slot, x in enumerate((LEFT + 2, -3, 1, RIGHT - 3)):
            key = PRODUCT_KEYS[(index + slot) % len(PRODUCT_KEYS)]
            g.recolor_box((x, DOOR_Y + 1, z + 1), (x, DOOR_Y + 1, z + 3), key)


def _add_door(g: VoxelGrid) -> None:
    g.fill_box((HANDLE_X, FRONT - 1, 12), (HANDLE_X, FRONT - 1, 24), "chrome")
    for z in (7, 28):
        g.recolor_box((LEFT + 1, DOOR_Y, z), (LEFT + 2, DOOR_Y, z), "chrome")
    g.recolor_box((LEFT + 2, DOOR_Y, HEADER_Z[0]), (RIGHT - 3, DOOR_Y, HEADER_Z[1]), "bezel")
    g.recolor_box((LEFT + 3, DOOR_Y, 30), (1, DOOR_Y, 30), "neon_cyan")
    g.set((3, DOOR_Y, 30), "led_green")


def _add_worn_detail(g: VoxelGrid) -> None:
    # rust bleeds out of the door seal, hinge taped over, tag on the flank
    g.recolor_box((-3, DOOR_Y, WINDOW_Z[0]), (1, DOOR_Y, WINDOW_Z[0]), "rust")
    g.recolor_box((LEFT + 1, DOOR_Y, 9), (LEFT + 1, DOOR_Y, 14), "tape_grey")
    for step in range(6):
        g.recolor_box((RIGHT, -4 + step, 6 + step), (RIGHT, -4 + step, 6 + step),
                      "graffiti_pink")
        g.recolor_box((RIGHT, -1 - step, 6 + step), (RIGHT, -1 - step, 6 + step),
                      "graffiti_pink")
    g.recolor_box((2, DOOR_Y, 3), (4, DOOR_Y, 3), "grime")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_shell(g)
    _add_window(g)
    _add_door(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("fridge", _clean_grid(), WEAR_RULES, _add_worn_detail)
