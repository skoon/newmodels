"""Robot arm: a yellow industrial arm on a striped turntable, reaching forward with a two-finger gripper."""

from themes.retro import details
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo("robot_arm", "station", "props", footprint_cells=(1, 1))
CENTRE = (-0.5, 4.5)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    fill_cylinder(g, CENTRE, 0, 6, 13.0, "hull_dark")  # base
    details.hazard_stripes(g, (-14, -9, 0), (13, 18, 2), period=4)
    fill_cylinder(g, CENTRE, 7, 12, 9.0, "rust_dark")  # turntable
    g.fill_box((-4, 1, 13), (3, 8, 50), "suit_yellow")  # lower arm
    g.fill_box((-6, 0, 51), (5, 9, 60), "rust_dark")  # elbow
    g.fill_box((-3, -24, 54), (2, -1, 58), "suit_yellow")  # upper arm, reaching forward
    g.fill_box((-3, -24, 59), (2, -1, 59), "hazard_black")
    g.fill_box((-4, -28, 50), (3, -25, 60), "rust_dark")  # wrist
    g.fill_box((-2, -27, 38), (1, -26, 49), "steel_dark")
    for x in (-5, 3):  # gripper fingers
        g.fill_box((x, -28, 30), (x + 1, -25, 37), "steel")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False)
