"""HD Sofa: 2 x 1 world cells (1.76 x 0.88 m, seat at 0.495 m), wall-backed on +Y (y=15).

Edge-to-edge chaining (x=-32..31) vinyl couch with tapered hardwood feet,
lower wood plinth rail, triple tufted seat cushions, bevelled rolled arms,
dark-wood crest rail flush to y=15, and a corner throw pillow. Unpowered.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)
SEAT_TOP_Z = 18  # 0.495 m, matches stuffed_chair

WEAR_RULES = hd_wear_rules(
    {
        "seat_red": ("grime", "wood_dark"),
        "wood_dark": ("grime", "wood_top"),
        "tech_white": ("grime",),
    },
    stain_count=38,
    stain_radius=(2, 4),
    chip_chance=0.02,
    chip_keys=frozenset({"seat_red"}),
)

LEFT, RIGHT = -32, 31
FRONT, BACK = -12, 15
BACK_TOP_Z = 34


def _add_frame_and_legs(g: VoxelGrid) -> None:
    # Five tapered timber legs (corners + center support)
    for x0 in (-28, -2, 24):
        for y0 in (-10, 11):
            g.fill_box((x0, y0, 0), (x0 + 2, y0 + 2, 2), "wood_dark")
            g.fill_box((x0, y0, 3), (x0 + 3, y0 + 3, 5), "wood_dark")
    # Chaining lower wood frame & top plinth bead (x=-32..31)
    g.fill_box((LEFT, FRONT, 6), (RIGHT, BACK, 10), "wood_dark")
    g.recolor_box((LEFT, FRONT, 6), (RIGHT, FRONT, 7), "wood_top")


def _add_upholstery(g: VoxelGrid) -> None:
    # Left & right bevelled rolled armrests (x=-32..-26, x=25..31)
    for x0 in (LEFT, RIGHT - 6):
        g.fill_box((x0, FRONT, 11), (x0 + 6, BACK, 25), "seat_red")
        g.clear_box((x0, FRONT, 25), (x0 + 1, BACK, 25))
        g.recolor_box((x0 + 2, FRONT, 11), (x0 + 4, FRONT, 21), "wood_top")

    # Triple bullnose seat cushions (z=11..18) divided by recessed seams
    g.fill_box((-25, FRONT, 11), (24, 6, SEAT_TOP_Z), "seat_red")
    g.clear_box((-25, FRONT, SEAT_TOP_Z), (24, FRONT, SEAT_TOP_Z))
    g.recolor_box((-25, FRONT, SEAT_TOP_Z - 1), (24, FRONT, SEAT_TOP_Z - 1), "wood_dark")
    for seam_x in (-9, 8):
        g.recolor_box((seam_x, FRONT + 1, SEAT_TOP_Z), (seam_x, 6, SEAT_TOP_Z), "wood_dark")

    # Tufted full-width backrest flush on y=15 + dark-wood crest rail
    g.fill_box((LEFT, 7, 11), (RIGHT, BACK, BACK_TOP_Z - 2), "seat_red")
    g.fill_box((LEFT, 7, BACK_TOP_Z - 1), (RIGHT, BACK, BACK_TOP_Z), "wood_dark")
    g.recolor_box((LEFT, 7, BACK_TOP_Z), (RIGHT, BACK, BACK_TOP_Z), "wood_top")
    for bx in (-21, -13, -4, 3, 12, 20):
        for bz in (22, 28):
            g.recolor_box((bx, 7, bz), (bx + 1, 7, bz + 1), "wood_dark")

    # Soft angled throw pillow leaning against backrest/arm with edge piping
    fill_ramp(g, (16, -3, 19), (24, 6, 28), "y", "tech_white", ascending=True)
    g.fill_box((16, 4, 25), (24, 6, 28), "tech_white")
    g.clear_box((16, 4, 28), (16, 6, 28))
    g.clear_box((24, 4, 28), (24, 6, 28))
    # Crisp perimeter piping seam only (not a solid grey top lid)
    g.recolor_box((16, -2, 19), (16, 6, 24), "tech_grey")
    g.recolor_box((17, 5, 28), (23, 5, 28), "tech_grey")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Split seam torn open at left armrest revealing foam stuffing
    g.clear_box((-31, FRONT + 1, 19), (-28, FRONT + 5, 24))
    for y in range(FRONT + 1, FRONT + 6):
        for z in range(19, 24):
            if g.get((-27, y, z)) is not None:
                g.set((-27, y, z), "shoe_white")
    # Duct tape patch across right-center cushion, stains & spray tag on lower rail
    g.recolor_box((3, FRONT + 1, SEAT_TOP_Z), (12, 1, SEAT_TOP_Z), "tape_grey")
    g.recolor_box((-16, -8, SEAT_TOP_Z), (-11, -3, SEAT_TOP_Z), "grime")
    g.recolor_box((18, 0, 21), (22, 5, 25), "grime")
    g.recolor_box((-26, FRONT, 0), (-18, FRONT + 3, 3), "rust")
    for step in range(9):
        g.recolor_box((12 + step, FRONT, 6 + (step % 4)), (13 + step, FRONT, 7 + (step % 4)), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame_and_legs(g)
    _add_upholstery(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "sofa",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
