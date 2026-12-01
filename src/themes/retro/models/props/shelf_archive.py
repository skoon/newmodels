"""Freestanding Space-Corp magnetic-tape & microfilm library shelf with glowing cyan index header."""

from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

INFO = AssetInfo(
    "shelf_archive",
    "station",
    "props",
    footprint_cells=(1, 1),
    lights=(LightSpec("light_header", PALETTE["led_cyan"].hex, 1.0, 2.4),),
)
MARKERS = (Marker("light_header", (0.0, -16.0, 75.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())
REEL_KEYS = ("corp_orange", "corp_mustard", "corp_teal", "corp_cream")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Lower walnut catalog plinth
    g.fill_box((-26, -14, 0), (25, 13, 12), "corp_walnut")
    g.recolor_box((-26, -14, 0), (25, 13, 2), "corp_chrome")
    for x in (-14, 10):
        g.fill_box((x, -15, 6), (x + 4, -15, 7), "corp_chrome")
    # Sculpted cream & teal side end-frames
    for x0, x1 in ((-26, -23), (22, 25)):
        g.fill_box((x0, -13, 13), (x1, 12, 79), "corp_cream")
        g.recolor_box((x0, -13, 13), (x1, -11, 79), "corp_teal")
        g.recolor_box((x0, 10, 13), (x1, 12, 79), "corp_teal")
    # Center divider spine
    g.fill_box((-22, -1, 13), (21, 0, 71), "corp_teal")
    # 4 tiers of chrome shelf rods + color-coded data tape canisters (front & back)
    for row, z in enumerate((16, 30, 44, 58)):
        g.fill_box((-22, -11, z), (21, 10, z), "corp_chrome")
        for idx, x in enumerate(range(-20, 19, 4)):
            key = REEL_KEYS[(row + idx) % len(REEL_KEYS)]
            g.fill_box((x, -10, z + 1), (x + 2, -2, z + 10), key)
            g.fill_box((x, 1, z + 1), (x + 2, 9, z + 10), key)
    # Glowing cyan index marquee header
    g.fill_box((-26, -14, 72), (25, 13, 80), "corp_cream")
    g.recolor_box((-22, -14, 74), (21, -14, 77), "led_cyan")
    g.recolor_box((-22, 13, 74), (21, 13, 77), "led_cyan")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS, rules=RULES)
