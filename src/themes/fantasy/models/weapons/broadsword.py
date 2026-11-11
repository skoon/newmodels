"""Broadsword: forged iron double-edged blade, aged brass crossguard, leather-wrapped hilt."""

from themes.fantasy.templates.weapons import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def _character_grid() -> VoxelGrid:
    # Chunky 9-voxel long sword (y=0..8), 2 voxels thick (x=0..1)
    g = VoxelGrid()
    # Blade (y=0..5, z=2)
    g.fill_box((0, 0, 2), (1, 5, 2), "steel_blade")
    # Blade spine/fuller
    g.recolor_box((0, 1, 2), (1, 4, 2), "forged_iron")
    # Crossguard (y=6, z=0..4)
    g.fill_box((0, 6, 0), (1, 6, 4), "aged_brass")
    # Grip (y=7, z=1..2)
    g.fill_box((0, 7, 1), (1, 7, 2), "leather_brown")
    # Pommel (y=8, z=1..2)
    g.fill_box((0, 8, 1), (1, 8, 2), "aged_brass")
    return g


def _detail_grid() -> VoxelGrid:
    # Exactly 6x resolution: 9 * 6 = 54 voxels long (y=0..53)
    g = VoxelGrid()
    # Double-edged blade (y=0..35, z=9..15, x=-1..1)
    box(g, (0, 35), (9, 15), (-1, 1), "steel_blade")
    # Central fuller ridge
    box(g, (6, 30), (11, 13), (-1, 1), "forged_iron")
    # Tapered sword tip (y=0..3)
    g.clear_box((-1, 0, 9), (1, 2, 9))
    g.clear_box((-1, 0, 15), (1, 2, 15))

    # Crossguard (y=36..39, z=3..21, x=-2..2)
    box(g, (36, 39), (3, 21), (-2, 2), "aged_brass")
    box(g, (36, 39), (1, 2), (-1, 1), "gold_coin")
    box(g, (36, 39), (22, 23), (-1, 1), "gold_coin")

    # Leather-wrapped grip (y=40..48, z=10..14, x=-1..1)
    box(g, (40, 48), (10, 14), (-1, 1), "leather_brown")
    # Wire wrap accents
    for y in (42, 45):
        box(g, (y, y), (10, 14), (-1, 1), "aged_brass")

    # Pommel counterweight (y=49..53, z=9..15, x=-2..2)
    box(g, (49, 53), (9, 15), (-2, 2), "aged_brass")
    box(g, (50, 52), (10, 14), (-2, 2), "gold_coin")

    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "broadsword",
        held=(_character_grid(), (0.5, 7.0, 1.5), (0.5, 0.0, 2.0)),
        detail=(_detail_grid(), (0.0, 44.0, 12.0), (0.0, 0.0, 12.0)),
    )
