"""HD Clawfoot Bathtub: 2 x 1 world cells (1.76 x 0.88 m), wall-backed on +Y (y=15).

Edge-to-edge chaining cast tub (x=-32..31) on 4 sculpted chrome-dark claw feet,
sloped internal backrest, recessed water surface with chrome floor drain &
overflow plate, wall-mounted arched tub filler faucet with twin cross-taps, and
folded towels & toiletries along the tiled back ledge. Unpowered.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime", "rust"),
        "chrome": ("rust",),
        "chrome_dark": ("rust",),
    },
    stain_count=34,
    stain_radius=(2, 4),
    chip_chance=0.02,
    chip_keys=frozenset({"tech_white"}),
)

LEFT, RIGHT = -32, 31
FRONT, BACK = -14, 15
RIM_Z = 25
WATER_Z = 11
FEET_XY = ((-30, -12), (24, -12), (-30, 8), (24, 8))
PREVIEW_DIR = (0.8, -1.1, 1.1)


def _add_feet_and_shell(g: VoxelGrid) -> None:
    # Four sculpted claw feet (z=0..5)
    for x0, y0 in FEET_XY:
        g.fill_box((x0, y0, 0), (x0 + 5, y0 + 4, 2), "chrome_dark")
        g.fill_box((x0 + 1, y0 + 1, 3), (x0 + 4, y0 + 3, 5), "chrome_dark")

    # Roll-top cast tub shell (x=-32..31 flush to edges from z=9..25; wall edge y=15)
    g.fill_box((LEFT + 1, FRONT + 1, 6), (RIGHT - 1, BACK - 1, 8), "tech_white")
    g.fill_box((LEFT, FRONT, 9), (RIGHT, BACK, RIM_Z), "tech_white")
    # Deeply hollowed basin + sloped left reclining backrest + water pool
    g.clear_box((-26, -10, WATER_Z), (25, 9, RIM_Z))
    fill_ramp(g, (-26, -10, WATER_Z), (-18, 9, RIM_Z - 4), "x", "tech_white", ascending=False)
    g.recolor_box((-18, -10, 10), (25, 9, 10), "tech_grey")
    g.fill_box((-21, -10, WATER_Z), (25, 9, WATER_Z + 1), "vend_glass")
    # Chrome floor drain & overflow plate (on water-top/wall above water line)
    g.fill_box((19, -2, WATER_Z + 1), (22, 1, WATER_Z + 1), "chrome")
    g.fill_box((25, -2, 19), (25, 1, 21), "chrome")
    # Tiled back wall ledge flush at y=15
    g.recolor_box((LEFT, 10, RIM_Z), (RIGHT, BACK, RIM_Z), "tech_grey")


def _add_fittings_and_ledge(g: VoxelGrid) -> None:
    # Wall-mounted arched chrome tub filler & hot/cold cross taps
    g.fill_box((-2, 12, RIM_Z + 1), (1, 14, RIM_Z + 7), "chrome")
    g.fill_box((-2, 6, RIM_Z + 6), (1, 13, RIM_Z + 7), "chrome")
    g.fill_box((-2, 6, RIM_Z + 4), (1, 7, RIM_Z + 5), "chrome")
    for tx, key in ((-8, "cap_red"), (7, "vend_body")):
        g.fill_box((tx, 12, RIM_Z + 1), (tx + 1, 13, RIM_Z + 2), "chrome")
        g.set((tx, 12, RIM_Z + 3), key)

    # Folded bath towel stack & toiletries along the back ledge
    g.fill_box((-20, 10, RIM_Z + 1), (-11, 14, RIM_Z + 3), "tape_grey")
    g.recolor_box((-20, 11, RIM_Z + 4), (-11, 14, RIM_Z + 4), "tech_grey")
    g.fill_box((12, 11, RIM_Z + 1), (13, 13, RIM_Z + 5), "tech_white")
    g.fill_box((16, 11, RIM_Z + 1), (18, 13, RIM_Z + 4), "seat_red")
    g.fill_box((21, 12, RIM_Z + 1), (22, 13, RIM_Z + 3), "shirt_orange")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Scummy bathtub ring at waterline, rusted claw feet, taped front crack & tag
    g.recolor_box((-24, -10, WATER_Z + 2), (25, 9, WATER_Z + 3), "grime")
    for x0, y0 in FEET_XY:
        g.recolor_box((x0, y0, 0), (x0 + 5, y0 + 4, 5), "rust")
    g.recolor_box((6, FRONT, 11), (16, FRONT, 15), "tape_grey")
    g.clear_box((19, -12, RIM_Z), (23, -11, RIM_Z))
    for step in range(9):
        g.recolor_box((-22 + step, FRONT, 10 + (step % 5)), (-21 + step, FRONT, 11 + (step % 5)), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_feet_and_shell(g)
    _add_fittings_and_ledge(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "bathtub",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=PREVIEW_DIR,
    )
