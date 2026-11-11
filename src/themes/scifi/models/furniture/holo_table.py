"""Holo-table: bridge star-chart briefing table with recessed projector and glowing green wireframe map."""

from themes.scifi.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Heavy octagonal base pedestal on floor (z=0..2, x=-6..5, y=-6..5)
    g.fill_box((-6, -6, 0), (5, 5, 2), "hull_dark")
    # Pedestal neck (z=3..6, x=-4..3, y=-4..3)
    g.fill_box((-4, -4, 3), (3, 3, 6), "hull_grey")

    # Tabletop console surface (z=7..8, x=-7..6, y=-7..6)
    g.fill_box((-7, -7, 7), (6, 6, 8), "hull_dark")
    g.recolor_box((-6, -6, 8), (5, 5, 8), "carbon_black")

    # Outer tactical touch interfaces
    for x in (-5, 4):
        g.fill_box((x, -6, 8), (x + 1, -6, 8), "terminal_green")
        g.fill_box((x, 5, 8), (x + 1, 5, 8), "terminal_green")

    # Central holographic projector emitter pit (z=8)
    g.fill_box((-3, -3, 8), (2, 2, 8), "hull_grey")
    g.fill_box((-2, -2, 8), (1, 1, 8), "warp_plasma_cyan")

    # Floating 3D holographic star-chart grid hovering above table (z=11..16)
    for z in (11, 14):
        g.fill_box((-3, -3, z), (2, 2, z), "terminal_green")
        g.clear_box((-2, -2, z), (1, 1, z))
    # Pulsing core star in center of holo volume
    g.fill_box((-1, -1, 12), (0, 0, 13), "warp_plasma_cyan")

    return furniture_variants("holo_table", g, DEFAULT_WEAR_RULES)
