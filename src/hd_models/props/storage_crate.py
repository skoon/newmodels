"""HD Cargo Storage Crate: 1 x 1 world cell (0.88 x 0.88 m, ~0.77 m tall). Unpowered.

Freestanding planked shipping container resting on 3 pallet skids with open
forklift slots, recessed plank seams, diagonal structural battens, riveted steel
corner brackets, side grab handles, overhanging battened lid with twin chrome
clasps, and stencilled logistics markings.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "wood_dark": ("grime",),
        "wood_top": ("grime", "wood_dark"),
        "steel_dark": ("rust",),
        "tape_grey": ("grime",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.025,
    chip_keys=frozenset({"wood_dark", "wood_top"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = -14, 13
LID_Z = 25


def _add_pallet_and_box(g: VoxelGrid) -> None:
    # Three parallel forklift pallet skids (z=0..3)
    for x0 in (LEFT + 1, -2, RIGHT - 3):
        g.fill_box((x0, FRONT + 1, 0), (x0 + 2, BACK - 1, 3), "wood_dark")
    # Planked cargo box walls (z=4..24) with inset horizontal seams
    g.fill_box((LEFT + 1, FRONT + 1, 4), (RIGHT - 1, BACK - 1, LID_Z - 1), "wood_dark")
    for z in (6, 11, 16, 21):
        g.recolor_box((LEFT + 1, FRONT + 1, z), (RIGHT - 1, BACK - 1, z), "wood_top")

    # Proud framing rails + diagonal timber braces on front/back/sides
    for z0, z1 in ((4, 6), (22, 24)):
        g.fill_box((LEFT, FRONT, z0), (RIGHT, BACK, z1), "wood_top")
    # Clear center interiors at rails? hollow_grid handles volume cleanly; add steel corner brackets
    for x0 in (LEFT, RIGHT - 3):
        for y0 in (FRONT, BACK - 3):
            g.fill_box((x0, y0, 4), (x0 + 3, y0 + 3, 24), "steel_dark")
            for bz in (6, 14, 22):
                g.set((x0 + (0 if x0 < 0 else 3), y0 + (0 if y0 < 0 else 3), bz), "chrome")

    # Recessed diagonal cross-battens on front (-Y) & side faces
    for step in range(13):
        g.fill_box((-6 + step, FRONT, 8 + step), (-5 + step, FRONT, 9 + step), "wood_top")


def _add_lid_and_marks(g: VoxelGrid) -> None:
    # Heavy overhanging battened lid (z=25..27) + corner clips
    g.fill_box((LEFT, FRONT, LID_Z), (RIGHT, BACK, LID_Z + 1), "wood_top")
    for x0 in (-10, 6):
        g.fill_box((x0, FRONT, LID_Z + 2), (x0 + 3, BACK, LID_Z + 2), "steel_dark")
    # Front twin chrome latches + recessed side grab handles
    for lx in (-8, 6):
        g.fill_box((lx, FRONT - 1, 21), (lx + 1, FRONT - 1, 25), "chrome")
    for sx in (LEFT, RIGHT):
        g.fill_box((sx, -3, 14), (sx, 2, 15), "chrome")
    # Shipping stencil + hazard tape + red seal
    g.recolor_box((-9, FRONT + 1, 15), (-3, FRONT + 1, 19), "tech_white")
    g.recolor_box((-8, FRONT + 1, 17), (-4, FRONT + 1, 17), "wood_dark")
    g.recolor_box((3, FRONT + 1, 9), (8, FRONT + 1, 12), "tape_grey")
    g.recolor_box((4, FRONT + 1, 10), (7, FRONT + 1, 11), "cap_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Knocked-out plank section revealing dark interior
    g.clear_box((-3, FRONT + 1, 11), (3, FRONT + 1, 13))
    g.recolor_box((-3, FRONT + 2, 11), (3, FRONT + 2, 13), "rack_black")
    g.recolor_box((LEFT, FRONT, 4), (RIGHT, BACK, 6), "rust")
    g.recolor_box((-6, FRONT, LID_Z), (5, -8, LID_Z + 1), "tape_grey")
    for step in range(7):
        g.recolor_box((RIGHT, -7 + step, 8 + step), (RIGHT, -6 + step, 10 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_pallet_and_box(g)
    _add_lid_and_marks(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "storage_crate",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.85, -1.0, 0.55),
    )
