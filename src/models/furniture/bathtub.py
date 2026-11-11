"""Two-cell clawfoot bathtub, flush with both cell edges and backed onto +Y.

Cast shell standing on four stubby feet, water in the basin, a tiled rim shelf
at the wall side and a wall-mounted faucet arching over the tub.
"""

from dataclasses import replace

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (2, 1)
LEFT, RIGHT = -16, 15
FRONT, BACK = -7, 7
RIM_Z = 13
INNER = ((-13, -5), (12, 5))
WATER_Z = 4
FEET = ((-15, -6), (11, -6), (-15, 3), (11, 3))
WEAR_RULES = wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime", "rust"),
        "chrome": ("rust",),
        "chrome_dark": ("rust",),
    },
    stain_count=16,
    chip_keys=frozenset({"tech_white"}),
)


def _add_feet(g: VoxelGrid) -> None:
    for x0, y0 in FEET:
        g.fill_box((x0, y0, 0), (x0 + 3, y0 + 3, 2), "chrome_dark")


def _add_shell(g: VoxelGrid) -> None:
    g.fill_box((LEFT, FRONT, 3), (RIGHT, BACK, RIM_Z), "tech_white")
    g.clear_box((*INNER[0], WATER_Z), (*INNER[1], RIM_Z))
    g.recolor_box((*INNER[0], 3), (*INNER[1], 3), "tech_grey")
    g.recolor_box((-1, -1, 3), (0, 1, 3), "chrome")
    g.fill_box((*INNER[0], WATER_Z), (*INNER[1], WATER_Z), "vend_glass")
    g.recolor_box((LEFT, 5, RIM_Z), (RIGHT, BACK, RIM_Z), "tech_grey")


def _add_fittings(g: VoxelGrid) -> None:
    g.fill_box((-1, 6, RIM_Z + 1), (0, 6, RIM_Z + 3), "chrome")
    g.fill_box((-1, 3, RIM_Z + 3), (0, 6, RIM_Z + 3), "chrome")
    g.fill_box((-1, 3, RIM_Z + 2), (0, 3, RIM_Z + 2), "chrome")
    for x0 in (-4, 2):
        g.fill_box((x0, 6, RIM_Z + 1), (x0 + 1, 6, RIM_Z + 1), "chrome")
    # folded towel and toiletries on the wall-side shelf
    g.fill_box((-9, 3, RIM_Z + 1), (-5, 6, RIM_Z + 2), "tape_grey")
    g.recolor_box((-9, 5, RIM_Z + 2), (-5, 6, RIM_Z + 2), "tech_grey")
    g.fill_box((5, 6, RIM_Z + 1), (5, 6, RIM_Z + 1), "tech_white")
    g.fill_box((8, 6, RIM_Z + 1), (8, 6, RIM_Z + 2), "seat_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    # scummy waterline all round the basin
    g.recolor_box((*INNER[0], 5), (*INNER[1], 5), "grime")
    for x0, y0 in FEET:
        g.recolor_box((x0, y0, 0), (x0 + 3, y0 + 3, 2), "rust")
    g.recolor_box((4, FRONT, 6), (8, FRONT, 7), "tape_grey")
    for step in range(6):
        g.recolor_box((-12 + step, FRONT, 3 + step), (-12 + step, FRONT, 4 + step),
                      "graffiti_pink")
    g.clear_box((10, -2, RIM_Z), (11, -2, RIM_Z))


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_feet(g)
    _add_shell(g)
    _add_fittings(g)
    return g


def build() -> list[ModelSpec]:
    # raised camera so the rim does not hide the basin
    specs = furniture_variants("bathtub", _clean_grid(), WEAR_RULES, _add_worn_detail)
    return [replace(spec, preview_dir=(0.8, -1.1, 1.1)) for spec in specs]
