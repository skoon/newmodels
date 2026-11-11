"""Phase pistol: compact sidearm with top-mounted cooling fins and removable energy cell."""

from models.weapons.common import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def _character_grid() -> VoxelGrid:
    # Chunky 8-voxel long pistol (y=0..7), 2 voxels thick (x=0..1)
    g = VoxelGrid()
    # Barrel emitter shroud (y=0..1, z=2..3)
    g.fill_box((0, 0, 2), (1, 1, 3), "hull_dark")
    # Glowing emitter ring (y=1, z=2..3)
    g.recolor_box((0, 1, 2), (1, 1, 3), "warp_plasma_cyan")
    # Upper receiver slide (y=2..7, z=2..3)
    g.fill_box((0, 2, 2), (1, 7, 3), "hull_white")
    # Grip (y=5..6, z=0..1)
    g.fill_box((0, 5, 0), (1, 6, 1), "carbon_black")
    # Battery cell base (y=5..6, z=0)
    g.recolor_box((0, 5, 0), (1, 6, 0), "hazard_orange")
    return g


def _detail_grid() -> VoxelGrid:
    # Exactly 6x resolution: 8 * 6 = 48 voxels long (y=0..47)
    g = VoxelGrid()
    # Muzzle crown and emitter aperture (y=0..4, z=12..18, x=-2..2)
    box(g, (0, 4), (12, 18), (-2, 2), "hull_dark")
    box(g, (1, 3), (14, 16), (-2, 2), "warp_plasma_cyan")

    # Main white ceramic slide casing (y=5..47, z=11..19, x=-3..3)
    box(g, (5, 47), (11, 19), (-3, 3), "hull_white")
    # Top heat radiator ribs
    for y in range(12, 38, 4):
        box(g, (y, y + 1), (19, 20), (-2, 2), "carbon_black")

    # Lower frame and trigger guard (y=6..46, z=8..11, x=-2..2)
    box(g, (6, 46), (8, 11), (-2, 2), "hull_dark")
    box(g, (18, 28), (4, 8), (-1, 1), "carbon_black")

    # Ergonomic raked carbon grip (y=32..44, z=0..9, x=-2..2)
    box(g, (32, 44), (0, 9), (-2, 2), "carbon_black")
    # Removable orange plasma power pack magazine
    box(g, (34, 42), (0, 2), (-2, 2), "hazard_orange")

    # Rear tactical sight
    box(g, (42, 47), (19, 21), (-2, 2), "hull_dark")
    box(g, (47, 47), (20, 20), (-1, 1), "alert_strobe_red")

    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "phase_pistol",
        held=(_character_grid(), (0.5, 6.0, 0.5), (0.5, 0.0, 2.5)),
        detail=(_detail_grid(), (0.0, 36.0, 4.0), (0.0, 0.0, 15.0)),
    )
