"""Server rack: dark cabinet with a hull bezel, LED-studded server units and vented side panels."""

from themes.retro import details
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

LO_X, HI_X = -20, 19
LO_Y, HI_Y = -14, 13
TOP = 79
BEZEL = 3
UNIT = 6

MARKERS = (Marker("light_leds", (0.0, float(LO_Y - 2), 40.0)),)
INFO = AssetInfo(
    "server_rack",
    "station",
    "props",
    footprint_cells=(1, 1),
    lights=(LightSpec("light_leds", PALETTE["led_amber"].hex, 1.0, 2.5),),
)


def _units(grid: VoxelGrid) -> None:
    """Recessed server units on the front, each with a grille and a row of LEDs."""
    x0, x1 = LO_X + BEZEL, HI_X - BEZEL
    z0, z1 = BEZEL + 2, TOP - BEZEL
    grid.clear_box((x0, LO_Y, z0), (x1, LO_Y, z1))
    for i, z in enumerate(range(z0, z1 - UNIT + 2, UNIT)):
        grid.recolor_box((x0, LO_Y + 1, z), (x1, LO_Y + 1, z + UNIT - 2), "bezel")
        grid.recolor_box((x0, LO_Y + 1, z + UNIT - 1), (x1, LO_Y + 1, z + UNIT - 1), "hull_dark")
        for x in range(x0 + 1, x0 + 14, 2):
            grid.set((x, LO_Y + 1, z + 2), "grate")
        details.led_grid(
            grid,
            (x1 - 12, LO_Y + 1, z + 1),
            (x1 - 1, LO_Y + 1, z + 3),
            facing="-y",
            seed=31 + i,
            keys=("led_amber", "led_green", "led_red"),
        )


def _vents(grid: VoxelGrid) -> None:
    """Horizontal slots in both side panels, dark inside."""
    for face_x, inward in ((LO_X, LO_X + 1), (HI_X, HI_X - 1)):
        for z in range(10, TOP - 8, 4):
            grid.clear_box((face_x, LO_Y + 5, z), (face_x, HI_Y - 5, z + 1))
            grid.recolor_box((inward, LO_Y + 5, z), (inward, HI_Y - 5, z + 1), "subfloor")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    grid.fill_box((LO_X, LO_Y, 0), (HI_X, HI_Y, TOP), "hull_dark")
    grid.recolor_box((LO_X, LO_Y, 0), (HI_X, LO_Y, TOP), "hull")
    grid.recolor_box((LO_X, LO_Y, TOP), (HI_X, HI_Y, TOP), "hull")
    grid.recolor_box((LO_X, LO_Y, 0), (HI_X, HI_Y, 2), "hazard_black")
    _units(grid)
    _vents(grid)
    for x in (LO_X + 1, HI_X - 1):
        for z in (1, TOP - 1):
            grid.set((x, LO_Y, z), "rust_dark")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
