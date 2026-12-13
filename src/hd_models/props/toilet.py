"""HD Toilet: 1 x 1 world cell (0.88 x 0.88 m), wall-backed on +Y (y=15). Unpowered.

Bolted floor flange & contoured porcelain pedestal, deep hollow oval bowl with
recessed water well, contoured seat ring with chrome hinges, wall-flush cistern
tank with dual-flush button & chrome lever, supply riser pipe, and grounded
chrome toilet paper stand beside the bowl.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime",),
        "pipe_steel": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=18,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"tech_white"}),
)

LEFT, RIGHT = -8, 7
FRONT, BACK = -11, 15


def _add_bowl_and_seat(g: VoxelGrid) -> None:
    # Bolted steel floor flange & contoured porcelain pedestal (z=0..8)
    g.fill_box((-5, -7, 0), (4, 6, 2), "steel_dark")
    g.fill_box((-4, -6, 3), (3, 6, 8), "tech_white")

    # Contoured oval porcelain bowl (tapers cleanly up from z=9..12 to rounded rim z=13..17)
    g.fill_box((-6, -9, 9), (5, 6, 12), "tech_white")
    g.fill_box((LEFT, FRONT + 1, 13), (RIGHT, 6, 17), "tech_white")
    g.fill_box((-6, FRONT, 13), (5, FRONT, 17), "tech_white")
    # Chamfer outer front-side corners at mid-bowl for rounded porcelain curves
    for x in (LEFT, RIGHT):
        g.clear_box((x, FRONT + 1, 13), (x, FRONT + 2, 17))
    for x in (LEFT + 1, RIGHT - 1):
        g.clear_box((x, FRONT + 1, 13), (x, FRONT + 1, 17))
    # Hollow bowl basin + raised visible dark water pool
    g.clear_box((-5, FRONT + 2, 14), (4, 2, 17))
    g.recolor_box((-5, FRONT + 2, 13), (4, 2, 13), "vend_glass")

    # Sculpted contoured seat ring (z=18) matching oval bowl + chrome hinges
    g.fill_box((LEFT, FRONT + 1, 18), (RIGHT, 5, 18), "tech_white")
    g.fill_box((-6, FRONT, 18), (5, FRONT, 18), "tech_white")
    for x in (LEFT, RIGHT):
        g.clear_box((x, FRONT + 1, 18), (x, FRONT + 2, 18))
    for x in (LEFT + 1, RIGHT - 1):
        g.clear_box((x, FRONT + 1, 18), (x, FRONT + 1, 18))
    g.clear_box((-5, FRONT + 2, 18), (4, 2, 18))
    g.fill_box((-4, 4, 18), (-3, 5, 19), "chrome")
    g.fill_box((2, 4, 18), (3, 5, 19), "chrome")


def _add_tank_and_fittings(g: VoxelGrid) -> None:
    # Wall-flush cistern tank (y=6..15, z=15..29) + overhanging lid & chrome flush hardware
    g.fill_box((LEFT, 6, 15), (RIGHT, BACK, 27), "tech_white")
    g.fill_box((LEFT - 1, 5, 28), (RIGHT + 1, BACK, 29), "tech_grey")
    g.fill_box((-2, 10, 30), (1, 11, 30), "chrome")
    # Chrome flush lever on left cistern flank
    g.fill_box((LEFT - 1, 7, 25), (LEFT - 1, 9, 25), "chrome")

    # Wall supply riser pipe & chrome shutoff valve (x=9..10, flush to y=15)
    g.fill_box((9, 13, 0), (10, BACK, 20), "pipe_steel")
    g.fill_box((8, 13, 19), (9, 14, 20), "chrome")
    g.fill_box((9, 11, 10), (11, 12, 11), "chrome")

    # Grounded freestanding chrome toilet-paper stand beside front-left of bowl
    fill_cylinder(g, (-14.0, -3.0), 0, 1, 2.0, "chrome_dark", axis="z")
    g.fill_box((-14, -3, 2), (-14, -3, 18), "pipe_steel")
    g.fill_box((-14, -3, 18), (-10, -3, 18), "chrome")
    fill_cylinder(g, (-3.0, 18.0), -13, -10, 1.5, "tech_white", axis="x")
    for rx in (-13, -10):
        g.set((rx, -3, 18), "wood_dark")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Grime waterline, stained plinth, taped tank crack, rusted riser & chipped seat
    g.recolor_box((-5, FRONT + 2, 13), (4, 2, 13), "grime")
    g.recolor_box((-5, -7, 0), (4, 6, 3), "grime")
    g.recolor_box((-5, 6, 21), (2, 6, 23), "tape_grey")
    g.recolor_box((9, 13, 0), (10, BACK, 12), "rust")
    g.clear_box((5, -6, 18), (6, -3, 18))
    for step in range(6):
        g.recolor_box((RIGHT - 1, -6 + step, 13 + (step % 4)), (RIGHT - 1, -6 + step, 14 + (step % 4)), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_bowl_and_seat(g)
    _add_tank_and_fittings(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "toilet",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
