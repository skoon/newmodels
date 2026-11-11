"""Server rack: stacked units with status LEDs and a cable bundle rising from the top."""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
WEAR_RULES = wear_rules({
    "rack_black": ("grime",),
    "rack_panel": ("grime", "rust"),
})

FRONT = -5
UNIT_HEIGHTS = range(2, 34, 4)


def _add_units(g: VoxelGrid) -> None:
    for row, z in enumerate(UNIT_HEIGHTS):
        g.recolor_box((-5, FRONT, z), (4, FRONT, z + 2), "rack_panel")
        g.recolor_box((-1, FRONT, z + 1), (2, FRONT, z + 1), "rack_black")
        g.set((-4, FRONT, z + 1), "led_green")
        g.set((-3, FRONT, z + 1), "led_amber" if row % 3 == 0 else "led_green")
        if row % 2 == 1:
            g.set((4, FRONT, z + 1), "neon_cyan")


def _add_side_vents(g: VoxelGrid) -> None:
    for y in range(-3, 5, 2):
        g.recolor_box((5, y, 6), (5, y, 30), "rack_panel")
        g.recolor_box((-6, y, 6), (-6, y, 30), "rack_panel")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-6, FRONT, 0), (5, 6, 35), "rack_black")
    _add_units(g)
    _add_side_vents(g)
    g.fill_box((-1, 3, 36), (0, 4, 39), "cable_black")
    g.fill_box((2, 3, 36), (2, 3, 38), "cable_black")
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("server_rack", _clean_grid(), WEAR_RULES)
