"""HD Stuffed Armchair: 1 x 1 world cell (0.88 x 0.88 m, seat at 0.495 m). Unpowered.

Back-room vinyl armchair facing -Y with tapered dark-wood legs, moulded wood
apron, bullnose seat cushion with piping, rolled armrests with timber scroll
caps, and a tall tufted backrest crowned by a curved crest rail.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)
SEAT_TOP_Z = 18  # 0.495 m

WEAR_RULES = hd_wear_rules(
    {
        "seat_red": ("grime", "wood_dark"),
        "wood_dark": ("grime",),
        "wood_top": ("grime",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"seat_red"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = -12, 12
ARM_TOP_Z = 25
BACK_TOP_Z = 35


def _add_frame_and_legs(g: VoxelGrid) -> None:
    # Four tapered corner legs (z=0..5) with wider upper tenons
    for x0 in (LEFT + 1, RIGHT - 3):
        for y0 in (FRONT + 1, BACK - 3):
            g.fill_box((x0, y0, 0), (x0 + 1, y0 + 1, 2), "wood_dark")
            g.fill_box((x0, y0, 3), (x0 + 2, y0 + 2, 5), "wood_dark")
    # Moulded timber apron supporting seat & arms (z=6..11)
    g.fill_box((LEFT, FRONT, 6), (RIGHT, BACK, 11), "wood_dark")
    g.recolor_box((LEFT, FRONT, 6), (RIGHT, BACK, 7), "wood_top")


def _add_cushions_and_arms(g: VoxelGrid) -> None:
    # Rolled arms on left & right flanks (width 5, rounded top outer edge)
    for x0 in (LEFT, RIGHT - 4):
        g.fill_box((x0, FRONT, 12), (x0 + 4, BACK - 2, ARM_TOP_Z), "seat_red")
        g.clear_box((x0, FRONT, ARM_TOP_Z), (x0, BACK - 2, ARM_TOP_Z))
        # Front timber arm-stump scroll plates
        g.recolor_box((x0 + 1, FRONT, 12), (x0 + 3, FRONT, 21), "wood_top")

    # Thick plush center seat cushion (z=12..18) with rounded front bullnose
    g.fill_box((LEFT + 5, FRONT, 12), (RIGHT - 5, BACK - 6, SEAT_TOP_Z), "seat_red")
    g.clear_box((LEFT + 5, FRONT, SEAT_TOP_Z), (RIGHT - 5, FRONT, SEAT_TOP_Z))
    g.recolor_box((LEFT + 5, FRONT, SEAT_TOP_Z - 1), (RIGHT - 5, FRONT, SEAT_TOP_Z - 1), "wood_dark")
    g.recolor_box((LEFT + 5, FRONT + 1, SEAT_TOP_Z), (RIGHT - 5, FRONT + 1, SEAT_TOP_Z), "wood_dark")

    # Tall tufted backrest (z=12..35) + wood crest rail + recessed tuft buttons
    g.fill_box((LEFT + 1, BACK - 6, 12), (RIGHT - 1, BACK, BACK_TOP_Z), "seat_red")
    g.recolor_box((LEFT + 1, BACK - 6, BACK_TOP_Z - 1), (RIGHT - 1, BACK, BACK_TOP_Z), "wood_top")
    for x in (-7, -1, 5):
        for z in (23, 29):
            g.recolor_box((x, BACK - 6, z), (x + 1, BACK - 6, z + 1), "wood_dark")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Torn right armrest corner exposing white upholstery stuffing
    g.clear_box((RIGHT - 1, FRONT, 21), (RIGHT, FRONT + 4, 24))
    for y in range(FRONT, FRONT + 5):
        for z in range(21, 25):
            if g.get((RIGHT - 2, y, z)) is not None:
                g.set((RIGHT - 2, y, z), "shoe_white")
    # Cigarette burns on cushion & taped tear across backrest
    g.recolor_box((0, -5, SEAT_TOP_Z), (4, -1, SEAT_TOP_Z), "grime")
    g.recolor_box((-5, BACK - 6, 26), (3, BACK - 6, 27), "tape_grey")
    for step in range(5):
        g.recolor_box((LEFT, -6 + step, 13 + step), (LEFT, -6 + step, 14 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame_and_legs(g)
    _add_cushions_and_arms(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "stuffed_chair",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
