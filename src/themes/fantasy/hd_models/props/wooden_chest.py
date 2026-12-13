"""HD Wooden Chest: 1 x 1 world cell (0.88 x 0.88 m). Unpowered.

Iron-bound oak treasure chest with forged corner feet, arched barrel-vaulted
plank lid, riveted iron strapping bands, swinging side carrying rings, and a
brass escutcheon lockplate.
"""

from themes.fantasy.hd_models.common import fantasy_hd_variants
from hd_models.common import hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "oak_brown": ("dirt", "moss_stain"),
        "timber_light": ("dirt", "moss_stain"),
        "forged_iron": ("rust",),
        "aged_iron": ("rust",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"oak_brown", "timber_light"}),
)

LEFT, RIGHT = -13, 12
FRONT, BACK = -9, 8


def _add_chest_body(g: VoxelGrid) -> None:
    # Four iron corner feet (z=0..1) + chamfered oak lower body (z=2..13)
    for x0 in (LEFT, RIGHT - 3):
        for y0 in (FRONT, BACK - 3):
            g.fill_box((x0, y0, 0), (x0 + 3, y0 + 3, 1), "aged_iron")
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, 13), "oak_brown")
    for z in (5, 9, 13):
        g.recolor_box((LEFT, FRONT, z), (RIGHT, BACK, z), "wood_dark")

    # Stepped arched barrel-vaulted lid (z=14..19)
    g.fill_box((LEFT, FRONT, 14), (RIGHT, BACK, 15), "oak_brown")
    g.fill_box((LEFT, FRONT + 1, 16), (RIGHT, BACK - 1, 17), "timber_light")
    g.fill_box((LEFT, FRONT + 3, 18), (RIGHT, BACK - 3, 19), "oak_brown")
    g.recolor_box((LEFT + 2, FRONT + 3, 19), (RIGHT - 2, BACK - 3, 19), "timber_light")


def _add_ironwork_and_lock(g: VoxelGrid) -> None:
    # Forged iron strapping ribs & outer edge corner bindings with steel rivets
    for band_x0, band_x1 in ((LEFT, LEFT + 1), (-6, -5), (4, 5), (RIGHT - 1, RIGHT)):
        g.recolor_box((band_x0, FRONT, 2), (band_x1, BACK, 19), "forged_iron")
        for rz in (4, 11, 15):
            g.set((band_x0, FRONT, rz), "steel_blade")
            g.set((band_x1, BACK, rz), "steel_blade")
    g.recolor_box((LEFT, FRONT, 2), (RIGHT, BACK, 2), "aged_iron")

    # Carrying iron drop-rings mounted on left & right staples
    for sx, bracket_x in ((LEFT - 1, LEFT), (RIGHT + 1, RIGHT)):
        g.fill_box((bracket_x, -2, 8), (bracket_x, 1, 11), "forged_iron")
        g.fill_box((sx, -2, 6), (sx, 1, 10), "aged_iron")
        g.clear_box((sx, -1, 7), (sx, 0, 9))

    # Front brass lockplate, keyhole & clasp hasp bridging lid seam
    g.fill_box((-3, FRONT - 1, 9), (2, FRONT - 1, 14), "aged_brass")
    g.recolor_box((-2, FRONT - 1, 13), (1, FRONT - 1, 14), "gold_coin")
    g.recolor_box((-1, FRONT - 1, 10), (0, FRONT - 1, 11), "aged_iron")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Cracked upper lid plank, rusted iron bands, muddy mossy corners
    g.clear_box((-3, FRONT + 3, 19), (2, FRONT + 5, 19))
    g.recolor_box((LEFT, FRONT, 0), (LEFT + 3, FRONT + 3, 5), "rust")
    g.recolor_box((RIGHT - 2, FRONT, 2), (RIGHT, BACK, 6), "moss_stain")
    g.recolor_box((-4, FRONT, 3), (3, FRONT, 7), "dirt")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_chest_body(g)
    _add_ironwork_and_lock(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return fantasy_hd_variants(
        "wooden_chest",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
