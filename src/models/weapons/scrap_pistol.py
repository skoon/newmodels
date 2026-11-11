"""Street-tier scrap pistol: pipe barrel, taped wooden grip, rusted plates, one salvaged LED."""

from models.weapons.common import box, paint, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

GRIP_TOP_Z = 17
TAPE_ROWS = (4, 5, 6, 10, 11, 12)


def _add_grip(g: VoxelGrid) -> None:
    for z in range(GRIP_TOP_Z + 1):
        shift = (GRIP_TOP_Z - z) // 4
        key = "tape_grey" if z in TAPE_ROWS else "scrap_brown"
        box(g, (32 + shift, 43 + shift), (z, z), (-3, 2), key)


def _add_barrel(g: VoxelGrid) -> None:
    box(g, (0, 30), (23, 26), (-2, 1), "pipe_steel")
    box(g, (0, 0), (24, 25), (-1, 0), "gun_bore")
    for length in (6, 20):
        box(g, (length, length + 1), (22, 27), (-3, 2), "scrap_brown")
    paint(g, (10, 14), (26, 26), (-2, 1), "rust")
    paint(g, (24, 27), (23, 24), (1, 1), "rust")


def _add_receiver(g: VoxelGrid) -> None:
    box(g, (22, 43), (18, 27), (-3, 2), "gun_frame")
    for x in (-3, 2):
        paint(g, (26, 34), (20, 25), (x, x), "rust")
        for length, z in ((26, 20), (34, 20), (26, 25), (34, 25)):
            g.set((x, length, z), "chrome")
    box(g, (42, 43), (28, 28), (-3, 2), "gun_dark")
    g.clear_box((-1, 42, 28), (0, 43, 28))
    box(g, (30, 32), (24, 25), (3, 3), "pipe_steel")
    # salvaged LED wired along one side
    paint(g, (36, 39), (22, 22), (2, 2), "cable_black")
    paint(g, (40, 41), (21, 22), (2, 2), "led_amber")


def _add_trigger(g: VoxelGrid) -> None:
    box(g, (22, 23), (10, 17), (-1, 0), "pipe_steel")
    box(g, (22, 33), (10, 11), (-1, 0), "pipe_steel")
    box(g, (28, 29), (13, 17), (-1, 0), "gun_metal")


def _detail_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_barrel(g)
    _add_receiver(g)
    _add_trigger(g)
    _add_grip(g)
    return g


def _held_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((0, 0, 4), (1, 3, 4), "pipe_steel")
    g.fill_box((0, 1, 4), (1, 1, 4), "scrap_brown")
    g.fill_box((0, 4, 3), (1, 7, 4), "gun_frame")
    g.fill_box((0, 5, 4), (1, 5, 4), "rust")
    g.fill_box((0, 4, 2), (1, 4, 2), "gun_metal")
    g.fill_box((0, 5, 2), (1, 6, 2), "scrap_brown")
    g.fill_box((0, 5, 1), (1, 6, 1), "tape_grey")
    g.fill_box((0, 6, 0), (1, 7, 0), "scrap_brown")
    g.set((1, 6, 3), "led_amber")
    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "scrap_pistol",
        held=(_held_grid(), (1.0, 6.0, 1.5), (1.0, 0.0, 4.5)),
        detail=(_detail_grid(), (0.0, 40.0, 9.0), (0.0, 0.0, 25.0)),
    )
