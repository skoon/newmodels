"""Box truck: 2 x 8 cells (1.76 x 7.04 m), nose at -Y. Powered.

Ladder chassis, a cab with a windscreen and exhaust stack, a ribbed cargo box
with a roll-up rear door, and six wheels on single front and dual rear axles.
"""

from models.vehicles.common import BUMPER, GLASS, HEADLIGHT, TAILLIGHT, TRIM, build_wheels
from models.vehicles.wear import vehicle_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 8)
WHEEL_COUNT = 6
WHEEL_RADIUS = 5
AXLES = (-52, 24, 40)
WHEELS_X = ((-16, -13), (12, 15))
BOX_TOP_Z = 56
CAB_TOP_Z = 40
WEAR_RULES = wear_rules(
    {
        "vend_body": ("grime", "rust"),
        "tech_white": ("grime", "tech_grey"),
        "steel_dark": ("rust",),
        "chrome": ("rust",),
        "boot_black": ("grime",),
    },
    stain_count=36,
    chip_keys=frozenset({"tech_white", "vend_body"}),
)


def _add_chassis(g: VoxelGrid) -> None:
    for x0 in (-13, 10):
        g.fill_box((x0, -62, 6), (x0 + 2, 62, 9), "steel_dark")
    for y in range(-56, 62, 16):
        g.fill_box((-13, y, 6), (12, y + 1, 8), "steel_dark")


def _add_cab(g: VoxelGrid) -> None:
    g.fill_box((-15, -62, 10), (14, -34, CAB_TOP_Z), "vend_body")
    g.clear_box((-14, -60, 13), (13, -36, CAB_TOP_Z - 1))
    g.recolor_box((-12, -62, 26), (11, -62, 37), GLASS)
    for x in (-15, 14):
        g.recolor_box((x, -60, 26), (x, -40, 36), GLASS)
        g.recolor_box((x, -39, 26), (x, -39, 36), "vend_body")
    g.recolor_box((-15, -62, 10), (14, -61, 13), "chrome_dark")
    # exhaust stack behind the cab
    g.fill_box((-16, -34, 10), (-16, -32, 48), "pipe_steel")
    g.recolor_box((-16, -34, 46), (-16, -32, 48), "rust")


def _add_box(g: VoxelGrid) -> None:
    g.fill_box((-16, -30, 10), (15, 62, BOX_TOP_Z), "tech_white")
    g.clear_box((-15, -28, 13), (14, 60, BOX_TOP_Z - 1))
    g.recolor_box((-16, -30, 10), (15, 62, 12), "steel_dark")
    for y in range(-24, 60, 10):
        for x in (-16, 15):
            g.recolor_box((x, y, 13), (x, y, BOX_TOP_Z - 1), "tech_grey")
    # roll-up rear door with horizontal slats
    g.recolor_box((-15, 62, 13), (14, 62, BOX_TOP_Z - 2), "tech_grey")
    for z in range(16, BOX_TOP_Z - 2, 5):
        g.recolor_box((-15, 62, z), (14, 62, z), "steel_dark")
    g.recolor_box((-2, 62, 30), (1, 62, 34), TRIM)


def _add_lights(g: VoxelGrid) -> None:
    for x0, x1 in ((-13, -9), (8, 12)):
        g.fill_box((x0, -63, 14), (x1, -63, 16), HEADLIGHT)
        g.fill_box((x0, 63, 14), (x1, 63, 18), TAILLIGHT)
    g.fill_box((-15, -63, 9), (14, -63, 12), BUMPER)
    g.fill_box((-15, 63, 9), (15, 63, 12), BUMPER)
    g.fill_box((-5, -63, 13), (4, -63, 13), TRIM)


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-16, -18, 12), (-16, 40, 18), "rust")
    g.recolor_box((-10, 62, 18), (-2, 62, 26), "tape_grey")
    g.recolor_box((-8, -10, BOX_TOP_Z), (6, 30, BOX_TOP_Z), "grime")
    g.clear_box((14, 30, 30), (14, 36, 34))
    for step in range(7):
        g.recolor_box((-15 + step, 62, 14 + step), (-15 + step, 62, 15 + step),
                      "graffiti_pink")


def _clean_vehicle():
    body = VoxelGrid()
    _add_chassis(body)
    _add_cab(body)
    _add_box(body)
    _add_lights(body)
    grids = {"body": body}
    pivots = {"body": (0.0, 0.0, 0.0)}
    for name, tyre, pivot in build_wheels(body, WHEELS_X, AXLES, WHEEL_RADIUS,
                                          axle_names=("F", "M", "R")):
        grids[name] = tyre
        pivots[name] = pivot
    return grids, pivots


def build() -> list[ModelSpec]:
    grids, pivots = _clean_vehicle()
    return vehicle_variants("truck", grids, pivots, WEAR_RULES, _add_worn_detail)
