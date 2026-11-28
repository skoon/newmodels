"""Med station: a wall-mounted white medical cabinet over a hull counter, a green vitals screen and a red cross.

The back sits flush on the +Y cell edge (y = 31); placement shifts it onto the wall face.
"""

from themes.retro.conventions import HALF_CELL
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

LO_X, HI_X = -18, 17
BACK = HALF_CELL - 1
COUNTER_FRONT = BACK - 17
PANEL_FRONT = BACK - 7
COUNTER_TOP = 30
TOP = 72
SCREEN = ((-14, 2), (40, 56))  # x and z span of the screen on the panel front
TRACE = (0, 0, 0, 3, -2, 5, 0, 0, 0, 0, 2, 0, 0, 0, 0)  # vitals line, height per column

MARKERS = (Marker("light_screen", (-6.0, float(PANEL_FRONT - 4), 48.0)),)
INFO = AssetInfo(
    "med_station",
    "station",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    lights=(LightSpec("light_screen", PALETTE["led_green"].hex, 0.8, 2.0),),
)


def _screen(g: VoxelGrid) -> None:
    """A bezel-framed dark screen with a green vitals trace."""
    (x0, x1), (z0, z1) = SCREEN
    g.fill_box((x0, PANEL_FRONT - 1, z0), (x1, PANEL_FRONT - 1, z1), "bezel")
    g.fill_box((x0 + 1, PANEL_FRONT - 2, z0 + 1), (x1 - 1, PANEL_FRONT - 2, z1 - 1), "glass_dark")
    for i, dz in enumerate(TRACE):
        g.set((x0 + 1 + i, PANEL_FRONT - 2, z0 + 7 + dz), "led_green")


def _counter(g: VoxelGrid) -> None:
    g.fill_box((LO_X, COUNTER_FRONT, 0), (HI_X, BACK, COUNTER_TOP), "hull")
    g.recolor_box((LO_X, COUNTER_FRONT, 0), (HI_X, BACK, 2), "hazard_black")
    g.recolor_box((LO_X, COUNTER_FRONT, COUNTER_TOP), (HI_X, BACK, COUNTER_TOP), "steel")
    g.recolor_box((-1, COUNTER_FRONT, 4), (0, COUNTER_FRONT, COUNTER_TOP - 2), "hull_dark")  # cupboard doors


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    _counter(g)
    g.fill_box((LO_X, PANEL_FRONT, COUNTER_TOP + 1), (HI_X, BACK, TOP), "suit_white")
    _screen(g)
    g.fill_box((9, PANEL_FRONT - 1, 44), (12, PANEL_FRONT - 1, 55), "medical_red")  # red cross
    g.fill_box((5, PANEL_FRONT - 1, 48), (16, PANEL_FRONT - 1, 51), "medical_red")
    g.fill_box((-17, PANEL_FRONT - 2, COUNTER_TOP + 1), (-16, PANEL_FRONT - 1, 38), "steel")  # injector
    g.fill_box((-17, PANEL_FRONT - 4, COUNTER_TOP + 1), (-16, PANEL_FRONT - 3, 33), "toxin_green")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS)
