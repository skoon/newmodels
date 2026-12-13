"""HD Staff Locker: 1 x 1 world cell (0.88 x 0.88 m, ~1.79 m tall). Unpowered.

Wall-backed on +Y (y=15). Twin vented steel doors with center mullion frame,
deep 1-voxel recessed louver slots, nameplate holders, projecting chrome bar
handles & padlock hasps, and a sloped dust-cap roof.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "post_grey": ("grime", "rust"),
        "steel_dark": ("rust",),
        "steel": ("rust", "grime"),
        "chrome": ("grime",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.025,
    chip_keys=frozenset({"post_grey", "steel"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = 0, 15
TOP_Z = 61


def _add_cabinet(g: VoxelGrid) -> None:
    # Recessed toe-kick plinth (z=0..4) + main carcass (z=5..61)
    g.fill_box((LEFT, FRONT + 2, 0), (RIGHT, BACK, 4), "steel_dark")
    g.fill_box((LEFT, FRONT, 5), (RIGHT, BACK, TOP_Z), "post_grey")
    # Sloped anti-dust top cap (z=62..64)
    fill_ramp(g, (LEFT, FRONT, TOP_Z + 1), (RIGHT, BACK, TOP_Z + 3), "y", "steel_dark", ascending=True)
    # Recessed twin door panels framed by steel_dark carcass + bezel mullion
    g.recolor_box((LEFT + 1, FRONT, 6), (-2, FRONT, TOP_Z - 1), "steel")
    g.recolor_box((1, FRONT, 6), (RIGHT - 1, FRONT, TOP_Z - 1), "steel")
    g.recolor_box((LEFT, FRONT, 5), (RIGHT, FRONT, 5), "steel_dark")
    g.recolor_box((LEFT, FRONT, TOP_Z), (RIGHT, FRONT, TOP_Z), "steel_dark")
    g.recolor_box((-1, FRONT, 6), (0, FRONT, TOP_Z - 1), "bezel")


def _add_vents_and_hardware(g: VoxelGrid) -> None:
    # Upper & lower carved louver slots per door
    for door_x0, door_x1 in ((LEFT + 3, -4), (3, RIGHT - 3)):
        for z in (51, 53, 55, 11, 13, 15):
            g.clear_box((door_x0, FRONT, z), (door_x1, FRONT, z))
            g.recolor_box((door_x0, FRONT + 1, z), (door_x1, FRONT + 1, z), "rack_black")
        # Card nameplate frames + white index slips
        g.recolor_box((door_x0 + 1, FRONT, 44), (door_x1 - 1, FRONT, 47), "chrome")
        g.recolor_box((door_x0 + 2, FRONT, 45), (door_x1 - 2, FRONT, 46), "tech_white")

    # Projecting chrome handles + recessed key locks & top hinges
    for hx in (-3, 2):
        g.fill_box((hx, FRONT - 1, 29), (hx, FRONT - 1, 37), "chrome")
        g.recolor_box((hx, FRONT, 30), (hx, FRONT, 30), "bezel")
        g.recolor_box((hx, FRONT, 36), (hx, FRONT, 36), "bezel")
    for hinge_x in (LEFT + 1, RIGHT - 1):
        for hz in (12, 33, 54):
            g.recolor_box((hinge_x, FRONT, hz), (hinge_x, FRONT, hz + 1), "chrome")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Rust creeping along bottom seam + kicked-in dent on lower right door
    g.recolor_box((LEFT, FRONT + 2, 0), (RIGHT, FRONT + 3, 3), "rust")
    g.recolor_box((LEFT + 1, FRONT, 6), (RIGHT - 1, FRONT, 10), "rust")
    g.clear_box((5, FRONT, 18), (9, FRONT, 24))
    g.recolor_box((5, FRONT + 1, 18), (9, FRONT + 1, 24), "steel_dark")
    # Taped over broken latch + pink spray tag on left door
    g.recolor_box((-3, FRONT - 1, 31), (2, FRONT, 35), "tape_grey")
    for step in range(9):
        g.recolor_box((-12 + step, FRONT, 20 + step), (-11 + step, FRONT, 22 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_cabinet(g)
    _add_vents_and_hardware(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "locker",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
