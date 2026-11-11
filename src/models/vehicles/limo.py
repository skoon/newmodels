"""Stretch limousine: 2 x 8 cells (1.76 x 7.04 m), nose at -Y. Powered.

Long black shell, a continuous glazed band with body-coloured pillars, chrome
rocker trim and a magenta underglow along both sills.
"""

from models.vehicles.common import BUMPER, GLASS, HEADLIGHT, TAILLIGHT, TRIM, build_wheels
from models.vehicles.wear import vehicle_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 8)
WHEEL_COUNT = 4
WHEEL_RADIUS = 4
AXLES = (-42, 40)
WHEELS_X = ((-16, -13), (12, 15))
ROOF_Z = 25
WEAR_RULES = wear_rules(
    {
        "helmet_black": ("grime", "rust"),
        "chrome": ("grime", "rust"),
        "boot_black": ("grime",),
    },
    stain_count=30,
    chip_keys=frozenset({"helmet_black"}),
)


def _add_shell(g: VoxelGrid) -> None:
    g.fill_box((-15, -62, 4), (14, 61, 16), "helmet_black")
    g.clear_box((-14, -60, 6), (13, 59, 16))
    g.recolor_box((-15, -62, 4), (14, 61, 5), "steel_dark")
    g.fill_box((-14, -62, 17), (13, -57, 17), "helmet_black")
    g.fill_box((-14, 56, 17), (13, 61, 17), "helmet_black")


def _add_cabin(g: VoxelGrid) -> None:
    g.fill_box((-12, -56, 17), (11, 55, ROOF_Z), "helmet_black")
    g.clear_box((-11, -54, 18), (10, 53, ROOF_Z - 1))
    g.recolor_box((-11, -54, ROOF_Z), (10, 53, ROOF_Z), "helmet_black")
    for x in (-12, 11):
        g.recolor_box((x, -52, 19), (x, 51, 23), GLASS)
        for y in range(-48, 52, 16):
            g.recolor_box((x, y, 19), (x, y, 23), "helmet_black")
    g.recolor_box((-11, -56, 19), (10, -56, 23), GLASS)
    g.recolor_box((-11, 55, 19), (10, 55, 23), GLASS)
    # chrome belt line and a divider behind the driver
    for x in (-12, 11):
        g.recolor_box((x, -54, 17), (x, 53, 17), TRIM)
    g.recolor_box((-11, -18, 18), (10, -18, 23), "bezel")


def _add_lights(g: VoxelGrid) -> None:
    for x0, x1 in ((-13, -10), (9, 12)):
        g.fill_box((x0, -63, 10), (x1, -63, 12), HEADLIGHT)
        g.fill_box((x0, 62, 10), (x1, 62, 13), TAILLIGHT)
    g.fill_box((-15, -63, 6), (14, -63, 9), BUMPER)
    g.fill_box((-15, 62, 6), (14, 62, 9), BUMPER)
    g.fill_box((-6, -63, 9), (5, -63, 10), TRIM)
    # magenta underglow along both sills
    for x in (-15, 14):
        g.fill_box((x, -58, 3), (x, 57, 3), "neon_magenta")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-15, -30, 6), (-15, 30, 9), "rust")
    g.recolor_box((-11, 30, ROOF_Z), (-4, 44, ROOF_Z), "grime")
    g.recolor_box((6, 62, 7), (11, 62, 8), "tape_grey")
    g.clear_box((11, 10, 20), (11, 16, 22))
    for step in range(6):
        g.recolor_box((-14 + step, 62, 6 + step), (-14 + step, 62, 7 + step),
                      "graffiti_pink")


def _clean_vehicle():
    body = VoxelGrid()
    _add_shell(body)
    _add_cabin(body)
    _add_lights(body)
    grids = {"body": body}
    pivots = {"body": (0.0, 0.0, 0.0)}
    for name, tyre, pivot in build_wheels(body, WHEELS_X, AXLES, WHEEL_RADIUS,
                                          axle_names=("F", "R")):
        grids[name] = tyre
        pivots[name] = pivot
    return grids, pivots


def build() -> list[ModelSpec]:
    grids, pivots = _clean_vehicle()
    return vehicle_variants("limo", grids, pivots, WEAR_RULES, _add_worn_detail)
