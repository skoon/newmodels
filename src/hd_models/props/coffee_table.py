"""HD Coffee Table: 1 x 1 world cell (0.88 x 0.88 m). Unpowered, freestanding.

Steel tubular legs with chrome foot glides, lower slatted wood magazine shelf
with folded periodicals, bevelled hardwood tabletop with steel corner apron,
and tabletop clutter (open datapad/magazine, ceramic coffee mug, liquor bottle,
and chrome ashtray).
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "wood_top": ("grime", "wood_dark"),
        "wood_dark": ("grime",),
        "steel_dark": ("rust",),
        "chrome": ("grime",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"wood_top"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = -14, 13
TOP_Z = 21


def _add_frame_and_shelf(g: VoxelGrid) -> None:
    # Four steel legs (3x3 with chrome feet & lower shelf brackets)
    for x0 in (LEFT + 1, RIGHT - 3):
        for y0 in (FRONT + 1, BACK - 3):
            g.fill_box((x0, y0, 0), (x0 + 2, y0 + 2, 1), "chrome")
            g.fill_box((x0, y0, 2), (x0 + 2, y0 + 2, 18), "steel_dark")

    # Lower slatted magazine shelf (z=8..9) + cross-stringers + stacked zines
    for x0 in (LEFT + 1, RIGHT - 3):
        g.fill_box((x0, FRONT + 2, 8), (x0 + 2, BACK - 2, 9), "steel_dark")
    for y0 in (-10, -5, 0, 5):
        g.fill_box((LEFT + 2, y0, 8), (RIGHT - 2, y0 + 3, 9), "wood_dark")
    g.fill_box((-7, -6, 10), (1, 2, 11), "tape_grey")
    g.recolor_box((-6, -5, 11), (0, 1, 11), "cap_red")

    # Thick bevelled tabletop (z=19..21) + steel apron rail
    g.fill_box((LEFT, FRONT, 19), (RIGHT, BACK, 20), "steel_dark")
    g.fill_box((LEFT, FRONT, TOP_Z), (RIGHT, BACK, TOP_Z), "wood_top")
    g.recolor_box((LEFT + 1, FRONT + 1, 20), (RIGHT - 1, BACK - 1, 20), "wood_top")


def _add_clutter(g: VoxelGrid) -> None:
    # Open magazine / manual on front-center
    g.fill_box((-4, -9, TOP_Z + 1), (4, -1, TOP_Z + 1), "tape_grey")
    g.recolor_box((-3, -8, TOP_Z + 1), (0, -2, TOP_Z + 1), "tech_white")
    g.recolor_box((1, -8, TOP_Z + 1), (3, -2, TOP_Z + 1), "tech_white")

    # Cylindrical coffee mug on left
    fill_cylinder(g, (-8.5, -8.5), TOP_Z + 1, TOP_Z + 4, 1.5, "tech_white", axis="z")
    g.recolor_box((-9, -9, TOP_Z + 4), (-8, -8, TOP_Z + 4), "wood_dark")

    # Glass liquor bottle with cap & red label on right
    fill_cylinder(g, (8.0, -9.0), TOP_Z + 1, TOP_Z + 4, 1.5, "vend_glass", axis="z")
    g.recolor_box((7, -10, TOP_Z + 2), (9, -10, TOP_Z + 3), "cap_red")
    g.fill_box((8, -9, TOP_Z + 5), (8, -9, TOP_Z + 6), "chrome")

    # Chrome ashtray near back-left corner
    g.fill_box((-11, 5, TOP_Z + 1), (-7, 9, TOP_Z + 1), "chrome")
    g.recolor_box((-10, 6, TOP_Z + 1), (-8, 8, TOP_Z + 1), "grime")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Coffee rings, taped corner split, rusted front leg & pink tag on apron
    g.recolor_box((-6, 2, TOP_Z), (-1, 7, TOP_Z), "grime")
    g.recolor_box((5, FRONT, TOP_Z - 1), (11, FRONT, TOP_Z), "tape_grey")
    g.recolor_box((LEFT + 1, FRONT + 1, 0), (LEFT + 3, FRONT + 3, 12), "rust")
    g.clear_box((4, 5, 8), (8, 8, 9))
    for step in range(6):
        g.recolor_box((-11 + step, FRONT, 19 + (step % 2)), (-10 + step, FRONT, 20), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame_and_shelf(g)
    _add_clutter(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "coffee_table",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.85, -1.0, 0.6),
    )
