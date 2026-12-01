"""Wall-mounted Space-Corp clerical/microfiche workstation kiosk: fiberglass hood, CRT & cantilevered deck."""

from themes.retro import details
from themes.retro.conventions import HALF_CELL
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

BACK = HALF_CELL - 1  # 31
INFO = AssetInfo(
    "workstation_compact",
    "station",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    lights=(LightSpec("light_screen", PALETTE["crt_green"].hex, 1.2, 2.6),),
)
MARKERS = (Marker("light_screen", (0.0, 12.0, 52.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Tapered pedestal column flush to back wall (y=31)
    g.fill_box((-14, 18, 0), (13, BACK, 4), "corp_chrome")
    g.fill_box((-12, 20, 5), (11, BACK, 33), "corp_teal")
    # Cantilevered keyboard shelf
    g.fill_box((-22, 6, 31), (21, BACK, 35), "corp_cream")
    for x in range(-18, 17, 3):
        for y in (9, 12, 15):
            g.set((x, y, 36), "bezel")
    g.set((12, 9, 36), "led_amber")
    # Rounded fiberglass CRT hood
    g.fill_box((-24, 14, 36), (23, BACK, 71), "corp_cream")
    g.recolor_box((-24, 14, 36), (-22, BACK, 71), "corp_teal")
    g.recolor_box((22, 14, 36), (23, BACK, 71), "corp_teal")
    g.fill_box((-20, 16, 72), (19, BACK, 73), "corp_cream")
    # Recessed green CRT screen
    g.clear_box((-18, 14, 43), (17, 14, 65))
    details.crt_screen(g, (-18, 15, 43), (17, 16, 65), facing="-y", seed=5301)
    # Status strip & document slot
    g.fill_box((-16, 14, 38), (-4, 14, 40), "bezel")
    details.led_grid(g, (-15, 14, 39), (-5, 14, 39), facing="-y", seed=5302, keys=("led_amber", "led_green"))
    g.recolor_box((4, 14, 38), (16, 14, 39), "corp_orange")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS, rules=RULES)
