"""Motorcycle: 1 x 3 cells (0.88 x 2.64 m), nose at -Y. Powered.

Two spoked wheels on a steel frame, tank and seat, forks up to the bars, a
headlight and a rear light. Narrow enough to share a cell width.
"""

from models.vehicles.common import HEADLIGHT, TAILLIGHT, TYRE, build_wheels
from models.vehicles.wear import vehicle_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 3)
WHEEL_COUNT = 2
WHEEL_RADIUS = 5
AXLES = (-14, 12)
WHEELS_X = ((-1, 1),)
WEAR_RULES = wear_rules(
    {
        "seat_red": ("grime", "rust"),
        "steel_dark": ("rust",),
        "chrome": ("rust",),
        "boot_black": ("grime",),
    },
    stain_count=12,
    chip_keys=frozenset({"seat_red"}),
)


def _add_frame(g: VoxelGrid) -> None:
    g.fill_box((-2, -8, 5), (1, 6, 11), "steel_dark")  # engine and gearbox
    g.recolor_box((-2, -4, 9), (1, 2, 11), "chrome")  # cylinder heads
    g.fill_box((-3, -3, 12), (2, 6, 16), "seat_red")  # tank
    g.fill_box((-2, 2, 12), (1, 10, 13), "helmet_black")  # seat
    g.fill_box((-2, 7, 10), (1, 11, 12), "seat_red")  # tail fairing
    g.fill_box((-1, -14, 10), (0, -10, 18), "pipe_steel")  # forks
    g.fill_box((-5, -12, 18), (4, -12, 19), "chrome")  # handlebars
    g.fill_box((-4, -12, 18), (-4, -12, 19), "helmet_black")
    g.fill_box((2, -6, 6), (2, 14, 7), "pipe_steel")  # exhaust
    g.recolor_box((2, 12, 6), (2, 14, 7), "rust")
    g.fill_box((-3, 4, 0), (-3, 6, 1), "steel_dark")  # kickstand


def _add_lights(g: VoxelGrid) -> None:
    g.fill_box((-2, -15, 14), (1, -14, 17), HEADLIGHT)
    g.fill_box((-1, 17, 10), (0, 17, 11), TAILLIGHT)
    g.fill_box((-1, 18, 11), (0, 18, 12), "helmet_black")
    g.recolor_box((-2, -10, 12), (1, -9, 13), "chrome")


def _add_mudguards(g: VoxelGrid) -> None:
    g.fill_box((-2, -19, 11), (1, -10, 12), "seat_red")
    g.fill_box((-2, 8, 11), (1, 17, 12), "seat_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-3, -2, 12), (2, 3, 13), "grime")
    g.recolor_box((-2, -8, 5), (1, 4, 7), "rust")
    g.recolor_box((-5, -12, 19), (-4, -12, 19), "tape_grey")
    g.clear_box((2, 2, 6), (2, 5, 7))
    for step in range(4):
        g.recolor_box((-1 + step, 11, 5 + step), (-1 + step, 11, 6 + step),
                      "graffiti_pink")


def _clean_vehicle():
    body = VoxelGrid()
    _add_frame(body)
    _add_lights(body)
    _add_mudguards(body)
    grids = {"body": body}
    pivots = {"body": (0.0, 0.0, 0.0)}
    for name, tyre, pivot in build_wheels(body, WHEELS_X, AXLES, WHEEL_RADIUS, 2,
                                          axle_names=("F", "R")):
        grids[name] = tyre
        pivots[name] = pivot
    return grids, pivots


def build() -> list[ModelSpec]:
    grids, pivots = _clean_vehicle()
    return vehicle_variants("motorcycle", grids, pivots, WEAR_RULES, _add_worn_detail)
