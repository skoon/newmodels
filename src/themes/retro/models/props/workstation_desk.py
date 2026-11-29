"""Space-Corp executive boomerang desk: cantilevered cream top, walnut drawer pod, CRT, lamp & trays."""

from themes.retro import details
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo(
    "workstation_desk",
    "station",
    "props",
    footprint_cells=(2, 1),
    lights=(LightSpec("light_screen", PALETTE["crt_green"].hex, 1.4, 3.0),),
)
MARKERS = (Marker("light_screen", (-18.0, -6.0, 42.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())


def _legs_and_pedestal(g: VoxelGrid) -> None:
    # Left flared chrome sled leg
    g.fill_box((-52, -16, 0), (-49, 16, 1), "corp_chrome")
    for z in range(2, 24):
        x = -50 + (z - 2) // 5
        g.fill_box((x, -2, z), (x + 2, 2, z), "corp_chrome")
    # Right chrome sled leg under drawer pod
    g.fill_box((46, -16, 0), (49, 16, 1), "corp_chrome")
    g.fill_box((46, -12, 2), (49, -10, 10), "corp_chrome")
    g.fill_box((46, 10, 2), (49, 12, 10), "corp_chrome")
    # Suspended walnut 3-drawer pod
    g.fill_box((24, -18, 9), (52, 18, 23), "corp_walnut")
    for z in (13, 18):
        g.recolor_box((25, -18, z), (51, -18, z), "hull_dark")
    for z in (11, 16, 21):
        g.fill_box((34, -19, z), (42, -19, z), "corp_chrome")
    # Teal modesty apron
    g.fill_box((-44, 14, 12), (23, 16, 23), "corp_teal")


def _desktop(g: VoxelGrid) -> None:
    # Rounded-corner Space-Age cream desktop
    g.fill_box((-56, -20, 24), (55, 19, 26), "corp_cream")
    g.clear_box((-56, -20, 24), (-54, -18, 26))
    g.clear_box((53, -20, 24), (55, -18, 26))
    g.clear_box((-56, 17, 24), (-54, 19, 26))
    g.clear_box((53, 17, 24), (55, 19, 26))
    # Walnut blotter inlay
    g.recolor_box((-36, -17, 26), (16, 12, 26), "corp_walnut")


def _crt_and_clutter(g: VoxelGrid) -> None:
    # Angled/chunky retro CRT terminal on left-center
    g.fill_box((-30, 1, 27), (-6, 15, 30), "corp_teal")
    g.fill_box((-32, -2, 31), (-4, 16, 51), "corp_cream")
    g.recolor_box((-32, -2, 31), (-4, 0, 51), "corp_teal")
    g.clear_box((-29, -2, 34), (-7, -2, 48))
    details.crt_screen(g, (-29, -1, 34), (-7, 0, 48), facing="-y", seed=5101)
    # Keyboard
    g.fill_box((-31, -14, 27), (-5, -5, 28), "corp_cream")
    for x in range(-29, -6, 3):
        for y in (-12, -9, -7):
            g.set((x, y, 29), "bezel")
    g.set((-9, -12, 29), "led_amber")
    # Mustard saucer desk lamp on right-back
    fill_cylinder(g, (40.5, 11.5), 27, 28, 4.5, "corp_chrome")
    g.fill_box((40, 11, 29), (41, 12, 42), "corp_chrome")
    fill_cylinder(g, (38.5, 9.5), 43, 46, 6.5, "corp_mustard")
    fill_cylinder(g, (38.5, 9.5), 42, 42, 4.5, "led_amber")
    # Stacked inbox trays + mug
    g.fill_box((20, -2, 27), (33, 11, 28), "corp_orange")
    g.fill_box((21, -1, 29), (32, 10, 30), "corp_cream")
    g.fill_box((20, -2, 32), (33, 11, 33), "corp_orange")
    g.fill_box((4, -12, 27), (8, -8, 31), "corp_orange")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    _legs_and_pedestal(g)
    _desktop(g)
    _crt_and_clutter(g)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS, rules=RULES)
