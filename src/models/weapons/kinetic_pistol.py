"""Military-tier kinetic pistol: gunmetal, under-barrel laser, tritium sights."""

from models.weapons.common import box as _box
from models.weapons.common import weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

GRIP_TOP_Z = 17


def _grip_shift(z: int) -> int:
    """The grip rakes backward as it goes down."""
    return (GRIP_TOP_Z - z) // 4


def _add_grip(g: VoxelGrid) -> None:
    for z in range(GRIP_TOP_Z + 1):
        shift = _grip_shift(z)
        key = "gun_metal" if z <= 1 else "gun_grip"
        _box(g, (32 + shift, 43 + shift), (z, z), (-3, 2), key)
        if 3 <= z <= 14 and z % 3 == 0:
            for x in (-3, 2):
                _box(g, (34 + shift, 41 + shift), (z, z), (x, x), "gun_dark")


def _add_slide(g: VoxelGrid) -> None:
    _box(g, (0, 43), (22, 29), (-3, 2), "gun_slide")
    for length in range(34, 42, 2):
        for x in (-3, 2):
            _box(g, (length, length), (23, 28), (x, x), "gun_dark")
    _box(g, (16, 24), (26, 29), (0, 2), "gun_metal")
    _box(g, (0, 0), (24, 27), (-2, 1), "gun_metal")
    _box(g, (0, 0), (25, 26), (-1, 0), "gun_bore")
    _box(g, (1, 2), (30, 30), (-1, 0), "gun_dark")
    for width in ((-3, -2), (1, 2)):
        _box(g, (40, 42), (30, 30), width, "gun_dark")
        _box(g, (42, 42), (30, 30), width, "led_green")


def _add_frame(g: VoxelGrid) -> None:
    _box(g, (2, 43), (18, 21), (-3, 2), "gun_frame")
    _box(g, (44, 46), (18, 21), (-3, 2), "gun_frame")
    _box(g, (2, 19), (15, 17), (-2, 1), "gun_frame")
    for x in (-3, 2):
        _box(g, (36, 39), (19, 20), (x, x), "led_amber")
    # trigger guard and trigger
    _box(g, (20, 21), (9, 17), (-1, 0), "gun_frame")
    _box(g, (20, 33), (9, 10), (-1, 0), "gun_frame")
    _box(g, (27, 28), (12, 17), (-1, 0), "gun_metal")
    # under-barrel laser module
    _box(g, (4, 12), (11, 14), (-2, 1), "gun_dark")
    _box(g, (4, 4), (12, 13), (-1, 0), "laser_red")


def _detail_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_grip(g)
    _add_frame(g)
    _add_slide(g)
    return g


def _character_grid() -> VoxelGrid:
    # chunky 8x5x2 silhouette that echoes the detail version's main features
    g = VoxelGrid()
    g.fill_box((0, 0, 4), (1, 7, 4), "gun_slide")
    g.fill_box((0, 0, 3), (1, 7, 3), "gun_frame")
    g.fill_box((0, 5, 1), (1, 6, 2), "gun_grip")
    g.fill_box((0, 6, 0), (1, 7, 0), "gun_metal")
    g.fill_box((0, 4, 2), (1, 4, 2), "gun_metal")
    g.fill_box((0, 1, 2), (1, 2, 2), "gun_dark")
    g.fill_box((0, 1, 2), (1, 1, 2), "laser_red")
    g.fill_box((0, 5, 3), (1, 5, 3), "led_amber")
    g.set((1, 3, 4), "gun_metal")
    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "kinetic_pistol",
        held=(_character_grid(), (1.0, 6.0, 1.5), (1.0, 0.0, 4.5)),
        detail=(_detail_grid(), (0.0, 40.0, 9.0), (0.0, 0.0, 26.0)),
    )
