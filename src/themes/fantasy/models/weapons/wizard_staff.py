"""Wizard staff: gnarled dark wood shaft, wrapped leather grip, and glowing arcane crystal head."""

from themes.fantasy.templates.weapons import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def _character_grid() -> VoxelGrid:
    # Chunky 10-voxel long staff (y=0..9), 2 voxels thick (x=0..1)
    g = VoxelGrid()
    # Glowing arcane crystal head at tip (y=0..1, z=1..2)
    g.fill_box((0, 0, 1), (1, 1, 2), "rune_glow_cyan")
    # Twisted wooden crown holding crystal (y=1..2, z=0..3)
    g.fill_box((0, 1, 0), (1, 2, 0), "wood_dark")
    g.fill_box((0, 1, 3), (1, 2, 3), "wood_dark")
    g.fill_box((0, 2, 0), (1, 2, 3), "wood_dark")
    # Main wooden shaft (y=3..7, z=1..2)
    g.fill_box((0, 3, 1), (1, 7, 2), "oak_brown")
    # Lower leather grip (y=8, z=1..2)
    g.fill_box((0, 8, 1), (1, 8, 2), "leather_brown")
    # Iron shod base cap (y=9, z=1..2)
    g.fill_box((0, 9, 1), (1, 9, 2), "forged_iron")
    return g


def _detail_grid() -> VoxelGrid:
    # Exactly 6x resolution: 10 * 6 = 60 voxels long (y=0..59)
    g = VoxelGrid()
    # Floating faceted arcane crystal (y=0..11, z=6..14, x=-2..2)
    box(g, (0, 11), (6, 14), (-2, 2), "rune_glow_cyan")
    box(g, (2, 9), (7, 13), (-1, 1), "arcane_glow")

    # Twisted wooden prongs wrapping the crystal (y=8..15, z=2..18, x=-3..3)
    box(g, (8, 15), (2, 5), (-3, 3), "wood_dark")
    box(g, (8, 15), (15, 18), (-3, 3), "wood_dark")
    box(g, (12, 17), (4, 16), (-3, 3), "wood_dark")

    # Carved oak staff shaft (y=16..47, z=8..12, x=-2..2)
    box(g, (16, 47), (8, 12), (-2, 2), "oak_brown")
    # Decorative spiral grain
    for y in range(18, 46, 6):
        box(g, (y, y + 2), (8, 12), (-2, 2), "timber_light")

    # Leather wrapped grip section (y=48..55, z=7..13, x=-2..2)
    box(g, (48, 55), (7, 13), (-2, 2), "leather_brown")
    for y in (49, 52):
        box(g, (y, y), (7, 13), (-2, 2), "gold_coin")

    # Forged iron counterweight ferrule (y=56..59, z=7..13, x=-3..3)
    box(g, (56, 59), (7, 13), (-3, 3), "forged_iron")

    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "wizard_staff",
        held=(_character_grid(), (0.5, 8.0, 1.0), (0.5, 0.0, 1.5)),
        detail=(_detail_grid(), (0.0, 50.0, 8.0), (0.0, 0.0, 10.0)),
    )
