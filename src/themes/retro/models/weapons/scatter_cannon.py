"""Scatter cannon: a short, wide kinetic spread gun with twin rust-shrouded barrels and a red shell counter."""

from themes.retro.models.weapons._weapon import add_grip, weapon_info, weapon_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = weapon_info("scatter_cannon")
TIP_Y = -22
BARREL_XS = (-4, 2)  # left edge of each 2-wide barrel


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    add_grip(g)
    g.fill_box((-5, -10, 1), (4, 3, 7), "hull_dark")  # receiver
    g.fill_box((-5, -10, 7), (4, -2, 7), "hull")
    g.fill_box((-1, -6, 8), (0, -3, 8), "led_red")  # shell counter on top
    g.fill_box((-5, -18, 2), (4, -11, 7), "rust")  # barrel shroud
    for y in (-17, -14, -11):  # shroud bands
        g.fill_box((-5, y, 2), (4, y, 7), "rust_dark")
    for x0 in BARREL_XS:
        g.fill_box((x0, TIP_Y + 1, 3), (x0 + 1, -19, 5), "steel_dark")
        g.fill_box((x0, TIP_Y, 3), (x0 + 1, TIP_Y, 5), "steel")
    g.fill_box((-2, -9, -2), (1, -7, 0), "hull_dark")  # pump grip under the receiver
    return g


def build() -> list[ModelSpec]:
    # one muzzle marker between the barrels; the spread itself is the game's job
    return weapon_variants(INFO, build_clean(), (-0.5, float(TIP_Y), 4.0))
