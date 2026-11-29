"""Wall-mounted mid-century Space-Corp credenza: chrome legs, cream carcass, teal doors & retro radio."""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

BACK = HALF_CELL - 1  # 31
FRONT = 10
INFO = AssetInfo("office_credenza", "station", "props", footprint_cells=(2, 1), mount="wall")
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Four chrome legs
    for x in (-50, 48):
        for y in (FRONT + 2, BACK - 3):
            g.fill_box((x, y, 0), (x + 1, y + 1, 7), "corp_chrome")
    # Cream carcass + walnut top slab
    g.fill_box((-56, FRONT, 8), (55, BACK, 28), "corp_cream")
    g.fill_box((-56, FRONT, 29), (55, BACK, 30), "corp_walnut")
    # Recessed teal sliding doors with molded circular pulls
    g.recolor_box((-52, FRONT, 10), (-2, FRONT, 26), "corp_teal")
    g.recolor_box((1, FRONT, 10), (51, FRONT, 26), "corp_teal")
    g.recolor_box((-1, FRONT, 10), (0, FRONT, 26), "hull_dark")
    for px in (-28, -24, 23, 27):
        g.fill_box((px, FRONT - 1, 17), (px + 1, FRONT - 1, 19), "corp_cream")
    # Retro orange desktop radio/intercom & binder stack on top
    g.fill_box((-42, 14, 31), (-24, 25, 40), "corp_orange")
    g.recolor_box((-40, 14, 33), (-32, 14, 38), "corp_cream")
    g.set((-28, 14, 36), "corp_chrome")
    g.fill_box((24, 15, 31), (42, 26, 33), "corp_cream")
    g.fill_box((26, 16, 34), (40, 25, 36), "corp_mustard")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
