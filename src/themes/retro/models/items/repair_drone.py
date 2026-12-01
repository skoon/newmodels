"""Repair drone (resting): a hover pod with a green light ring and a small manipulator underneath."""

from math import hypot

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = item_info("repair_drone")
CENTRE = (-0.5, -0.5)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    fill_cylinder(g, CENTRE, 3, 6, 7.0, "hull")
    fill_cylinder(g, CENTRE, 7, 7, 4.0, "hull_dark")
    fill_cylinder(g, CENTRE, 2, 2, 5.0, "hull_dark")
    for (x, y, z), _ in list(g.items()):
        if z == 4 and hypot(x - CENTRE[0], y - CENTRE[1]) > 6.0:
            g.set((x, y, z), "led_green")
    # manipulator: a short arm with a two-finger claw resting on the floor
    g.fill_box((-1, -3, 1), (0, -2, 1), "steel")
    g.fill_box((-1, -4, 0), (-1, -4, 1), "steel_dark")
    g.fill_box((0, -4, 0), (0, -4, 1), "steel_dark")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
