"""HD Bathroom Sink & Wall Mirror: 1 x 1 world cell, wall-backed on +Y (y=15). Unpowered.

Wall-hung ceramic washbasin carried on steel brackets with a front chrome hand
towel bar, continuous floor-to-basin waste standpipe & P-trap plumbing, arched
gooseneck chrome faucet with cross taps & soap pump, splashback wall plate, and
framed wall mirror with vanity ledge.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime", "rust"),
        "pipe_steel": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"tech_white"}),
)

LEFT, RIGHT = -11, 10
FRONT, BACK = -11, 15
BASIN_TOP_Z = 30  # 0.825 m rim height


def _add_basin_and_brackets(g: VoxelGrid) -> None:
    # Sculpted overhanging ceramic basin (z=24..30)
    g.fill_box((LEFT, FRONT, 24), (RIGHT, 12, BASIN_TOP_Z), "tech_white")
    for x in (LEFT, RIGHT):
        g.clear_box((x, FRONT, 24), (x, FRONT + 1, BASIN_TOP_Z))
    # Deep hollow bowl + sloped inner drain & chrome strainer
    g.clear_box((LEFT + 3, FRONT + 3, 27), (RIGHT - 3, 7, BASIN_TOP_Z))
    g.recolor_box((LEFT + 3, FRONT + 3, 26), (RIGHT - 3, 7, 26), "tech_grey")
    g.recolor_box((-2, -3, 26), (1, 0, 26), "chrome")

    # Twin steel wall brackets + front chrome towel rail (y=-9)
    for x0 in (LEFT + 1, RIGHT - 3):
        g.fill_box((x0, -7, 19), (x0 + 2, BACK, 23), "steel_dark")
        g.fill_box((x0 + 1, -9, 20), (x0 + 1, -8, 21), "chrome")
    g.fill_box((LEFT + 2, -9, 20), (RIGHT - 2, -9, 21), "chrome")


def _add_plumbing_and_fittings(g: VoxelGrid) -> None:
    # Continuous floor flange, vertical waste riser & P-trap wall branch
    g.fill_box((-3, -4, 0), (2, 0, 1), "steel_dark")
    g.fill_box((-1, -3, 2), (0, -2, 23), "pipe_steel")
    g.fill_box((-2, -4, 13), (1, -1, 15), "chrome")
    g.fill_box((-1, -2, 13), (0, BACK, 15), "pipe_steel")

    # Arched chrome gooseneck faucet + hot/cold cross-taps + soap bottle
    g.fill_box((-1, 9, BASIN_TOP_Z + 1), (0, 11, BASIN_TOP_Z + 8), "chrome")
    g.fill_box((-1, -1, BASIN_TOP_Z + 8), (0, 10, BASIN_TOP_Z + 9), "chrome")
    g.fill_box((-1, -1, BASIN_TOP_Z + 5), (0, 0, BASIN_TOP_Z + 7), "chrome")
    for hx, cap in ((-6, "cap_red"), (5, "vend_body")):
        g.fill_box((hx, 9, BASIN_TOP_Z + 1), (hx + 1, 10, BASIN_TOP_Z + 3), "chrome")
        g.set((hx, 9, BASIN_TOP_Z + 4), cap)
    g.fill_box((-9, 9, BASIN_TOP_Z + 1), (-8, 11, BASIN_TOP_Z + 4), "tech_white")
    g.set((-9, 10, BASIN_TOP_Z + 5), "chrome")


def _add_splashback_and_mirror(g: VoxelGrid) -> None:
    # Seamless porcelain splashback connecting basin up to framed mirror (hi_y == 15)
    g.fill_box((LEFT, 13, 24), (RIGHT, BACK, 39), "tech_white")
    g.fill_box((LEFT + 1, 11, 38), (RIGHT - 1, 13, 39), "chrome")
    # Cup on vanity ledge
    g.fill_box((6, 11, 40), (8, 13, 43), "tech_white")
    g.recolor_box((6, 11, 43), (8, 13, 43), "cap_red")

    # Framed wall mirror (z=40..59) with specular glint streaks
    g.fill_box((LEFT, 13, 40), (RIGHT, BACK, 59), "steel_dark")
    g.recolor_box((LEFT + 2, 13, 42), (RIGHT - 2, 13, 57), "chrome")
    for step in range(5):
        g.set((-5 + step, 13, 48 + step), "tech_white")
        g.set((1 + step, 13, 46 + step), "tech_white")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Limescale ring in bowl, rusted drain & pipe, taped front crack & pink tag
    g.recolor_box((LEFT + 4, FRONT + 4, 26), (RIGHT - 4, 5, 26), "grime")
    g.recolor_box((-2, -3, 26), (1, 0, 26), "rust")
    g.recolor_box((-1, -3, 2), (0, -2, 12), "rust")
    g.recolor_box((-8, FRONT, 26), (-1, FRONT, 29), "tape_grey")
    g.clear_box((4, FRONT, BASIN_TOP_Z), (7, FRONT, BASIN_TOP_Z))
    for step in range(7):
        g.recolor_box((1 + step, FRONT, 25 + (step % 4)), (2 + step, FRONT, 25 + (step % 4)), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_basin_and_brackets(g)
    _add_plumbing_and_fittings(g)
    _add_splashback_and_mirror(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "sink",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
