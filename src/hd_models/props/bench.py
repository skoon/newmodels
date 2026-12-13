"""HD Transit Bench: 2 x 1 world cells (1.76 x 0.88 m), wall-backed on +Y (y=15). Unpowered.

Edge-to-edge chaining design (x=-32..31) with 3 cast-steel leg frames, flanged
anchor feet with chrome bolts, scrolled end armrests, 4 slatted hardwood seat
planks with chrome carriage bolts, and a 3-plank slatted backrest flush on y=15.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)
SEAT_TOP_Z = 16  # 0.44 m

WEAR_RULES = hd_wear_rules(
    {
        "wood_top": ("grime", "wood_dark"),
        "wood_dark": ("grime",),
        "steel_dark": ("rust",),
        "pipe_steel": ("rust",),
    },
    stain_count=32,
    stain_radius=(2, 4),
    chip_chance=0.02,
    chip_keys=frozenset({"wood_top"}),
)

LEFT, RIGHT = -32, 31
FRONT, BACK = -8, 15
LEG_X0S = (-29, -2, 26)
SEAT_SLAT_Y0S = (-8, -2, 4)


def _add_frame(g: VoxelGrid) -> None:
    # Three cast-iron / steel frames + lower stretcher bar
    for x0 in LEG_X0S:
        # Anchored front & rear feet on z=0..1 + bolts
        g.fill_box((x0 - 1, FRONT, 0), (x0 + 3, FRONT + 3, 1), "steel_dark")
        g.fill_box((x0 - 1, BACK - 3, 0), (x0 + 3, BACK, 1), "steel_dark")
        g.set((x0 - 1, FRONT, 1), "chrome")
        g.set((x0 + 3, BACK, 1), "chrome")
        # Front & rear leg uprights + seat cradle rail
        g.fill_box((x0, FRONT + 1, 2), (x0 + 2, FRONT + 2, 14), "steel_dark")
        g.fill_box((x0, BACK - 2, 2), (x0 + 2, BACK - 1, 14), "steel_dark")
        g.fill_box((x0, FRONT, 12), (x0 + 2, BACK, 14), "steel_dark")
        # Backrest support stanchions extending flush to y=15
        g.fill_box((x0, BACK - 3, 15), (x0 + 2, BACK, 33), "steel_dark")

    # Full-width tubular steel front & rear tie bars
    g.fill_box((LEFT, FRONT + 1, 6), (RIGHT, FRONT + 1, 7), "pipe_steel")
    g.fill_box((LEFT, BACK - 1, 13), (RIGHT, BACK - 1, 14), "steel_dark")

    # Left & right curved end armrests inset slightly from chaining cell edges
    for ax in (-29, 26):
        g.fill_box((ax, FRONT + 1, 17), (ax + 2, FRONT + 2, 21), "steel_dark")
        g.fill_box((ax, FRONT + 1, 21), (ax + 2, BACK - 2, 22), "steel_dark")
        g.fill_box((ax - 1, FRONT, 23), (ax + 3, BACK - 3, 24), "wood_dark")


def _add_slats(g: VoxelGrid) -> None:
    # Three edge-to-edge slatted hardwood seat planks (z=15..16)
    for y0 in SEAT_SLAT_Y0S:
        g.fill_box((LEFT, y0, SEAT_TOP_Z - 1), (RIGHT, y0 + 4, SEAT_TOP_Z), "wood_top")
        for bx in LEG_X0S:
            g.set((bx + 1, y0 + 2, SEAT_TOP_Z), "chrome")

    # Three edge-to-edge slatted backrest planks stepping to flush wall edge y=15
    for z0 in (19, 24, 29):
        g.fill_box((LEFT, BACK - 3, z0), (RIGHT, BACK, z0 + 3), "wood_top")
        g.recolor_box((LEFT, BACK - 3, z0), (RIGHT, BACK, z0), "wood_dark")
        for bx in LEG_X0S:
            g.set((bx + 1, BACK - 3, z0 + 2), "chrome")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Chipped front seat plank + duct tape over split mid plank + spray tag on backrest
    g.clear_box((4, FRONT, SEAT_TOP_Z - 1), (10, FRONT + 1, SEAT_TOP_Z))
    g.recolor_box((-14, -2, SEAT_TOP_Z), (-6, 2, SEAT_TOP_Z), "tape_grey")
    g.recolor_box((16, 4, SEAT_TOP_Z), (21, 7, SEAT_TOP_Z), "grime")
    for step in range(9):
        g.recolor_box((-18 + step, BACK - 3, 22 + step), (-17 + step, BACK - 3, 23 + step), "graffiti_pink")
    g.recolor_box((-30, FRONT, 0), (-26, FRONT + 3, 5), "rust")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_slats(g)
    return g


def build() -> list[ModelSpec]:
    return hd_variants(
        "bench",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
