"""Panel van: 2 x 6 cells (1.76 x 5.28 m), nose at -Y. Powered.

Tall cargo box with ribbed sides, a glazed cab, rear doors with a seam and
chrome handles, and a roof vent.
"""

from models.vehicles.common import BUMPER, GLASS, HEADLIGHT, TAILLIGHT, TRIM, build_wheels
from models.vehicles.wear import vehicle_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 6)
WHEEL_COUNT = 4
WHEEL_RADIUS = 4
AXLES = (-32, 30)
WHEELS_X = ((-16, -13), (12, 15))
ROOF_Z = 36
WEAR_RULES = wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "steel_dark": ("rust",),
        "chrome": ("grime",),
        "boot_black": ("grime",),
    },
    stain_count=30,
    chip_keys=frozenset({"tech_white"}),
)


def _add_body(g: VoxelGrid) -> None:
    g.fill_box((-15, -46, 4), (14, 45, ROOF_Z), "tech_white")
    g.clear_box((-14, -44, 7), (13, 43, ROOF_Z - 1))
    g.recolor_box((-15, -46, 4), (14, 45, 6), "steel_dark")
    # ribbed cargo sides
    for y in range(-30, 44, 9):
        for x in (-15, 14):
            g.recolor_box((x, y, 8), (x, y, 34), "tech_grey")
    # roof vent and a light bar over the cab
    g.fill_box((-5, -20, ROOF_Z), (4, -14, ROOF_Z), "tech_grey")


def _add_glazing(g: VoxelGrid) -> None:
    g.recolor_box((-13, -46, 26), (12, -46, 33), GLASS)
    for x in (-15, 14):
        g.recolor_box((x, -44, 26), (x, -32, 33), GLASS)
        g.recolor_box((x, -31, 26), (x, -31, 33), "tech_white")


def _add_doors(g: VoxelGrid) -> None:
    g.recolor_box((-14, 45, 7), (13, 45, 34), "tech_grey")
    g.recolor_box((-1, 45, 7), (0, 45, 34), "bezel")
    for x0 in (-4, 2):
        g.recolor_box((x0, 45, 18), (x0 + 1, 45, 20), TRIM)
    g.recolor_box((-6, 45, 24), (5, 45, 26), "tech_white")  # window in the door


def _add_lights(g: VoxelGrid) -> None:
    for x0, x1 in ((-13, -9), (8, 12)):
        g.fill_box((x0, -47, 14), (x1, -47, 16), HEADLIGHT)
        g.fill_box((x0, 46, 14), (x1, 46, 17), TAILLIGHT)
    g.fill_box((-15, -47, 8), (14, -47, 11), BUMPER)
    g.fill_box((-15, 46, 8), (14, 46, 11), BUMPER)
    g.fill_box((-3, -47, 12), (2, -47, 12), TRIM)


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-15, -28, 7), (-15, 26, 12), "rust")
    g.recolor_box((4, 45, 12), (9, 45, 16), "tape_grey")
    g.recolor_box((-8, 20, ROOF_Z), (-2, 34, ROOF_Z), "grime")
    g.clear_box((-12, -34, 27), (-9, -32, 30))
    for step in range(6):
        g.recolor_box((-12 + step, 45, 8 + step), (-12 + step, 45, 9 + step),
                      "graffiti_pink")


def _clean_vehicle():
    body = VoxelGrid()
    _add_body(body)
    _add_glazing(body)
    _add_doors(body)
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
    return vehicle_variants("van", grids, pivots, WEAR_RULES, _add_worn_detail)
