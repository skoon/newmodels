"""Public street terminal: screen housing on a post with a keypad shelf. Front faces -Y."""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
WEAR_RULES = wear_rules({
    "vend_body": ("rust", "grime"),
    "vend_panel": ("grime",),
    "vend_base": ("rust",),
    "post_grey": ("rust", "grime"),
})

SCREEN_Y = -2


def _add_screen(g: VoxelGrid) -> None:
    g.fill_box((-6, SCREEN_Y, 18), (5, 3, 29), "vend_body")
    g.fill_box((-6, SCREEN_Y, 30), (5, 3, 30), "vend_base")
    g.recolor_box((-6, SCREEN_Y, 30), (5, SCREEN_Y, 30), "neon_magenta")
    g.recolor_box((-5, SCREEN_Y, 20), (4, SCREEN_Y, 28), "neon_cyan")
    # dark UI rows on the display
    g.recolor_box((-4, SCREEN_Y, 26), (1, SCREEN_Y, 26), "vend_glass")
    g.recolor_box((-4, SCREEN_Y, 24), (3, SCREEN_Y, 24), "vend_glass")
    g.recolor_box((-4, SCREEN_Y, 22), (-1, SCREEN_Y, 22), "vend_glass")


def _add_keypad(g: VoxelGrid) -> None:
    g.fill_box((-5, -4, 15), (4, -1, 17), "vend_panel")
    for x in (-4, -2, 0, 2):
        g.set((x, -3, 17), "chrome")
    g.set((4, -3, 17), "led_green")


def _add_antenna(g: VoxelGrid) -> None:
    g.fill_box((4, 2, 31), (4, 2, 33), "chrome")
    g.set((4, 2, 34), "laser_red")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-4, -3, 0), (3, 4, 1), "vend_base")
    g.fill_box((-2, 0, 2), (1, 3, 17), "post_grey")
    _add_screen(g)
    _add_keypad(g)
    _add_antenna(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("street_terminal", _clean_grid(), WEAR_RULES)
