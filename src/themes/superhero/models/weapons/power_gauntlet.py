"""Power gauntlet: armored red and gold repulsion gauntlet with glowing cyan emitter emitter nozzle."""

from models.weapons.common import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def _character_grid() -> VoxelGrid:
    # Chunky 8-voxel long gauntlet (y=0..7), 2 voxels thick (x=0..1)
    g = VoxelGrid()
    # Glowing cyan repulsor emitter nozzle at front (y=0, z=1..2)
    g.fill_box((0, 0, 1), (1, 0, 2), "visor_glow_cyan")
    # Gold emitter bezel (y=1, z=0..3)
    g.fill_box((0, 1, 0), (1, 1, 3), "armor_gold")
    # Red armored gauntlet sleeve body (y=2..6, z=0..3)
    g.fill_box((0, 2, 0), (1, 6, 3), "spandex_red")
    # Gold capacitor accents
    g.recolor_box((0, 3, 3), (1, 4, 3), "armor_gold")
    # Rear wrist cuff (y=7, z=0..3)
    g.fill_box((0, 7, 0), (1, 7, 3), "armor_dark")
    return g


def _detail_grid() -> VoxelGrid:
    # Exactly 6x resolution: 8 * 6 = 48 voxels long (y=0..47)
    g = VoxelGrid()
    # Glowing repulsor nozzle lens (y=0..4, z=7..13, x=-3..3)
    box(g, (0, 4), (7, 13), (-3, 3), "visor_glow_cyan")
    # Lens focal point (y=0..1, z=9..11, x=-1..1)
    box(g, (0, 1), (9, 11), (-1, 1), "spandex_white")

    # Armored gold emitter crown (y=4..9, z=4..16, x=-5..5)
    box(g, (4, 9), (4, 16), (-5, 5), "armor_gold")
    # Cutout collar around emitter lens (leaving the connection at z=7..13)
    g.clear_box((-5, 5, 4), (-4, 8, 16))
    g.clear_box((4, 5, 4), (5, 8, 16))

    # Main red titanium forearm carapace (y=10..39, z=3..17, x=-5..5)
    box(g, (10, 39), (3, 17), (-5, 5), "spandex_red")
    # Gold dorsal power conduits
    box(g, (12, 36), (15, 17), (-2, 2), "armor_gold")
    box(g, (16, 32), (18, 18), (-1, 1), "reactor_glow_blue")

    # Ergonomic black palm & finger grip (y=20..42, z=4..12, x=-3..3)
    box(g, (20, 42), (4, 12), (-3, 3), "armor_dark")

    # Rear wrist guard and magnetic clamps (y=40..47, z=2..18, x=-6..6)
    box(g, (40, 47), (2, 18), (-6, 6), "armor_dark")
    box(g, (42, 45), (1, 19), (-6, -5), "armor_silver")
    box(g, (42, 45), (1, 19), (5, 6), "armor_silver")

    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "power_gauntlet",
        held=(_character_grid(), (0.5, 6.0, 0.5), (0.5, 0.0, 1.5)),
        detail=(_detail_grid(), (0.0, 38.0, 5.0), (0.0, 0.0, 10.0)),
    )
