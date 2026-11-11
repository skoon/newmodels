"""Street vending machine in a single 16x16 grid cell.

Origin is the floor center of the cell; the machine's back sits on the cell's
+Y edge so it can stand against a wall. Front faces -Y.
"""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
WEAR_RULES = wear_rules({
    "vend_body": ("rust", "grime"),
    "vend_panel": ("grime",),
    "vend_base": ("rust",),
})

FRONT = -2
PRODUCT_KEYS = ("neon_cyan", "neon_magenta", "neon_yellow")
SHELF_HEIGHTS = (11, 17, 23)


def _add_sign(g: VoxelGrid) -> None:
    g.recolor_box((-6, FRONT, 30), (5, FRONT, 32), "neon_magenta")
    # dark gaps so the band reads as three glyphs
    for x in (-3, 1):
        g.recolor_box((x, FRONT, 30), (x, FRONT, 32), "vend_glass")
    for x in (-5, -1, 3):
        g.set((x, FRONT, 31), "vend_glass")


def _add_product_window(g: VoxelGrid) -> None:
    g.clear_box((-6, FRONT, 11), (1, FRONT, 28))
    g.recolor_box((-6, FRONT + 1, 11), (1, FRONT + 1, 28), "vend_glass")
    for shelf, z in enumerate(SHELF_HEIGHTS):
        g.recolor_box((-6, FRONT + 1, z), (1, FRONT + 1, z), "vend_shelf")
        for slot, x in enumerate(range(-6, 2, 2)):
            key = PRODUCT_KEYS[(shelf + slot) % len(PRODUCT_KEYS)]
            g.recolor_box((x, FRONT + 1, z + 1), (x, FRONT + 1, z + 3), key)


def _add_control_panel(g: VoxelGrid) -> None:
    g.recolor_box((3, FRONT, 11), (5, FRONT, 28), "vend_panel")
    g.recolor_box((3, FRONT, 24), (5, FRONT, 27), "neon_cyan")
    g.recolor_box((3, FRONT, 17), (5, FRONT, 21), "vend_base")
    for x in (3, 5):
        for z in (17, 19, 21):
            g.set((x, FRONT, z), "chrome")
    g.recolor_box((4, FRONT, 14), (4, FRONT, 15), "vend_glass")
    g.set((3, FRONT, 14), "led_green")


def _add_dispense_slot(g: VoxelGrid) -> None:
    g.clear_box((-5, FRONT, 3), (0, FRONT, 7))
    g.recolor_box((-5, FRONT + 1, 3), (0, FRONT + 1, 7), "vend_glass")


def _add_trim(g: VoxelGrid) -> None:
    for x in (-7, 6):
        g.recolor_box((x, FRONT, 2), (x, FRONT, 29), "neon_cyan")
    for y in (1, 3, 5):
        g.recolor_box((-4, y, 33), (3, y, 33), "vend_base")


def _add_graffiti(g: VoxelGrid) -> None:
    for i in range(6):
        g.recolor_box((6, i, 10 + i), (6, i, 10 + i), "graffiti_pink")
        g.recolor_box((6, 5 - i, 10 + i), (6, 5 - i, 10 + i), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-7, FRONT, 2), (6, 7, 33), "vend_body")
    g.fill_box((-7, FRONT, 0), (6, 7, 1), "vend_base")
    _add_sign(g)
    _add_product_window(g)
    _add_control_panel(g)
    _add_dispense_slot(g)
    _add_trim(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("vending_machine", _clean_grid(), WEAR_RULES, _add_graffiti)
