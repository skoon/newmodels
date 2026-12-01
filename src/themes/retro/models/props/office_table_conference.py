"""Wide Space-Corp executive conference table: walnut slab, cream trim, Y-pedestals & center intercom."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("office_table_conference", "station", "props", footprint_cells=(2, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Twin flared chrome Y-pedestals + cross stretcher
    for cx in (-36, 35):
        g.fill_box((cx - 2, -16, 0), (cx + 1, 15, 1), "corp_chrome")
        g.fill_box((cx - 2, -2, 2), (cx + 1, 1, 17), "corp_chrome")
        for z in range(18, 26):
            spread = (z - 17) * 2
            g.fill_box((cx - 2, -2 - spread, z), (cx + 1, -spread, z), "corp_chrome")
            g.fill_box((cx - 2, spread - 1, z), (cx + 1, 1 + spread, z), "corp_chrome")
    g.fill_box((-35, -1, 10), (34, 0, 11), "corp_chrome")

    # Beveled walnut slab with cream rim (z=26..29)
    g.fill_box((-56, -21, 26), (55, 20, 29), "corp_walnut")
    for x0, y0, x1, y1 in ((-56, -21, -54, -19), (53, -21, 55, -19), (-56, 18, -54, 20), (53, 18, 55, 20)):
        g.clear_box((x0, y0, 26), (x1, y1, 29))
    g.recolor_box((-56, -21, 27), (55, -21, 28), "corp_cream")
    g.recolor_box((-56, 20, 27), (55, 20, 28), "corp_cream")
    g.recolor_box((-56, -18, 27), (-56, 17, 28), "corp_cream")
    g.recolor_box((55, -18, 27), (55, 17, 28), "corp_cream")

    # Center recessed teal intercom strip
    g.recolor_box((-18, -3, 29), (17, 2, 29), "corp_teal")
    g.recolor_box((-8, -2, 29), (7, 1, 29), "bezel")
    for x in (-14, -11, 10, 13):
        g.set((x, -1, 30), "corp_orange")

    # Folders & coffee mugs
    g.fill_box((-40, -14, 30), (-26, -4, 30), "corp_cream")
    g.fill_box((-38, -12, 31), (-28, -6, 31), "corp_mustard")
    g.fill_box((26, 6, 30), (39, 15, 30), "corp_cream")
    g.fill_box((16, -13, 30), (19, -10, 33), "corp_orange")
    g.fill_box((-20, 9, 30), (-17, 12, 33), "corp_teal")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
