"""Mid-century cantilevered chrome office task chair with sculpted teal shell and mustard pad."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("office_chair_task", "station", "props", footprint_cells=(1, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Cantilevered chrome U-sled base
    g.fill_box((-12, -12, 0), (-11, 12, 1), "corp_chrome")
    g.fill_box((10, -12, 0), (11, 12, 1), "corp_chrome")
    g.fill_box((-12, 11, 0), (11, 12, 1), "corp_chrome")
    for x in (-12, 10):
        g.fill_box((x, -12, 2), (x + 1, -11, 14), "corp_chrome")
        g.fill_box((x, -11, 13), (x + 1, 10, 14), "corp_chrome")

    # Molded teal bucket seat shell
    g.fill_box((-12, -12, 15), (11, 11, 17), "corp_teal")
    # Curved backrest & low sculpted side arms
    g.fill_box((-12, 9, 18), (11, 12, 39), "corp_teal")
    g.clear_box((-12, 9, 37), (-10, 12, 39))
    g.clear_box((9, 9, 37), (11, 12, 39))
    for x0, x1 in ((-13, -11), (10, 12)):
        g.fill_box((x0, -8, 18), (x1, 10, 25), "corp_teal")
        g.fill_box((x0, -7, 26), (x1, 9, 26), "corp_chrome")

    # Mustard seat & lumbar cushion
    g.fill_box((-10, -11, 18), (9, 8, 20), "corp_mustard")
    g.fill_box((-9, 7, 21), (8, 8, 34), "corp_mustard")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
