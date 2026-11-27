"""Rivet pistol: chunky dark frame, rusty slide, a drum of rivets under the barrel, amber ready light."""

from themes.retro.models.weapons._weapon import add_grip, weapon_info, weapon_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = weapon_info("rivet_pistol")
TIP_Y = -12


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    add_grip(g)
    g.fill_box((-2, -10, 1), (1, 2, 4), "hull_dark")
    g.fill_box((-2, -10, 5), (1, 1, 5), "rust")
    g.fill_box((-1, -9, 6), (0, 0, 6), "rust_dark")
    g.fill_box((-1, TIP_Y, 2), (0, -11, 3), "steel")
    # rivet drum under the frame, its axis across the gun
    fill_cylinder(g, (-6, -1), -2, 1, 2.5, "hull_dark", axis="x")
    for y, z in ((-8, -1), (-6, 1), (-4, -1), (-6, -3)):
        g.set((-3, y, z), "rust_dark")
        g.set((2, y, z), "rust_dark")
    g.set((0, 2, 5), "led_amber")
    return g


def build() -> list[ModelSpec]:
    return weapon_variants(INFO, build_clean(), (0.0, float(TIP_Y), 3.0))
