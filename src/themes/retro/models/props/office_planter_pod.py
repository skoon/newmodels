"""Sculptural Space-Age bullet pedestal planter with layered tropical foliage and accent blooms."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, fill_sphere

INFO = AssetInfo("office_planter_pod", "station", "props", footprint_cells=(1, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Chrome tripod/pedestal ring base
    fill_cylinder(g, (-0.5, -0.5), 0, 1, 11.0, "corp_chrome")
    fill_cylinder(g, (-0.5, -0.5), 2, 7, 4.0, "corp_chrome")
    # Tapered Space-Age bullet pot (cream + burnt-orange waist band)
    fill_cylinder(g, (-0.5, -0.5), 8, 12, 9.0, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 13, 21, 12.0, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 22, 25, 13.0, "corp_orange")
    fill_cylinder(g, (-0.5, -0.5), 26, 28, 13.0, "corp_cream")
    # Soil bed
    fill_cylinder(g, (-0.5, -0.5), 27, 28, 10.5, "corp_walnut")
    # Multi-tiered arching tropical foliage + accent blooms
    for cx, cy, cz, r in (
        (-0.5, -0.5, 42.0, 8.5),
        (-7.0, -5.0, 38.0, 6.0),
        (6.5, -4.5, 39.0, 6.0),
        (-5.5, 6.0, 40.0, 5.5),
        (6.0, 5.5, 37.0, 5.5),
        (-0.5, -0.5, 53.0, 5.5),
    ):
        fill_sphere(g, (cx, cy, cz), r, "foliage_green")
    for bx, by, bz, key in (
        (-8, -7, 42, "corp_orange"),
        (7, -6, 43, "corp_orange"),
        (2, 6, 44, "corp_mustard"),
        (-2, -1, 58, "corp_orange"),
    ):
        g.fill_box((bx, by, bz), (bx + 1, by + 1, bz + 1), key)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
