"""Pilot console for the derelict bridge: twin CRT screens, a button desk and a central yoke."""

from themes.retro import details
from themes.retro.derelict import derelict_variants
from themes.retro.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

INFO = AssetInfo(
    "cockpit_console",
    "derelict",
    "props",
    footprint_cells=(2, 1),
    lights=(LightSpec("light_screen", PALETTE["crt_green"].hex, 1.4, 3.0),),
)
MARKERS = (Marker("light_screen", (0.0, -4.0, 50.0)),)
LO_X, HI_X = -52, 51
FRONT_Y, BOARD_Y, BACK_Y = -14, 3, 14
SCREENS = ((-46, -9, 21), (8, 45, 22))  # x0, x1, seed
BUTTON_KEYS = ("led_red", "led_amber", "led_green", "led_cyan", "led_blue")


def _desk_top(y: int) -> int:
    """Desk surface rising from the front edge to the rear board."""
    return 18 + (y - FRONT_Y)


def _body(grid: VoxelGrid) -> None:
    grid.fill_box((LO_X + 2, FRONT_Y + 4, 0), (HI_X - 2, BACK_Y, 14), "dhull")
    details.panel_seams(grid, (LO_X + 2, FRONT_Y + 4, 0), (HI_X - 2, BACK_Y, 14), spacing=13, axis_face="-y")
    for y in range(FRONT_Y, BOARD_Y):
        grid.fill_box((LO_X, y, 12), (HI_X, y, _desk_top(y)), "dhull")
        grid.set((LO_X, y, _desk_top(y)), "hull_dark")
        grid.set((HI_X, y, _desk_top(y)), "hull_dark")
    grid.fill_box((LO_X, BOARD_Y, 12), (HI_X, BACK_Y, 64), "dhull")
    grid.fill_box((LO_X, BOARD_Y, 62), (HI_X, BACK_Y, 64), "hull_dark")


def _screens(grid: VoxelGrid) -> None:
    for x0, x1, seed in SCREENS:
        details.crt_screen(grid, (x0, BOARD_Y - 2, 40), (x1, BOARD_Y, 60), facing="-y", seed=seed)


def _buttons(grid: VoxelGrid) -> None:
    for row, y in enumerate((FRONT_Y + 4, FRONT_Y + 8, FRONT_Y + 12)):
        for i, x in enumerate(range(LO_X + 4, HI_X - 3, 4)):
            if abs(x) < 10:  # keep the footing of the yoke clear
                continue
            z = _desk_top(y) + 1
            grid.set((x, y, z), BUTTON_KEYS[(i + row) % len(BUTTON_KEYS)])
            grid.set((x + 1, y, z), "bezel")


def _lamp_strip(grid: VoxelGrid) -> None:
    grid.fill_box((LO_X, BOARD_Y - 1, 31), (HI_X, BOARD_Y - 1, 37), "bezel")
    details.led_grid(
        grid, (LO_X + 3, BOARD_Y - 1, 32), (HI_X - 3, BOARD_Y - 1, 36), facing="-y", seed=23, keys=BUTTON_KEYS
    )


def _yoke(grid: VoxelGrid) -> None:
    base_z = _desk_top(-9)
    grid.fill_box((-3, -9, base_z), (2, -4, base_z + 3), "steel_dark")
    grid.fill_box((-1, -7, base_z + 4), (0, -6, 44), "steel")  # column
    grid.fill_box((-15, -8, 44), (14, -5, 46), "steel")  # crossbar
    for x0 in (-17, 14):  # grips
        grid.fill_box((x0, -9, 40), (x0 + 2, -4, 49), "bezel")
        grid.set((x0 + 1, -9, 48), "led_red")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _body(grid)
    _screens(grid)
    _lamp_strip(grid)
    _buttons(grid)
    _yoke(grid)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
