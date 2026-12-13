"""HD Grand Throne: 1 x 1 world cell (0.88 x 0.88 m, ~1.48 m tall). Powered.

Stepped dungeon-stone royal dais, carved oak throne frame with lion-finial
armrests, plush royal-blue velvet cushion & high backrest tapestry with gold
heraldry, Gothic stone gable crown framing a glowing cyan arcane crest jewel.
"""

from themes.fantasy.hd_models.common import fantasy_hd_variants
from hd_models.common import hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "dungeon_stone": ("moss_stain", "stone_dark"),
        "oak_brown": ("dirt", "moss_stain"),
        "wood_dark": ("dirt",),
        "royal_blue": ("dirt",),
    },
    stain_count=22,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"dungeon_stone", "oak_brown"}),
)

LEFT, RIGHT = -12, 11
FRONT, BACK = -10, 14


def _add_plinth_and_seat(g: VoxelGrid) -> None:
    # Two-tier stepped stone dais (z=0..4)
    g.fill_box((LEFT - 1, FRONT - 1, 0), (RIGHT + 1, BACK, 2), "stone_dark")
    g.fill_box((LEFT, FRONT, 3), (RIGHT, BACK, 4), "dungeon_stone")

    # Carved oak throne lower chassis & armrests (z=5..21)
    g.fill_box((LEFT + 1, FRONT + 1, 5), (RIGHT - 1, BACK - 1, 12), "oak_brown")
    g.recolor_box((LEFT + 3, FRONT + 1, 6), (RIGHT - 3, FRONT + 1, 11), "wood_dark")
    # Plush royal-blue velvet seat cushion with gold front piping (z=12..15)
    g.fill_box((LEFT + 4, FRONT + 2, 12), (RIGHT - 4, 8, 15), "royal_blue")
    g.recolor_box((LEFT + 4, FRONT + 2, 13), (RIGHT - 4, FRONT + 2, 13), "gold_coin")

    # Left & right sculpted armrests tipped with gold finial heads
    for x0 in (LEFT + 1, RIGHT - 3):
        g.fill_box((x0, FRONT + 1, 13), (x0 + 2, BACK - 1, 20), "wood_dark")
        g.fill_box((x0, FRONT + 1, 19), (x0 + 2, FRONT + 4, 21), "gold_coin")


def _add_backrest_and_crest(g: VoxelGrid) -> None:
    # High carved oak backrest with flanking pillars (z=13..43)
    g.fill_box((LEFT + 1, 8, 13), (RIGHT - 1, BACK - 1, 43), "oak_brown")
    for x0 in (LEFT + 1, RIGHT - 3):
        g.recolor_box((x0, 7, 13), (x0 + 2, BACK - 1, 45), "wood_dark")
        g.fill_box((x0, 7, 46), (x0 + 2, 10, 48), "gold_coin")

    # Upholstered royal-blue tapestry inlay + gold heraldic crown emblem
    g.fill_box((LEFT + 4, 7, 16), (RIGHT - 4, 8, 37), "royal_blue")
    g.recolor_box((-2, 7, 25), (1, 7, 32), "gold_coin")
    g.recolor_box((-4, 7, 28), (3, 7, 29), "gold_coin")

    # Carved Gothic stepped stone crown + glowing cyan rune stone crest (z=39..53)
    g.fill_box((LEFT + 2, 9, 39), (RIGHT - 2, BACK, 45), "dungeon_stone")
    g.fill_box((-6, 9, 46), (5, BACK, 49), "dungeon_stone")
    g.fill_box((-3, 9, 50), (2, BACK, 52), "dungeon_stone")
    g.fill_box((-1, 10, 53), (0, BACK - 1, 53), "stone_dark")
    # Exposed glowing arcane crest jewel set into gable front
    g.fill_box((-2, 8, 42), (1, 9, 47), "rune_glow_cyan")
    g.recolor_box((-1, 8, 43), (0, 8, 46), "rune_glow_cyan")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Creeping moss up left plinth & gable, chipped crown block, grime & blood smear
    g.recolor_box((LEFT - 1, FRONT - 1, 0), (-3, FRONT + 3, 4), "moss_stain")
    g.recolor_box((LEFT + 2, 9, 39), (-4, 11, 44), "moss_stain")
    g.clear_box((3, 9, 46), (5, 11, 49))
    g.recolor_box((-5, FRONT + 4, 15), (2, 1, 15), "dirt")
    g.recolor_box((RIGHT - 3, FRONT + 1, 19), (RIGHT - 1, FRONT + 4, 21), "blood_dried")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_plinth_and_seat(g)
    _add_backrest_and_crest(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return fantasy_hd_variants(
        "grand_throne",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
