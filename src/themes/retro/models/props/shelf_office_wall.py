"""Space-Age modular molded credenza & cubby wall unit with binders, retro radio & office plants."""

from themes.retro.conventions import HALF_CELL
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_sphere

BACK = HALF_CELL - 1  # 31
INFO = AssetInfo("shelf_office_wall", "station", "props", footprint_cells=(2, 1), mount="wall")
RULES = retro_wear_rules(chip_keys=frozenset())


def _plant(g: VoxelGrid, cx: int, cy: int, z0: int) -> None:
    g.fill_box((cx - 3, cy - 3, z0), (cx + 3, cy + 3, z0 + 5), "corp_orange")
    fill_sphere(g, (cx, cy, z0 + 9), 4.5, "foliage_green")
    fill_sphere(g, (cx - 2, cy - 2, z0 + 11), 2.8, "foliage_green")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Lower orange credenza base on chrome plinth
    g.fill_box((-52, 16, 0), (51, BACK, 4), "corp_chrome")
    g.fill_box((-56, 12, 5), (55, BACK, 29), "corp_orange")
    g.recolor_box((-56, 12, 29), (55, BACK, 29), "corp_cream")
    # Sliding door seams & molded circular pulls
    for x in (-20, 16):
        g.recolor_box((x, 12, 7), (x, 12, 27), "hull_dark")
    for px in (-26, -14, 10, 22):
        g.fill_box((px, 11, 15), (px + 2, 11, 18), "corp_cream")
    # Upper modular cubby frame (4x2 grid of cubbies)
    g.fill_box((-56, 14, 32), (55, BACK, 84), "corp_cream")
    cubby_xs = ((-52, -29), (-25, -2), (2, 25), (29, 52))
    cubby_zs = ((36, 56), (60, 80))
    for ci, (x0, x1) in enumerate(cubby_xs):
        for ri, (z0, z1) in enumerate(cubby_zs):
            g.clear_box((x0, 14, z0), (x1, BACK - 3, z1))
            if (ci + ri) % 2 == 0:
                g.recolor_box((x0, BACK - 2, z0), (x1, BACK - 2, z1), "corp_orange")
            else:
                g.recolor_box((x0, BACK - 2, z0), (x1, BACK - 2, z1), "corp_teal")
    # Populate cubbies with binders, retro radio, archive boxes & plants
    for x, key in ((-48, "corp_teal"), (-44, "corp_mustard"), (-40, "corp_walnut"), (-36, "corp_cream")):
        g.fill_box((x, 18, 36), (x + 2, BACK - 4, 51), key)
    _plant(g, -14, 21, 36)
    # Retro tabletop radio in cubby (2..25, 36..56)
    g.fill_box((6, 17, 36), (21, 25, 46), "corp_cream")
    g.recolor_box((8, 17, 38), (15, 17, 44), "corp_orange")
    g.set((18, 17, 42), "corp_chrome")
    # Upper cubbies: archive boxes + second plant
    g.fill_box((-49, 17, 60), (-33, 27, 71), "corp_walnut")
    g.fill_box((-21, 17, 60), (-5, 27, 73), "corp_mustard")
    for x, key in ((6, "corp_orange"), (10, "corp_cream"), (14, "corp_teal")):
        g.fill_box((x, 18, 60), (x + 2, BACK - 4, 75), key)
    _plant(g, 40, 21, 60)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
