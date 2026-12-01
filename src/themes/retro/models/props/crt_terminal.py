"""Green-screen computer terminal: boxy pedestal, sloped keyboard deck and a chunky CRT head."""

from themes.retro import details
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

INFO = AssetInfo(
    "crt_terminal",
    "station",
    "props",
    footprint_cells=(1, 1),
    lights=(LightSpec("light_screen", PALETTE["crt_green"].hex, 1.5, 3.0),),
)
MARKERS = (Marker("light_screen", (0.0, -10.0, 36.0)),)
SEED = 4101


def _deck_top(y: int) -> int:
    return 18 + (y + 14) // 2


def _pedestal(grid: VoxelGrid) -> None:
    grid.fill_box((-17, -7, 0), (16, 14, 2), "hull_dark")
    grid.fill_box((-16, -6, 3), (15, 13, 21), "hull")
    details.panel_seams(grid, (-16, -6, 3), (15, 13, 21), spacing=10, axis_face="-y")
    details.led_grid(
        grid,
        (-12, -6, 6),
        (-4, -6, 14),
        facing="-y",
        seed=SEED,
        keys=("led_red", "led_amber", "led_green"),
    )


def _keyboard(grid: VoxelGrid) -> None:
    for y in range(-14, -5):
        grid.fill_box((-16, y, 16), (15, y, _deck_top(y)), "hull")
    for y in range(-13, -6, 2):
        for x in range(-13, 13, 3):
            grid.fill_box((x, y, _deck_top(y) + 1), (x + 1, y, _deck_top(y) + 1), "bezel")
    for x, y in ((-10, -11), (5, -9), (11, -13)):
        grid.set((x, y, _deck_top(y) + 1), "led_amber")


def _head(grid: VoxelGrid) -> None:
    grid.fill_box((-18, -6, 24), (17, 13, 47), "hull")
    grid.fill_box((-14, 10, 44), (13, 13, 47), "hull_dark")
    grid.clear_box((-14, -6, 28), (13, -6, 45))
    details.crt_screen(grid, (-14, -5, 28), (13, -4, 45), facing="-y", seed=SEED)
    for x in range(-10, 10, 3):
        grid.set((x, 2, 48), "hull_dark")
    details.rivet_row(grid, (-17, -7, 26), (-17, -7, 46), every=10)
    details.rivet_row(grid, (16, -7, 26), (16, -7, 46), every=10)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _pedestal(grid)
    _keyboard(grid)
    _head(grid)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
