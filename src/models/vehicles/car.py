"""Four-door sedan: 2 x 5 cells (1.76 x 4.40 m), nose at -Y. Powered.

Shell body with a hollow cabin, glazed greenhouse, chrome bumpers and grille,
warm headlights and red tail lights.
"""

from models.vehicles.common import BUMPER, GLASS, HEADLIGHT, TAILLIGHT, TRIM, build_wheels
from models.vehicles.wear import vehicle_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 5)
WHEEL_COUNT = 4
WHEEL_RADIUS = 4
AXLES = (-26, 22)
WHEELS_X = ((-16, -13), (12, 15))
ROOF_Z = 23
WEAR_RULES = wear_rules(
    {
        "seat_red": ("grime", "rust"),
        "steel_dark": ("rust",),
        "chrome": ("grime",),
        "boot_black": ("grime",),
    },
    stain_count=30,
    chip_keys=frozenset({"seat_red"}),
)


def _add_shell(g: VoxelGrid) -> None:
    g.fill_box((-15, -37, 4), (14, 36, 12), "seat_red")
    g.clear_box((-14, -35, 6), (13, 34, 12))
    g.recolor_box((-15, -37, 4), (14, 36, 5), "steel_dark")
    g.fill_box((-14, -37, 13), (13, -16, 13), "seat_red")  # bonnet
    g.fill_box((-14, 21, 13), (13, 36, 13), "seat_red")  # boot lid


def _add_cabin(g: VoxelGrid) -> None:
    g.fill_box((-12, -15, 13), (11, 20, ROOF_Z), "seat_red")
    g.clear_box((-11, -13, 14), (10, 18, ROOF_Z - 1))
    g.recolor_box((-11, -13, ROOF_Z), (10, 18, ROOF_Z), "seat_red")
    g.recolor_box((-11, -15, 16), (10, -15, 21), GLASS)
    g.recolor_box((-11, 20, 16), (10, 20, 21), GLASS)
    for x in (-12, 11):
        g.recolor_box((x, -12, 16), (x, 17, 21), GLASS)
        for y in (-7, 5):
            g.recolor_box((x, y, 16), (x, y, 21), "seat_red")


def _add_trim(g: VoxelGrid) -> None:
    for x0, x1 in ((-13, -10), (9, 12)):
        g.fill_box((x0, -38, 10), (x1, -38, 11), HEADLIGHT)
        g.fill_box((x0, 37, 10), (x1, 37, 12), TAILLIGHT)
    g.fill_box((-7, -38, 8), (6, -38, 9), TRIM)
    g.fill_box((-15, -38, 6), (14, -38, 7), BUMPER)
    g.fill_box((-15, 37, 6), (14, 37, 7), BUMPER)
    g.fill_box((-1, 37, 8), (0, 37, 9), "tech_white")
    g.recolor_box((-15, -18, 12), (14, 18, 12), "seat_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-15, -20, 6), (-15, 18, 9), "rust")
    g.recolor_box((-6, 37, 7), (5, 37, 7), "tape_grey")
    g.recolor_box((-9, 24, 13), (-2, 32, 13), "grime")
    g.clear_box((11, -10, 17), (11, -6, 19))
    for step in range(5):
        g.recolor_box((-12 + step, -37, 6 + step), (-12 + step, -37, 7 + step),
                      "graffiti_pink")


def _clean_vehicle():
    body = VoxelGrid()
    _add_shell(body)
    _add_cabin(body)
    _add_trim(body)
    grids = {"body": body}
    pivots = {"body": (0.0, 0.0, 0.0)}
    for name, tyre, pivot in build_wheels(body, WHEELS_X, AXLES, WHEEL_RADIUS,
                                          axle_names=("F", "R")):
        grids[name] = tyre
        pivots[name] = pivot
    return grids, pivots


def build() -> list[ModelSpec]:
    grids, pivots = _clean_vehicle()
    return vehicle_variants("car", grids, pivots, WEAR_RULES, _add_worn_detail)
