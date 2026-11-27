"""Wall-mounted control console: kick cabinet, sloped switch desk, twin CRTs and a rainbow LED bank.

The back sits flush on the +Y cell edge (y = 31); placement shifts it 16 voxels onto the wall face.
"""

from themes.retro import details
from themes.retro.conventions import HALF_CELL
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

LO_X, HI_X = -24, 23
BACK = HALF_CELL - 1  # 31
FRONT = BACK - 19  # 12: 20 voxels deep
TOP = 71
DESK_LO, DESK_HI = 26, 40  # desk front edge height and height where it meets the board
BOARD_FRONT = BACK - 5  # 26
ALL_LEDS = ("led_red", "led_amber", "led_green", "led_cyan", "led_magenta", "led_blue")

MARKERS = (Marker("light_panel", (0.0, float(BOARD_FRONT - 2), 45.0)),)
INFO = AssetInfo(
    "control_panel",
    "station",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    lights=(LightSpec("light_panel", PALETTE["led_cyan"].hex, 1.0, 2.5),),
)


def _desk_top(y: int) -> int:
    """Desk surface height, rising from the front edge to the back board."""
    return DESK_LO + 4 + (y - FRONT) * (DESK_HI - DESK_LO - 4) // (BOARD_FRONT - FRONT)


def _body(grid: VoxelGrid) -> None:
    grid.fill_box((LO_X + 2, FRONT + 4, 0), (HI_X - 2, BACK, DESK_LO - 1), "hull")
    grid.fill_box((LO_X + 2, FRONT + 4, 0), (HI_X - 2, FRONT + 4, 2), "hazard_black")
    details.panel_seams(
        grid, (LO_X + 2, FRONT + 4, 3), (HI_X - 2, BACK, DESK_LO - 1), spacing=11, axis_face="-y"
    )
    for y in range(FRONT, BOARD_FRONT):
        grid.fill_box((LO_X, y, DESK_LO), (HI_X, y, _desk_top(y)), "hull")
        grid.set((LO_X, y, _desk_top(y)), "hull_dark")
        grid.set((HI_X, y, _desk_top(y)), "hull_dark")
    grid.fill_box((LO_X, FRONT, DESK_LO), (HI_X, FRONT, DESK_LO + 1), "hull_dark")
    grid.fill_box((LO_X, BOARD_FRONT, DESK_LO), (HI_X, BACK, TOP), "hull")
    grid.fill_box((LO_X, BOARD_FRONT, TOP - 2), (HI_X, BACK, TOP), "hull_dark")


def _switches(grid: VoxelGrid) -> None:
    """Rows of toggles on the desk, with an LED pip beside every other one."""
    for row, y in enumerate((FRONT + 3, FRONT + 7, FRONT + 11)):
        for i, x in enumerate(range(LO_X + 4, HI_X - 2, 4)):
            z = _desk_top(y) + 1
            grid.set((x, y, z), "steel")
            if (i + row) % 2 == 0:
                grid.set((x + 1, y, z - 1), ALL_LEDS[(i + row) % len(ALL_LEDS)])


def _board(grid: VoxelGrid) -> None:
    w = BOARD_FRONT - 1
    for x0, x1, seed in ((LO_X + 3, -3, 11), (2, HI_X - 3, 12)):
        details.crt_screen(grid, (x0, w, 50), (x1, BOARD_FRONT, 66), facing="-y", seed=seed)
    grid.fill_box((LO_X + 2, BOARD_FRONT, 41), (HI_X - 2, BOARD_FRONT, 48), "bezel")
    details.led_grid(
        grid,
        (LO_X + 3, BOARD_FRONT, 42),
        (HI_X - 3, BOARD_FRONT, 47),
        facing="-y",
        seed=7,
        keys=ALL_LEDS,
    )
    details.rivet_row(grid, (LO_X + 2, w, 69), (HI_X - 2, w, 69), every=6)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _body(grid)
    _switches(grid)
    _board(grid)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
