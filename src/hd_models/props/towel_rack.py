"""HD Leaning Ladder Towel Rack: 1 x 1 world cell, wall-backed on +Y (y=15). Unpowered.

Cast floor bases with chrome bolts, twin gently leaning pipe uprights braced to
the +Y wall with flanged horizontal struts, four chrome/steel rungs, and two
sculpted draped bath towels with woven hem bands.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "pipe_steel": ("rust",),
        "chrome_dark": ("rust",),
        "tech_white": ("grime", "tech_grey"),
        "seat_red": ("grime",),
    },
    stain_count=18,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"tech_white", "seat_red"}),
)

LEFT, RIGHT = -13, 12
BACK = 15
RUNG_ZS = (14, 28, 42, 54)


def _add_frame(g: VoxelGrid) -> None:
    # Twin cast feet on floor (z=0..2) + gently leaning uprights + wall struts at y=15
    for x0 in (LEFT, RIGHT - 2):
        g.fill_box((x0 - 1, 3, 0), (x0 + 3, 9, 2), "chrome_dark")
        # Stepped leaning pipe uprights ascending from y=5 to y=8
        g.fill_box((x0, 4, 3), (x0 + 2, 5, 19), "pipe_steel")
        g.fill_box((x0, 5, 20), (x0 + 2, 6, 37), "pipe_steel")
        g.fill_box((x0, 6, 38), (x0 + 2, 7, 57), "pipe_steel")
        g.fill_box((x0, 6, 58), (x0 + 2, 7, 59), "chrome")
        # Wall anchor struts & mounting flanges flush on y=15
        for wz in (16, 48):
            wy = 5 if wz == 16 else 7
            g.fill_box((x0, wy, wz), (x0 + 2, BACK - 1, wz + 2), "pipe_steel")
            g.fill_box((x0 - 1, BACK, wz - 1), (x0 + 3, BACK, wz + 3), "chrome_dark")

    # Four horizontal towel rungs between the uprights
    for z, wy in zip(RUNG_ZS, (4, 5, 6, 6)):
        g.fill_box((LEFT, wy, z), (RIGHT, wy + 1, z + 1), "pipe_steel")
        g.recolor_box((LEFT + 2, wy, z + 1), (RIGHT - 2, wy + 1, z + 1), "chrome")


def _add_towels(g: VoxelGrid) -> None:
    # Draped white bath towel on rung 2 (z=28..29, wy=5)
    g.fill_box((-10, 4, 29), (1, 8, 31), "tech_white")
    g.fill_box((-10, 3, 17), (1, 5, 29), "tech_white")
    g.fill_box((-10, 7, 19), (1, 8, 29), "tech_white")
    g.recolor_box((-10, 3, 19), (1, 3, 20), "tech_grey")
    g.recolor_box((-6, 3, 17), (-5, 3, 28), "tech_grey")

    # Draped red bath towel on rung 3 (z=42..43, wy=6)
    g.fill_box((-2, 5, 43), (9, 9, 45), "seat_red")
    g.fill_box((-2, 4, 32), (9, 6, 43), "seat_red")
    g.fill_box((-2, 8, 34), (9, 9, 43), "seat_red")
    g.recolor_box((-2, 4, 34), (9, 4, 35), "wood_dark")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Rusted floor bases, stained white towel, frayed hem & pink splash
    for x0 in (LEFT, RIGHT - 2):
        g.recolor_box((x0 - 1, 3, 0), (x0 + 3, 9, 2), "rust")
        g.recolor_box((x0, 4, 3), (x0 + 2, 5, 11), "rust")
    g.recolor_box((-4, 3, 20), (0, 3, 25), "grime")
    g.clear_box((-8, 3, 17), (-3, 4, 18))
    g.recolor_box((RIGHT - 2, 5, 31), (RIGHT, 6, 36), "tape_grey")
    for step in range(5):
        g.recolor_box((0 + step, 4, 36 + step), (1 + step, 4, 37 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame(g)
    _add_towels(g)
    return g


def build() -> list[ModelSpec]:
    return hd_variants(
        "towel_rack",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
