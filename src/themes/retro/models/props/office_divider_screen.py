"""Freestanding Space-Corp porthole room divider with chrome feet, 3 portholes & magazine trough."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("office_divider_screen", "station", "props", footprint_cells=(2, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def _carve_porthole(g: VoxelGrid, cx: float, cz: float, radius: float, rim_key: str) -> None:
    r_in2 = (radius - 2.2) ** 2
    r_out2 = radius ** 2
    for x in range(int(cx - radius - 1), int(cx + radius + 2)):
        for z in range(int(cz - radius - 1), int(cz + radius + 2)):
            d2 = (x - cx) ** 2 + (z - cz) ** 2
            if d2 <= r_in2:
                g.clear_box((x, -3, z), (x, 2, z))
            elif d2 <= r_out2:
                g.recolor_box((x, -3, z), (x, 2, z), rim_key)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Twin T-bar chrome stabilizer feet
    for cx in (-42, 41):
        g.fill_box((cx - 2, -10, 0), (cx + 1, 9, 1), "corp_chrome")
        g.fill_box((cx - 2, -2, 2), (cx + 1, 1, 5), "corp_chrome")
    # Rounded-corner cream fiberglass partition wall (z=5..75)
    g.fill_box((-58, -3, 5), (57, 2, 75), "corp_cream")
    for x0, z0, x1, z1 in ((-58, 72, -55, 75), (54, 72, 57, 75)):
        g.clear_box((x0, -3, z0), (x1, 2, z1))
    # 3 circular Space-Age porthole cutouts
    _carve_porthole(g, -35.5, 48.0, 11.5, "corp_teal")
    _carve_porthole(g, -0.5, 48.0, 12.5, "corp_mustard")
    _carve_porthole(g, 34.5, 48.0, 11.5, "corp_teal")
    # Lower walnut magazine/brochure trough along front base
    g.fill_box((-30, -8, 10), (29, -4, 18), "corp_walnut")
    g.clear_box((-28, -7, 12), (27, -4, 18))
    for i, x in enumerate(range(-24, 22, 10)):
        key = ("corp_orange", "corp_teal", "corp_mustard", "corp_cream")[i % 4]
        g.fill_box((x, -6, 12), (x + 6, -5, 22), key)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
