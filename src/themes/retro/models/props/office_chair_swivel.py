"""Low-slung ribbed burnt-orange executive swivel lounge chair on circular chrome sled ring."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo("office_chair_swivel", "station", "props", footprint_cells=(1, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Circular chrome swivel ring base
    fill_cylinder(g, (-0.5, -0.5), 0, 1, 14.0, "corp_chrome")
    fill_cylinder(g, (-0.5, -0.5), 0, 1, 10.5, "subfloor")
    g.clear_box((-11, -11, 0), (10, 10, 1))
    # Re-add central spider hub
    fill_cylinder(g, (-0.5, -0.5), 1, 6, 3.0, "corp_chrome")
    g.fill_box((-13, -1, 1), (12, 0, 1), "corp_chrome")
    g.fill_box((-1, -13, 1), (0, 12, 1), "corp_chrome")

    # Twin curved chrome side runners cradling seat
    for x in (-15, 14):
        g.fill_box((x, -12, 7), (x, 12, 8), "corp_chrome")
        g.fill_box((x, 11, 9), (x, 14, 24), "corp_chrome")

    # Thick ribbed burnt-orange seat cushion (z=8..14)
    g.fill_box((-14, -17, 8), (13, 12, 14), "corp_orange")
    g.fill_box((-13, -18, 9), (12, -18, 13), "corp_orange")
    for y in range(-14, 10, 4):
        g.recolor_box((-14, y, 14), (13, y, 14), "rust_dark")

    # Reclined ribbed backrest (z=15..35)
    for z in range(15, 36):
        y_back = 10 + (z - 15) // 3
        y_front = y_back - 5
        g.fill_box((-14, y_front, z), (13, y_back, z), "corp_orange")
        if z % 4 == 0:
            g.recolor_box((-14, y_front, z), (13, y_front, z), "rust_dark")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
