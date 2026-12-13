"""HD Tall Mirror Cabinet: 1 x 1 world cell, wall-backed on +Y (y=15). Powered.

Lower vanity cabinet carcass above a recessed toe-kick with twin painted white
doors and chrome bar pulls, mid utility ledge with green pilot LED, upper
dual-door mirror housing with diagonal specular glint streaks, and an overhanging
canopy hood with a downward-washing cyan vanity neon bar.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "steel_dark": ("rust",),
        "tech_white": ("grime", "tech_grey"),
        "chrome": ("grime",),
    },
    stain_count=22,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"tech_white"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = 3, 15


def _add_carcass_and_doors(g: VoxelGrid) -> None:
    # Recessed toe-kick plinth (z=0..3) & main carcass (z=4..59)
    g.fill_box((LEFT + 1, FRONT + 2, 0), (RIGHT - 1, BACK, 3), "tech_grey")
    g.fill_box((LEFT, FRONT, 4), (RIGHT, BACK, 59), "steel_dark")

    # Lower painted vanity doors (z=5..24) + projecting chrome bar pulls
    g.recolor_box((LEFT + 1, FRONT, 5), (-2, FRONT, 24), "tech_white")
    g.recolor_box((1, FRONT, 5), (RIGHT - 1, FRONT, 24), "tech_white")
    g.recolor_box((-1, FRONT, 5), (0, FRONT, 24), "bezel")
    for hx in (-3, 2):
        g.fill_box((hx, FRONT - 1, 14), (hx, FRONT - 1, 21), "chrome")

    # Mid vanity trim strip + green defogger LED + wall edge bezel
    g.fill_box((LEFT, FRONT - 1, 25), (RIGHT, FRONT, 26), "bezel")
    g.set((RIGHT - 3, FRONT - 1, 26), "led_green")

    # Upper dual-door framed mirror panels (z=28..53)
    g.recolor_box((LEFT + 1, FRONT, 28), (-2, FRONT, 52), "chrome")
    g.recolor_box((1, FRONT, 28), (RIGHT - 1, FRONT, 52), "chrome")
    g.recolor_box((-1, FRONT, 27), (0, FRONT, 53), "bezel")
    g.recolor_box((LEFT, FRONT, 27), (RIGHT, FRONT, 27), "bezel")
    g.recolor_box((LEFT, FRONT, 53), (RIGHT, FRONT, 53), "bezel")
    for x in (LEFT, RIGHT):
        g.recolor_box((x, FRONT, 27), (x, FRONT, 53), "bezel")
    # Mirror pulls + diagonal white reflection lines
    for hx in (-3, 2):
        g.fill_box((hx, FRONT - 1, 36), (hx, FRONT - 1, 44), "chrome")
    for step in range(6):
        g.set((-11 + step, FRONT, 41 + step), "tech_white")
        g.set((4 + step, FRONT, 38 + step), "tech_white")


def _add_light_hood(g: VoxelGrid) -> None:
    # Overhanging light valance hood (z=55..59, y=0..15) + glowing cyan tube below
    g.fill_box((LEFT, 0, 56), (RIGHT, BACK, 59), "steel_dark")
    g.recolor_box((LEFT, 0, 56), (RIGHT, 0, 57), "bezel")
    g.fill_box((LEFT + 1, 1, 54), (RIGHT - 1, 2, 55), "neon_cyan")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Chipped mirror corners, taped center mullion, rust under hood & pink tag
    g.clear_box((LEFT + 2, FRONT, 50), (LEFT + 5, FRONT, 52))
    g.clear_box((RIGHT - 4, FRONT, 28), (RIGHT - 2, FRONT, 31))
    g.recolor_box((-1, FRONT, 37), (0, FRONT, 42), "tape_grey")
    g.recolor_box((LEFT + 1, FRONT, 51), (RIGHT - 1, FRONT, 52), "rust")
    g.recolor_box((LEFT + 1, FRONT + 2, 0), (-3, FRONT + 4, 2), "rust")
    for x in range(1, RIGHT):
        for z in (54, 55):
            if g.get((x, 1, z)) == "neon_cyan":
                g.set((x, 1, z), "neon_cyan_off")
                if g.get((x, 2, z)) == "neon_cyan":
                    g.set((x, 2, z), "neon_cyan_off")
    for step in range(8):
        g.recolor_box((-11 + step, FRONT, 10 + step), (-10 + step, FRONT, 11 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_carcass_and_doors(g)
    _add_light_hood(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "mirror_cabinet",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
