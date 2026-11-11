"""Military-tier kinetic SMG: boxy receiver, magazine ahead of the grip, folding-stock stub."""

from models.weapons.common import box, paint, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

GRIP_TOP_Z = 15


def _add_grip(g: VoxelGrid) -> None:
    for z in range(GRIP_TOP_Z + 1):
        shift = (GRIP_TOP_Z - z) // 4
        key = "gun_metal" if z <= 1 else "gun_grip"
        box(g, (40 + shift, 49 + shift), (z, z), (-3, 2), key)
        if 3 <= z <= 12 and z % 3 == 0:
            for x in (-3, 2):
                paint(g, (42 + shift, 47 + shift), (z, z), (x, x), "gun_dark")


def _add_barrel(g: VoxelGrid) -> None:
    box(g, (4, 21), (16, 23), (-3, 2), "gun_frame")
    for length in (6, 12, 18):
        for x in (-3, 2):
            paint(g, (length, length + 2), (18, 19), (x, x), "gun_dark")
    box(g, (0, 9), (24, 27), (-2, 1), "gun_metal")
    box(g, (0, 2), (23, 28), (-2, 1), "gun_dark")
    box(g, (0, 0), (25, 26), (-1, 0), "gun_bore")


def _add_receiver(g: VoxelGrid) -> None:
    box(g, (22, 49), (16, 19), (-3, 2), "gun_frame")
    box(g, (10, 47), (20, 31), (-3, 2), "gun_slide")
    box(g, (12, 45), (32, 32), (-1, 0), "gun_dark")
    box(g, (12, 13), (33, 33), (-1, 0), "gun_dark")
    box(g, (44, 45), (33, 33), (-1, 0), "led_green")
    paint(g, (26, 33), (27, 30), (2, 2), "gun_metal")
    for x in (-3, 2):
        paint(g, (40, 43), (22, 23), (x, x), "led_amber")


def _add_magazine_and_trigger(g: VoxelGrid) -> None:
    box(g, (24, 31), (4, 15), (-2, 1), "gun_dark")
    box(g, (24, 31), (2, 3), (-2, 1), "gun_metal")
    box(g, (33, 34), (11, 15), (-1, 0), "gun_frame")
    box(g, (33, 41), (11, 12), (-1, 0), "gun_frame")
    box(g, (37, 38), (13, 15), (-1, 0), "gun_metal")


def _add_stock(g: VoxelGrid) -> None:
    box(g, (48, 53), (22, 29), (-2, 1), "gun_metal")
    box(g, (54, 59), (26, 29), (-2, 1), "gun_dark")
    box(g, (58, 59), (20, 31), (-2, 1), "gun_dark")


def _detail_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_barrel(g)
    _add_receiver(g)
    _add_magazine_and_trigger(g)
    _add_grip(g)
    _add_stock(g)
    return g


def _held_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((0, 2, 3), (1, 7, 4), "gun_slide")
    g.fill_box((0, 0, 4), (1, 1, 4), "gun_metal")
    g.fill_box((0, 0, 4), (1, 0, 4), "gun_dark")
    g.fill_box((0, 1, 3), (1, 3, 3), "gun_frame")
    g.fill_box((0, 4, 1), (1, 4, 2), "gun_dark")
    g.fill_box((0, 4, 0), (1, 4, 0), "gun_metal")
    g.fill_box((0, 6, 1), (1, 7, 2), "gun_grip")
    g.fill_box((0, 8, 4), (1, 9, 4), "gun_dark")
    g.fill_box((0, 9, 3), (1, 9, 3), "gun_dark")
    g.fill_box((0, 6, 3), (1, 6, 3), "led_amber")
    # rear sight stays unlit here: a whole glowing voxel is far too big at this scale
    g.fill_box((0, 7, 5), (1, 7, 5), "gun_dark")
    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "kinetic_smg",
        held=(_held_grid(), (1.0, 7.0, 1.5), (1.0, 0.0, 4.5)),
        detail=(_detail_grid(), (0.0, 46.0, 8.0), (0.0, 0.0, 26.0)),
    )
