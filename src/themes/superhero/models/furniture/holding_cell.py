"""Holding cell: energy-shielded maximum security containment cell with glowing blue containment grid."""

from themes.superhero.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Armored base plinth on floor (z=0..1, x=-7..6, y=-6..5)
    g.fill_box((-7, -6, 0), (6, 5, 1), "armor_dark")
    g.recolor_box((-6, -5, 1), (5, 4, 1), "carbon_fiber")

    # 4 heavy corner stasis containment pillars (z=2..20)
    for x0 in (-7, 5):
        for y0 in (-6, 4):
            g.fill_box((x0, y0, 2), (x0 + 1, y0 + 1, 20), "armor_dark")
            g.recolor_box((x0, y0, 2), (x0 + 1, y0 + 1, 3), "armor_silver")
            g.recolor_box((x0, y0, 19), (x0 + 1, y0 + 1, 20), "armor_silver")

    # Top ceiling containment cap (z=20..21)
    g.fill_box((-7, -6, 20), (6, 5, 21), "armor_dark")

    # Glowing blue energy barrier beam emitters on front and sides (z=4..18)
    for z in (6, 11, 16):
        # Front energy bars
        g.fill_box((-5, -6, z), (4, -6, z), "reactor_glow_blue")
        # Left and right energy bars
        g.fill_box((-7, -4, z), (-7, 3, z), "reactor_glow_blue")
        g.fill_box((6, -4, z), (6, 3, z), "reactor_glow_blue")

    return furniture_variants("holding_cell", g, DEFAULT_WEAR_RULES)
