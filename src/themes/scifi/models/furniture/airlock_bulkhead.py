"""Airlock bulkhead: heavy reinforced space station pressure door with hazard stripes and alert strobe."""

from themes.scifi.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Floor sill plate (z=0, x=-7..6, y=2..7)
    g.fill_box((-7, 2, 0), (6, 7, 0), "carbon_black")

    # Main door frame flush against the back wall (z=0..22, x=-7..6, y=5..7)
    g.fill_box((-7, 5, 0), (6, 7, 22), "hull_dark")
    # Door frame side jambs (x=-7..-5, 4..6)
    g.fill_box((-7, 3, 0), (-5, 6, 22), "hull_grey")
    g.fill_box((4, 3, 0), (6, 6, 22), "hull_grey")

    # Top lintel (z=19..22)
    g.fill_box((-7, 3, 19), (6, 6, 22), "hull_grey")

    # Pressure sliding door leaf in center (z=1..18, x=-4..3, y=5..6)
    g.fill_box((-4, 5, 1), (3, 6, 18), "hull_white")

    # Alternating diagonal hazard chevrons across base of door
    for x in range(-4, 4):
        key = "hazard_orange" if (x % 2 == 0) else "carbon_black"
        g.fill_box((x, 5, 2), (x, 5, 3), key)

    # Manual emergency cycle wheel in center
    g.fill_box((-1, 4, 10), (0, 4, 11), "hazard_yellow")

    # Red emergency alert warning beacon atop frame
    g.fill_box((-1, 3, 21), (0, 3, 22), "alert_strobe_red")

    return furniture_variants("airlock_bulkhead", g, DEFAULT_WEAR_RULES)
