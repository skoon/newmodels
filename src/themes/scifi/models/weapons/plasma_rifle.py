"""Plasma rifle: heavy bullpup energy carbine with glowing cyan magnetic containment coil."""

from models.weapons.common import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def _character_grid() -> VoxelGrid:
    # Chunky 10-voxel long rifle (y=0..9), 2 voxels thick (x=0..1)
    g = VoxelGrid()
    # Muzzle flash shroud (y=0..1, z=3)
    g.fill_box((0, 0, 3), (1, 1, 3), "hull_dark")
    # Glowing plasma containment coil section (y=2..4, z=3)
    g.fill_box((0, 2, 3), (1, 4, 3), "warp_plasma_cyan")
    # Upper receiver and housing (y=1..9, z=2..4)
    g.fill_box((0, 5, 2), (1, 9, 4), "hull_white")
    g.fill_box((0, 1, 2), (1, 4, 2), "carbon_black")
    # Tactical optic sight on top (y=4..7, z=4)
    g.fill_box((0, 4, 4), (1, 7, 4), "hull_dark")
    # Ergonomic pistol grip (y=7..8, z=0..1)
    g.fill_box((0, 7, 0), (1, 8, 1), "carbon_black")
    # Bullpup energy magazine in stock (y=9, z=1)
    g.fill_box((0, 9, 1), (1, 9, 1), "hazard_orange")
    return g


def _detail_grid() -> VoxelGrid:
    # Exactly 6x resolution: 10 * 6 = 60 voxels long (y=0..59)
    g = VoxelGrid()
    # Muzzle blast suppressor (y=0..5, z=15..21, x=-2..2)
    box(g, (0, 5), (15, 21), (-2, 2), "hull_dark")
    box(g, (0, 0), (17, 19), (-1, 1), "carbon_black")

    # Exposed magnetic plasma coil chamber (y=6..24, z=14..22, x=-3..3)
    box(g, (6, 24), (14, 22), (-3, 3), "carbon_black")
    # Glowing core plasma stream
    box(g, (6, 24), (17, 19), (-1, 1), "warp_plasma_cyan")
    # White ceramic containment rings around plasma stream
    for y in (8, 13, 18, 23):
        box(g, (y, y + 1), (15, 21), (-3, 3), "hull_white")

    # Main white ceramic chassis receiver (y=25..59, z=10..22, x=-4..4)
    box(g, (25, 59), (10, 22), (-4, 4), "hull_white")
    # Heat sink vents along top
    box(g, (28, 48), (22, 23), (-2, 2), "carbon_black")

    # Holographic reflex scope (y=22..40, z=23..27, x=-2..2)
    box(g, (22, 40), (23, 27), (-2, 2), "hull_dark")
    box(g, (22, 24), (24, 26), (-1, 1), "warp_plasma_cyan")

    # Bullpup pistol grip (y=44..52, z=0..10, x=-2..2)
    box(g, (44, 52), (0, 10), (-2, 2), "carbon_black")

    # Rear stock and battery cell pack (y=53..59, z=6..14, x=-3..3)
    box(g, (53, 59), (6, 14), (-3, 3), "hazard_orange")

    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "plasma_rifle",
        held=(_character_grid(), (0.5, 8.0, 1.0), (0.5, 0.0, 3.0)),
        detail=(_detail_grid(), (0.0, 48.0, 6.0), (0.0, 0.0, 18.0)),
    )
