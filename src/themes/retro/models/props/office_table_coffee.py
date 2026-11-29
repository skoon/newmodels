"""Bi-level cantilevered Space-Age coffee table with looped cream ribbon base, glass tops & orange tray."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("office_table_coffee", "station", "props", footprint_cells=(1, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def _slab(g: VoxelGrid, x0: int, y0: int, z0: int, x1: int, y1: int, z1: int) -> None:
    g.fill_box((x0, y0, z0), (x1, y1, z1), "corp_cream")
    g.recolor_box((x0 + 2, y0 + 2, z1), (x1 - 2, y1 - 2, z1), "glass_dark")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Continuous looped cream fiberglass ribbon base on floor (z=0..1)
    g.fill_box((-16, -15, 0), (15, -13, 1), "corp_cream")
    g.fill_box((-16, 12, 0), (15, 14, 1), "corp_cream")
    g.fill_box((-16, -15, 0), (-14, 14, 1), "corp_cream")
    g.fill_box((13, -15, 0), (15, 14, 1), "corp_cream")
    # Cantilevered rising spine from rear base to floating tiers
    for z in range(2, 18):
        y = 13 - z
        g.fill_box((-12, y - 1, z), (11, y + 1, z), "corp_cream")

    # Lower staggered front-left tier (z=12..14)
    _slab(g, -22, -19, 12, 8, 3, 14)
    # Upper staggered back-right tier (z=16..18)
    _slab(g, -6, -3, 16, 21, 18, 18)

    # Tabletop Space-Corp props: orange ceramic tray, mustard tumbler, magazine
    g.fill_box((-16, -14, 15), (-5, -4, 15), "corp_orange")
    g.fill_box((-12, -10, 16), (-9, -7, 19), "corp_mustard")
    g.fill_box((2, 3, 19), (14, 12, 19), "corp_teal")
    g.fill_box((4, 5, 20), (12, 10, 20), "corp_cream")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
