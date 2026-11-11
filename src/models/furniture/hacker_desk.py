"""Two-cell hacker desk: three monitors, keyboard and a tower. The user sits at -Y."""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 1)
WEAR_RULES = wear_rules(
    {
        "desk_top": ("grime",),
        "steel_dark": ("rust",),
        "rack_black": ("grime",),
        "bezel": ("grime",),
    },
    stain_count=20,
    chip_keys=frozenset({"desk_top", "rack_black"}),
)

TOP_Z = 15  # first free cell above the desk surface
SCREEN_Y = 3


def _add_frame(g: VoxelGrid) -> None:
    g.fill_box((-15, -6, 13), (14, 5, 14), "desk_top")
    for x in (-15, 13):
        for y in (-6, 4):
            g.fill_box((x, y, 0), (x + 1, y + 1, 12), "steel_dark")
    g.fill_box((-13, 5, 6), (12, 5, 12), "steel_dark")
    g.fill_box((-13, -6, 12), (12, -6, 12), "neon_magenta")


def _add_tower(g: VoxelGrid) -> None:
    g.fill_box((8, -3, 0), (12, 4, 12), "rack_black")
    g.recolor_box((11, -3, 2), (11, -3, 9), "neon_cyan")
    g.set((9, -3, 10), "led_green")


def _add_monitor(g: VoxelGrid, x0: int, x1: int, z0: int, z1: int) -> None:
    """Bezel slab on a stand; the display is the slab's inset front face."""
    mid = (x0 + x1) // 2
    g.fill_box((mid - 1, SCREEN_Y, TOP_Z), (mid + 1, SCREEN_Y + 1, TOP_Z), "steel_dark")
    g.fill_box((mid, SCREEN_Y + 1, TOP_Z + 1), (mid, SCREEN_Y + 1, z0 - 1), "steel_dark")
    g.fill_box((x0, SCREEN_Y, z0), (x1, SCREEN_Y + 1, z1), "bezel")
    g.recolor_box((x0 + 1, SCREEN_Y, z0 + 1), (x1 - 1, SCREEN_Y, z1 - 1), "vend_glass")


def _add_displays(g: VoxelGrid) -> None:
    _add_monitor(g, -6, 5, 18, 26)
    for row, length in enumerate((7, 4, 8, 5, 6)):
        z = 24 - row
        g.recolor_box((-4, SCREEN_Y, z), (-4 + length - 1, SCREEN_Y, z), "led_green")

    _add_monitor(g, -15, -8, 17, 24)
    for column, height in enumerate((2, 4, 3, 5)):
        x = -13 + column
        g.recolor_box((x, SCREEN_Y, 18), (x, SCREEN_Y, 18 + height - 1), "neon_magenta")

    _add_monitor(g, 7, 14, 17, 24)
    g.recolor_box((8, SCREEN_Y, 18), (13, SCREEN_Y, 23), "neon_cyan")
    g.recolor_box((9, SCREEN_Y, 22), (12, SCREEN_Y, 22), "vend_glass")
    g.recolor_box((9, SCREEN_Y, 20), (11, SCREEN_Y, 20), "vend_glass")


def _add_desktop_items(g: VoxelGrid) -> None:
    g.fill_box((-5, -4, TOP_Z), (4, -2, TOP_Z), "bezel")
    for x in range(-5, 5):
        for y in (-4, -3, -2):
            if (x + y) % 2 == 0:
                g.set((x, y, TOP_Z), "key_grey")
    g.set((7, -3, TOP_Z), "key_grey")
    g.fill_box((-10, -3, TOP_Z), (-10, -3, TOP_Z + 1), "tech_white")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_tower(g)
    _add_displays(g)
    _add_desktop_items(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("hacker_desk", _clean_grid(), WEAR_RULES)
