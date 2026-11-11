"""High-tech pulse pistol: sleek white casing, glowing coils and an exposed energy cell."""

from models.weapons.common import box, paint, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

GRIP_TOP_Z = 15


def _add_grip(g: VoxelGrid) -> None:
    for z in range(GRIP_TOP_Z + 1):
        shift = (GRIP_TOP_Z - z + 2) // 4
        key = "tech_white" if z <= 1 else "tech_grey"
        box(g, (32 + shift, 43 + shift), (z, z), (-3, 2), key)
        paint(g, (42 + shift, 43 + shift), (z, z), (-3, 2), "tech_white")


def _add_casing(g: VoxelGrid) -> None:
    box(g, (0, 43), (20, 29), (-3, 2), "tech_white")
    # stepped nose
    g.clear_box((-3, 0, 28), (2, 3, 29))
    g.clear_box((-3, 0, 26), (2, 1, 27))
    for length in range(6, 26):
        key = "neon_cyan" if (length // 2) % 2 == 0 else "tech_grey"
        for x in (-3, 2):
            paint(g, (length, length), (23, 26), (x, x), key)
    paint(g, (0, 0), (20, 25), (-2, 1), "tech_grey")
    paint(g, (0, 0), (22, 24), (-1, 0), "neon_cyan")
    paint(g, (30, 36), (29, 29), (-1, 0), "neon_magenta")
    box(g, (38, 43), (30, 30), (-1, 0), "tech_grey")


def _add_frame(g: VoxelGrid) -> None:
    box(g, (4, 43), (16, 19), (-3, 2), "tech_grey")
    box(g, (44, 46), (16, 21), (-3, 2), "tech_white")
    # energy cell slung under the barrel
    box(g, (8, 19), (9, 15), (-3, 2), "tech_grey")
    for x in (-3, 2):
        paint(g, (10, 17), (11, 13), (x, x), "neon_cyan")
    box(g, (20, 33), (9, 10), (-1, 0), "tech_white")
    box(g, (27, 28), (11, 15), (-1, 0), "tech_grey")


def _detail_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_grip(g)
    _add_frame(g)
    _add_casing(g)
    return g


def _held_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((0, 0, 4), (1, 7, 4), "tech_white")
    g.fill_box((0, 0, 3), (1, 7, 3), "tech_grey")
    g.fill_box((0, 1, 3), (1, 3, 3), "neon_cyan")
    g.fill_box((0, 1, 2), (1, 2, 2), "tech_grey")
    g.fill_box((0, 2, 2), (1, 2, 2), "neon_cyan")
    g.fill_box((0, 4, 2), (1, 4, 2), "tech_grey")
    g.fill_box((0, 5, 1), (1, 6, 2), "tech_grey")
    g.fill_box((0, 6, 0), (1, 7, 0), "tech_white")
    g.fill_box((0, 5, 4), (1, 5, 4), "neon_magenta")
    return g


def build() -> list[ModelSpec]:
    return weapon_specs(
        "pulse_pistol",
        held=(_held_grid(), (1.0, 6.0, 1.5), (1.0, 0.0, 4.5)),
        detail=(_detail_grid(), (0.0, 40.0, 8.0), (0.0, 0.0, 23.0)),
    )
