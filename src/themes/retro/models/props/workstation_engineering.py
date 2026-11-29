"""Heavy technical diagnostics & CAD workstation: A-frame legs, walnut bench, dual CRTs & pegboard."""

from themes.retro import details
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

INFO = AssetInfo(
    "workstation_engineering",
    "station",
    "props",
    footprint_cells=(2, 1),
    lights=(LightSpec("light_screen", PALETTE["led_amber"].hex, 1.5, 3.2),),
)
MARKERS = (Marker("light_screen", (0.0, -6.0, 56.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())


def _frame_and_bench(g: VoxelGrid) -> None:
    # Industrial plinths with hazard kick stripes
    for x0, x1 in ((-58, -46), (45, 57)):
        g.fill_box((x0, -20, 0), (x1, 22, 3), "hull_dark")
        details.hazard_stripes(g, (x0, -20, 0), (x1, -20, 2), period=4)
        g.fill_box((x0 + 2, -16, 4), (x1 - 2, 18, 27), "corp_teal")
    # Lower shelf / power unit
    g.fill_box((-45, 4, 6), (44, 20, 18), "hull_dark")
    details.led_grid(g, (-40, 4, 9), (-26, 4, 15), facing="-y", seed=5201, keys=("led_amber", "led_green"))
    # Thick walnut worktop
    g.fill_box((-58, -22, 28), (57, 23, 31), "corp_walnut")
    g.recolor_box((-58, -22, 28), (57, -22, 31), "hull_dark")


def _riser_and_monitors(g: VoxelGrid) -> None:
    # Rear gantry & pegboard
    g.fill_box((-56, 15, 32), (55, 22, 74), "hull")
    g.recolor_box((-52, 15, 36), (51, 15, 68), "hull_dark")
    # Overhead light hood
    g.fill_box((-56, 4, 71), (55, 22, 76), "corp_teal")
    g.fill_box((-48, 6, 70), (47, 12, 70), "dome_amber")
    # Dual CRTs side by side
    for x0, x1, seed in ((-46, -16, 5202), (15, 45, 5203)):
        g.fill_box((x0 - 2, 1, 32), (x1 + 2, 15, 53), "corp_cream")
        g.clear_box((x0, 1, 35), (x1, 1, 50))
        details.crt_screen(g, (x0, 2, 35), (x1, 3, 50), facing="-y", seed=seed)
    # Central oscillograph & tape drive bay
    g.fill_box((-12, 3, 32), (11, 15, 51), "bezel")
    details.led_grid(g, (-10, 3, 36), (9, 3, 47), facing="-y", seed=5204, keys=("led_amber", "led_cyan", "led_red"))
    # Hanging tools on pegboard above monitors
    for tx in (-38, -32, 28, 35):
        g.fill_box((tx, 14, 57), (tx + 1, 14, 66), "corp_chrome")
        g.fill_box((tx, 14, 56), (tx + 1, 14, 58), "corp_orange")
    # Keyboard & test lead box on bench
    g.fill_box((-22, -15, 32), (14, -6, 33), "bezel")
    g.fill_box((-46, -15, 32), (-30, -5, 36), "corp_orange")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    _frame_and_bench(g)
    _riser_and_monitors(g)
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS, rules=RULES)
