"""Arc thrower: short dark body, a glowing cyan coil cylinder and two prongs at the muzzle."""

from themes.retro import details
from themes.retro.models.weapons._weapon import add_grip, weapon_info, weapon_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = weapon_info("arc_thrower")
AXIS = (-0.5, 3.5)
COIL_Y = (-18, -13)
TIP_Y = -24


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    add_grip(g)
    g.fill_box((-2, -12, 1), (1, 3, 6), "hull_dark")
    g.fill_box((-2, -12, 6), (1, 1, 6), "hull")
    # grip guard with hazard stripes
    g.fill_box((-1, -4, -3), (0, -2, 0), "hull")
    details.hazard_stripes(g, (-1, -4, -3), (0, -2, 0), period=2)
    c0, c1 = COIL_Y
    fill_cylinder(g, AXIS, c0, c1, 3.5, "led_cyan", axis="y")
    for y in (c0 - 1, c1 + 1):
        fill_cylinder(g, AXIS, y, y, 4.0, "hull_dark", axis="y")
    for y in range(c0 + 1, c1, 2):
        fill_cylinder(g, AXIS, y, y, 3.5, "steel_dark", axis="y")
    for x in (-3, 2):  # prongs
        g.fill_box((x, TIP_Y + 1, 3), (x, c0 - 2, 4), "steel")
        g.fill_box((x, TIP_Y, 3), (x, TIP_Y, 4), "steel_dark")
    return g


def build() -> list[ModelSpec]:
    return weapon_variants(INFO, build_clean(), (0.0, float(TIP_Y), 4.0))
