"""Wall-mounted 4-tier station utility shelving stocked with Space-Corp bins, binders, canisters & cables."""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

BACK = HALF_CELL - 1  # 31
LO_X, HI_X = -26, 25
FRONT = 10
INFO = AssetInfo("shelf_utility", "station", "props", footprint_cells=(1, 1), mount="wall")
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Four corner uprights
    for x0, x1 in ((LO_X, LO_X + 1), (HI_X - 1, HI_X)):
        for y0, y1 in ((FRONT, FRONT + 1), (BACK - 1, BACK)):
            g.fill_box((x0, y0, 0), (x1, y1, 82), "steel_dark")
    # Back cross-rails
    for z in (12, 36, 60, 80):
        g.fill_box((LO_X + 2, BACK, z), (HI_X - 2, BACK, z + 1), "steel_dark")
    # 4 shelf decks
    shelves = (4, 26, 48, 70)
    for z in shelves:
        g.fill_box((LO_X, FRONT, z), (HI_X, BACK, z + 1), "hull")
        g.recolor_box((LO_X, FRONT, z), (HI_X, FRONT, z + 1), "hull_dark")

    # Shelf 1 (z=6): heavy storage bins
    for i, (x0, key) in enumerate(((-23, "corp_orange"), (-8, "corp_teal"), (7, "corp_orange"))):
        g.fill_box((x0, FRONT + 2, 6), (x0 + 12, BACK - 2, 18), key)
        g.fill_box((x0 + 3, FRONT + 1, 13), (x0 + 9, FRONT + 1, 15), "corp_cream")
    # Shelf 2 (z=28): binders + canisters
    for x, key in ((-22, "corp_cream"), (-18, "corp_teal"), (-14, "corp_walnut"), (-10, "corp_mustard")):
        g.fill_box((x, FRONT + 3, 28), (x + 2, BACK - 2, 42), key)
    g.fill_box((2, FRONT + 3, 28), (10, BACK - 3, 40), "corp_chrome")
    g.fill_box((13, FRONT + 3, 28), (21, BACK - 3, 38), "corp_chrome")
    # Shelf 3 (z=50): coiled cables & toolbox
    g.fill_box((-22, FRONT + 3, 50), (-6, BACK - 3, 60), "corp_mustard")
    g.fill_box((-16, FRONT + 5, 61), (-12, BACK - 5, 63), "hull_dark")
    g.fill_box((2, FRONT + 4, 50), (14, BACK - 4, 54), "cable_red")
    g.fill_box((15, FRONT + 4, 50), (23, BACK - 4, 53), "cable_yellow")
    # Shelf 4 (z=72): archive boxes
    g.fill_box((-22, FRONT + 3, 72), (-2, BACK - 2, 83), "corp_cream")
    g.fill_box((4, FRONT + 3, 72), (22, BACK - 2, 81), "corp_teal")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
