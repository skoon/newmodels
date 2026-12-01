"""Frag grenade: a dark canister with a hazard band, fuse head, spoon lever and a red arming pip."""

from themes.retro import details
from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = item_info("frag_grenade")
CENTRE = (-0.5, -0.5)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    fill_cylinder(g, CENTRE, 0, 6, 4.0, "hull_dark")
    band = (-4, -4, 3), (3, 3, 4)
    g.recolor_box(*band, "hull")
    details.hazard_stripes(g, *band, period=4)
    fill_cylinder(g, CENTRE, 7, 8, 1.5, "steel")
    g.fill_box((1, -1, 7), (2, 0, 9), "steel_dark")  # spoon
    g.fill_box((-2, -1, 9), (-1, 0, 9), "rust_dark")  # pull ring
    g.set((-1, -5, 5), "led_red")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
