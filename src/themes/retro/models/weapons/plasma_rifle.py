"""Plasma rifle: long hull body with three glowing cell windows, finned shroud, stock and top rail."""

from themes.retro.models.weapons._weapon import add_grip, weapon_info, weapon_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = weapon_info("plasma_rifle")
BODY_Y = (-14, 5)
SHROUD_Y = (-22, -15)
TIP_Y = -25
AXIS = (-0.5, 3.5)  # barrel axis (x, z)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    add_grip(g, depth=6)
    y0, y1 = BODY_Y
    g.fill_box((-2, y0, 1), (1, y1, 6), "hull")
    g.fill_box((-2, y0, 1), (1, y1, 1), "hull_dark")
    for wy in (-12, -8, -4):  # cell windows on both sides
        for x in (-2, 1):
            g.fill_box((x, wy, 3), (x, wy + 2, 4), "plasma_orange")
    g.fill_box((-1, -12, 7), (0, 3, 7), "steel")  # top rail
    for y in range(-11, 3, 3):
        g.set((-1, y, 8), "steel_dark")
        g.set((0, y, 8), "steel_dark")
    # shoulder stock
    g.fill_box((-1, y1 + 1, 0), (0, y1 + 5, 5), "hull_dark")
    g.fill_box((-2, y1 + 4, -2), (1, y1 + 5, 5), "hull_dark")
    g.fill_box((-2, y1 + 5, -2), (1, y1 + 5, 5), "rubber")
    # finned shroud and barrel
    s0, s1 = SHROUD_Y
    fill_cylinder(g, AXIS, s0, s1, 2.5, "hull_dark", axis="y")
    for y in range(s0, s1 + 1, 2):
        fill_cylinder(g, AXIS, y, y, 3.5, "hull_dark", axis="y")
    fill_cylinder(g, AXIS, TIP_Y, s0 - 1, 1.0, "steel", axis="y")
    g.fill_box((-1, -3, -2), (0, -1, -2), "hull_dark")  # trigger guard
    return g


def build() -> list[ModelSpec]:
    return weapon_variants(INFO, build_clean(), (0.0, float(TIP_Y), 4.0))
