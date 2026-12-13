"""HD Bar Counter Segment: 2 x 1 world cells (1.76 x 0.88 m).

Chaining bar module (flush at x=-32..31) with customers on -Y and bartender on +Y.
Sculpted at 2x resolution with a ribbed dark-wood front apron, recessed plinth,
full-width chrome footrest rail, glowing magenta under-bar neon lip, deep rear
illuminated liquor bottle display with 3D cylindrical bottles, and twin chrome
draft beer taps.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "wood_dark": ("grime",),
        "wood_top": ("grime", "wood_dark"),
        "vend_base": ("grime", "rust"),
        "steel_dark": ("rust",),
    },
    stain_count=38,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"wood_dark", "wood_top"}),
)

LEFT, RIGHT = -32, 31
FRONT, BACK = -8, 7
BOTTLE_KEYS = ("neon_cyan", "neon_yellow", "neon_magenta", "cap_red", "shirt_orange")


def _add_body_and_rail(g: VoxelGrid) -> None:
    # Recessed black kickplate base (z=0..4) + vertical pilasters
    g.fill_box((LEFT, FRONT + 1, 0), (RIGHT, BACK, 4), "vend_base")
    g.fill_box((LEFT, FRONT, 5), (RIGHT, BACK, 35), "wood_dark")
    # Decorative vertical wood-panel trim & steel base kickplate seam
    for x in (-32, -17, -16, -1, 0, 15, 16, 30, 31):
        g.recolor_box((x, FRONT, 5), (x, FRONT, 34), "vend_base")
    for x in range(-28, 29, 4):
        g.recolor_box((x, FRONT, 7), (x, FRONT, 32), "steel_dark")

    # Full-width tubular chrome footrest rail on 4 cast brackets
    g.fill_box((LEFT, FRONT - 3, 5), (RIGHT, FRONT - 3, 6), "chrome")
    for bx in (-26, -9, 8, 25):
        g.fill_box((bx, FRONT - 3, 2), (bx + 1, FRONT - 1, 5), "steel_dark")

    # Thick overhanging hardwood bartop (z=35..38) + magenta neon under-lip strip
    g.fill_box((LEFT, FRONT - 3, 35), (RIGHT, BACK + 1, 38), "wood_top")
    g.recolor_box((LEFT, FRONT - 3, 35), (RIGHT, FRONT - 3, 35), "bezel")
    g.fill_box((LEFT, FRONT - 2, 34), (RIGHT, FRONT - 2, 34), "neon_magenta")


def _add_bottle_display(g: VoxelGrid) -> None:
    # Deep recessed bartender bottle niches on +Y side (y=3..7, z=9..31)
    g.clear_box((-28, 3, 9), (27, BACK, 31))
    g.recolor_box((-28, 2, 9), (27, 2, 31), "vend_glass")
    # Interior top cooler glow + center shelf
    g.fill_box((-28, 3, 31), (27, 3, 31), "neon_cyan")
    g.fill_box((-28, 3, 19), (27, BACK, 20), "wood_top")
    g.recolor_box((-28, 7, 20), (27, 7, 20), "chrome")

    # Two rows of 3D cylindrical bottles on lower & upper shelves
    for idx, cx in enumerate(range(-24, 26, 6)):
        k_top = BOTTLE_KEYS[idx % len(BOTTLE_KEYS)]
        k_bot = BOTTLE_KEYS[(idx + 2) % len(BOTTLE_KEYS)]
        fill_cylinder(g, (float(cx), 5.0), 21, 26, 1.3, k_top, axis="z")
        g.fill_box((cx, 5, 27), (cx, 5, 28), "chrome")
        fill_cylinder(g, (float(cx + 2), 5.0), 9, 15, 1.3, k_bot, axis="z")
        g.fill_box((cx + 2, 5, 16), (cx + 2, 5, 17), "chrome")


def _add_taps_and_glassware(g: VoxelGrid) -> None:
    # Drip tray grille + twin-arm chrome beer tap tower
    g.fill_box((4, -4, 39), (19, 2, 39), "chrome_dark")
    g.fill_box((10, 0, 40), (13, 2, 48), "chrome")
    g.fill_box((6, -1, 46), (17, 1, 48), "chrome")
    # Twin tap spouts + dark pull handles + neon badge
    for sx in (8, 15):
        g.fill_box((sx, -3, 45), (sx, -2, 47), "chrome")
        g.fill_box((sx, -1, 49), (sx, -1, 52), "bezel")
        g.set((sx, -1, 53), "chrome")
    g.fill_box((11, -1, 43), (12, -1, 45), "neon_cyan")

    # Stacked bar glasses & chrome cocktail shaker on left bar top
    fill_cylinder(g, (-18.0, -4.0), 39, 43, 1.4, "chrome", axis="z")
    g.fill_box((-18, -4, 44), (-18, -4, 44), "chrome_dark")
    for gx in (-12, -8):
        fill_cylinder(g, (float(gx), -5.0), 39, 41, 1.0, "vend_glass", axis="z")
        g.set((gx, -5, 42), "chrome")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Spilled drink rings & scuffs on bartop
    g.recolor_box((-16, -9, 38), (-10, -4, 38), "grime")
    g.recolor_box((0, -8, 38), (5, -4, 38), "grime")
    # Duct tape along scarred bar lip + spray tag on front apron
    g.recolor_box((-24, FRONT - 3, 36), (-15, FRONT - 3, 38), "tape_grey")
    for step in range(9):
        g.recolor_box((-6 + step, FRONT, 12 + step), (-5 + step, FRONT, 14 + step), "graffiti_pink")
    # Flickered-out right end of magenta underglow + rust on kickplate
    for x in range(18, 30):
        if g.get((x, FRONT - 2, 34)) == "neon_magenta":
            g.set((x, FRONT - 2, 34), "neon_magenta_off")
    g.recolor_box((-28, FRONT + 1, 0), (-18, FRONT + 1, 3), "rust")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_body_and_rail(g)
    _add_bottle_display(g)
    _add_taps_and_glassware(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "bar_counter",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
