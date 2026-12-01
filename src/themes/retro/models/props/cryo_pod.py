"""Cryo pod: an upright hull capsule on a plinth, its frosted window glowing cyan, with coolant pipes behind."""

from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

LO_X, HI_X = -16, 15
LO_Y, HI_Y = -14, 13
TOP = 86
WINDOW = ((-10, 9), (16, 74))  # x and z span of the window on the front

MARKERS = (Marker("light_glass", (0.0, float(LO_Y - 3), 46.0)),)
INFO = AssetInfo(
    "cryo_pod",
    "station",
    "props",
    footprint_cells=(1, 1),
    lights=(LightSpec("light_glass", PALETTE["led_cyan"].hex, 1.0, 2.5),),
)


def _window(g: VoxelGrid) -> None:
    """Frosted cyan glass in a dark frame, with the shadow of a sleeper behind it."""
    (x0, x1), (z0, z1) = WINDOW
    g.recolor_box((x0 - 1, LO_Y, z0 - 1), (x1 + 1, LO_Y, z1 + 1), "hull_dark")
    g.recolor_box((x0, LO_Y, z0), (x1, LO_Y, z1), "led_cyan")
    g.recolor_box((-3, LO_Y, 62), (2, LO_Y, 69), "glass_dark")  # head
    g.recolor_box((-5, LO_Y, 30), (4, LO_Y, 60), "glass_dark")  # body


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((LO_X - 2, LO_Y - 2, 0), (HI_X + 2, HI_Y, 5), "hull_dark")  # plinth
    g.fill_box((LO_X, LO_Y, 6), (HI_X, HI_Y, TOP), "hull")
    g.recolor_box((LO_X, LO_Y, TOP - 3), (HI_X, HI_Y, TOP), "hull_dark")
    _window(g)
    g.fill_box((LO_X + 2, LO_Y - 1, 9), (LO_X + 5, LO_Y - 1, 12), "bezel")  # status panel
    g.set((LO_X + 3, LO_Y - 2, 10), "led_green")
    for x in (-8, 6):  # coolant pipes down the back
        g.fill_box((x, HI_Y + 1, 6), (x + 2, HI_Y + 3, TOP - 4), "steel")
        g.fill_box((x, HI_Y + 1, 40), (x + 2, HI_Y + 3, 42), "rust_dark")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
