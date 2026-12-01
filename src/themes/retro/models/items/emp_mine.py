"""EMP mine: a low dark disc with a cyan light ring and a raised trigger cap."""

from math import hypot

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = item_info("emp_mine")
CENTRE = (-0.5, -0.5)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    fill_cylinder(g, CENTRE, 0, 1, 7.0, "hull_dark")
    fill_cylinder(g, CENTRE, 2, 2, 6.0, "hull_dark")
    for (x, y, z), _ in list(g.items()):
        if z == 2 and 4.0 <= hypot(x - CENTRE[0], y - CENTRE[1]) <= 5.0:
            g.set((x, y, z), "led_cyan")
    fill_cylinder(g, CENTRE, 2, 2, 2.0, "steel")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
