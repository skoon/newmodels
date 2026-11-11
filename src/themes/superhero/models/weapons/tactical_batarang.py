"""Tactical batarang: matte black aerodynamic bat-wing throwing projectile with razor edges."""

from models.weapons.common import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def _character_grid() -> VoxelGrid:
    # Chunky 8-voxel long projectile (y=0..7), 2 voxels thick (x=0..1)
    g = VoxelGrid()
    # Forward bat ear points at y=0 (z=1..2)
    g.fill_box((0, 0, 1), (1, 0, 2), "spandex_black")
    # Wing body (y=1..5, z=0..3)
    g.fill_box((0, 1, 0), (1, 5, 3), "spandex_black")
    # Silver razor beveled wing edges
    g.recolor_box((0, 1, 3), (1, 5, 3), "armor_silver")
    g.recolor_box((0, 1, 0), (1, 5, 0), "armor_silver")
    # Central grip hub (y=6..7, z=1..2)
    g.fill_box((0, 6, 1), (1, 7, 2), "carbon_fiber")
    return g


def _detail_grid() -> VoxelGrid:
    # Exactly 6x resolution: 8 * 6 = 48 voxels long (y=0..47)
    g = VoxelGrid()
    # Main aerodynamic carbon wing body (y=0..47, z=4..12, x=-1..1)
    box(g, (0, 47), (4, 12), (-1, 1), "spandex_black")

    # Scalloped aerodynamic wing cuts on top and bottom
    g.clear_box((-1, 0, 4), (1, 8, 5))
    g.clear_box((-1, 0, 11), (1, 8, 12))
    g.clear_box((-1, 20, 4), (1, 26, 6))
    g.clear_box((-1, 20, 10), (1, 26, 12))

    # Razor sharpened silver bevels along leading and trailing edges
    box(g, (0, 47), (4, 4), (-1, 1), "armor_silver")
    box(g, (0, 47), (12, 12), (-1, 1), "armor_silver")
    box(g, (0, 4), (5, 11), (-1, 1), "armor_silver")

    # Central weighted titanium flight rotor hub (y=30..47, z=6..10, x=-2..2)
    box(g, (30, 47), (6, 10), (-2, 2), "carbon_fiber")
    box(g, (34, 42), (7, 9), (-2, 2), "armor_silver")

    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "tactical_batarang",
        held=(_character_grid(), (0.5, 6.0, 0.5), (0.5, 0.0, 1.5)),
        detail=(_detail_grid(), (0.0, 36.0, 4.0), (0.0, 0.0, 8.0)),
    )
