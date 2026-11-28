"""Vending machine: a dark cabinet with a lit amber sign, shelves of goods behind the window, keypad and tray."""

from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

LO_X, HI_X = -20, 19
LO_Y, HI_Y = -14, 13
TOP = 83
GOODS = ("medical_red", "suit_yellow", "suit_teal", "crate_wood")

MARKERS = (Marker("light_front", (0.0, float(LO_Y - 3), 60.0)),)
INFO = AssetInfo(
    "vending_machine",
    "station",
    "props",
    footprint_cells=(1, 1),
    lights=(LightSpec("light_front", PALETTE["led_amber"].hex, 0.8, 2.0),),
)


def _window(g: VoxelGrid) -> None:
    """A recessed window with four shelves of coloured goods."""
    g.clear_box((LO_X + 3, LO_Y, 30), (6, LO_Y + 1, 72))
    g.recolor_box((LO_X + 3, LO_Y + 2, 30), (6, LO_Y + 2, 72), "subfloor")
    for row, z in enumerate(range(32, 72, 10)):
        g.fill_box((LO_X + 3, LO_Y + 1, z), (6, LO_Y + 1, z), "steel_dark")
        for i, x in enumerate(range(LO_X + 4, 4, 4)):
            g.fill_box((x, LO_Y + 1, z + 1), (x + 2, LO_Y + 1, z + 5), GOODS[(row + i) % len(GOODS)])


def _keypad(g: VoxelGrid) -> None:
    g.recolor_box((9, LO_Y, 50), (15, LO_Y, 64), "bezel")
    for x in (10, 12, 14):
        for z in (52, 55, 58):
            g.set((x, LO_Y, z), "led_green")
    g.set((12, LO_Y, 62), "led_red")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((LO_X, LO_Y, 0), (HI_X, HI_Y, TOP), "hull_dark")
    g.recolor_box((LO_X, LO_Y, 0), (HI_X, HI_Y, 2), "hazard_black")
    g.recolor_box((LO_X + 2, LO_Y, 76), (HI_X - 2, LO_Y, 80), "led_amber")  # lit sign
    _window(g)
    _keypad(g)
    g.clear_box((LO_X + 4, LO_Y, 10), (4, LO_Y + 2, 18))  # dispense tray
    g.recolor_box((LO_X + 4, LO_Y + 3, 10), (4, LO_Y + 3, 18), "subfloor")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
