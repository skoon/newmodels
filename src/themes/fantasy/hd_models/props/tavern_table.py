"""HD Tavern Table: 1 x 1 world cell (0.88 x 0.88 m). Unpowered.

Heavy rustic oak table on chamfered timber legs with lower H-stretchers, forged
iron corner brackets, thick breadboard-ended tabletop, and tavern clutter
(dual ale tankards with foam heads, parchment scroll, gold coins, trencher, and dagger).
"""

from themes.fantasy.hd_models.common import fantasy_hd_variants
from hd_models.common import hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "oak_brown": ("dirt", "moss_stain"),
        "timber_light": ("dirt", "moss_stain"),
        "wood_dark": ("dirt", "moss_stain"),
        "forged_iron": ("rust",),
    },
    stain_count=22,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"oak_brown", "timber_light"}),
)

LEFT, RIGHT = -15, 14
FRONT, BACK = -13, 12
TOP_Z = 18


def _add_frame(g: VoxelGrid) -> None:
    # Four sturdy chamfered timber legs (z=0..15) + lower H-stretchers (z=4..5)
    for x0 in (LEFT + 1, RIGHT - 3):
        for y0 in (FRONT + 1, BACK - 3):
            g.fill_box((x0, y0, 0), (x0 + 2, y0 + 2, 15), "wood_dark")
            g.recolor_box((x0, y0, 0), (x0 + 2, y0 + 2, 1), "aged_iron")
    g.fill_box((LEFT + 2, -1, 4), (RIGHT - 2, 0, 5), "wood_dark")
    g.fill_box((LEFT + 2, FRONT + 2, 4), (LEFT + 3, BACK - 2, 5), "wood_dark")
    g.fill_box((RIGHT - 3, FRONT + 2, 4), (RIGHT - 2, BACK - 2, 5), "wood_dark")

    # Apron rails & forged iron corner brackets (z=13..15)
    g.fill_box((LEFT + 2, FRONT + 2, 13), (RIGHT - 2, FRONT + 3, 15), "wood_dark")
    g.fill_box((LEFT + 2, BACK - 3, 13), (RIGHT - 2, BACK - 2, 15), "wood_dark")
    g.fill_box((LEFT + 2, FRONT + 2, 13), (LEFT + 3, BACK - 2, 15), "wood_dark")
    g.fill_box((RIGHT - 3, FRONT + 2, 13), (RIGHT - 2, BACK - 2, 15), "wood_dark")
    for x0 in (LEFT + 1, RIGHT - 3):
        for y0 in (FRONT + 1, BACK - 3):
            g.recolor_box((x0, y0, 12), (x0 + 2, y0 + 2, 15), "forged_iron")

    # Thick bevelled oak tabletop (z=16..18) with breadboard ends & joinery seam
    g.fill_box((LEFT, FRONT, 16), (RIGHT, BACK, TOP_Z), "oak_brown")
    g.recolor_box((LEFT, FRONT, 16), (RIGHT, BACK, 16), "wood_dark")
    g.recolor_box((LEFT, FRONT, TOP_Z), (LEFT + 2, BACK, TOP_Z), "timber_light")
    g.recolor_box((RIGHT - 2, FRONT, TOP_Z), (RIGHT, BACK, TOP_Z), "timber_light")
    g.recolor_box((-1, FRONT + 1, TOP_Z), (0, BACK - 1, TOP_Z), "wood_dark")


def _add_clutter(g: VoxelGrid) -> None:
    # Two iron-bound wooden ale tankards with frothy cream foam heads
    for tx, ty in ((-8.0, -6.0), (5.0, 5.0)):
        fill_cylinder(g, (tx, ty), TOP_Z + 1, TOP_Z + 4, 1.8, "oak_brown", axis="z")
        g.recolor_box((int(tx) - 2, int(ty) - 2, TOP_Z + 1), (int(tx) + 2, int(ty) + 2, TOP_Z + 1), "forged_iron")
        g.recolor_box((int(tx) - 2, int(ty) - 2, TOP_Z + 4), (int(tx) + 2, int(ty) + 2, TOP_Z + 4), "forged_iron")
        fill_cylinder(g, (tx, ty), TOP_Z + 5, TOP_Z + 5, 1.4, "cloth_linen", axis="z")
        # Side mug handle
        g.fill_box((int(tx) + 2, int(ty) - 1, TOP_Z + 2), (int(tx) + 3, int(ty), TOP_Z + 4), "wood_dark")

    # Trencher board & steel dagger on right foreground
    g.fill_box((3, -9, TOP_Z + 1), (11, -2, TOP_Z + 1), "timber_light")
    g.fill_box((5, -7, TOP_Z + 2), (9, -6, TOP_Z + 2), "steel_blade")
    g.fill_box((10, -7, TOP_Z + 2), (11, -6, TOP_Z + 2), "leather_brown")

    # Parchment map scroll & stacked gold coins in rear-left
    g.fill_box((-11, 2, TOP_Z + 1), (-3, 8, TOP_Z + 1), "parchment")
    g.fill_box((-11, 2, TOP_Z + 2), (-10, 8, TOP_Z + 2), "parchment")
    g.fill_box((-2, -4, TOP_Z + 1), (-1, -3, TOP_Z + 2), "gold_coin")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Spilled ale stain, blade gouge on front rim, moss on lower legs, dried blood smear
    g.recolor_box((-5, -3, TOP_Z), (1, 2, TOP_Z), "dirt")
    g.clear_box((-3, FRONT, TOP_Z - 1), (2, FRONT, TOP_Z))
    g.recolor_box((LEFT + 1, FRONT + 1, 0), (LEFT + 3, FRONT + 3, 5), "moss_stain")
    g.recolor_box((RIGHT - 3, FRONT + 1, 12), (RIGHT - 1, FRONT + 3, 15), "rust")
    g.recolor_box((3, -9, TOP_Z + 1), (7, -5, TOP_Z + 1), "blood_dried")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_clutter(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return fantasy_hd_variants(
        "tavern_table",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.85, -1.0, 0.6),
    )
