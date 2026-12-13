"""HD Noodle Stand: 2 x 1 world cells (1.76 x 0.88 m, ~1.76 m tall).

Chaining street food stall (flush on x=-32..31) facing customers on -Y, with a
fluted timber & steel base, chrome footrest rail, cylindrical broth pot, stacked
ceramic bowls, angled price monitor, four corner pipe posts, rear bottle shelves,
sloped canopy, and an overhanging dual-color neon marquee sign.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)
COUNTER_TOP_Z = 26  # 0.715 m: counter surface

WEAR_RULES = hd_wear_rules(
    {
        "wood_dark": ("grime",),
        "wood_top": ("grime", "wood_dark"),
        "vend_base": ("rust", "grime"),
        "vend_panel": ("grime",),
        "post_grey": ("rust", "grime"),
        "steel_dark": ("rust",),
    },
    stain_count=42,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"wood_dark", "vend_panel"}),
)

LEFT, RIGHT = -32, 31
FRONT, BACK = -10, 10
CANOPY_Z = 56
SIGN_Z = (44, 53)
PREVIEW_DIR = (1.0, -1.0, 0.16)


def _add_lower_stall(g: VoxelGrid) -> None:
    # Edge-to-edge plinth & lower timber cabinet (z=0..25)
    g.fill_box((LEFT, FRONT + 1, 0), (RIGHT, BACK - 1, 3), "vend_base")
    g.fill_box((LEFT, FRONT, 4), (RIGHT, BACK, 24), "wood_dark")
    for x in (LEFT, -1, 0, RIGHT):
        g.fill_box((x, FRONT, 4), (x, BACK, 24), "post_grey")
    # Slatted front trim + steel_dark base apron
    g.recolor_box((LEFT + 1, FRONT, 4), (RIGHT - 1, FRONT, 6), "steel_dark")
    for x in range(LEFT + 4, RIGHT - 2, 5):
        g.recolor_box((x, FRONT, 7), (x + 1, FRONT, 22), "vend_panel")
    # Chrome customer footrest rail & mounting brackets
    g.fill_box((LEFT, FRONT - 2, 5), (RIGHT, FRONT - 2, 5), "chrome")
    for bx in (-26, -10, 8, 25):
        g.fill_box((bx, FRONT - 2, 4), (bx, FRONT - 1, 5), "steel_dark")
    # Under-counter cyan neon accent tube
    g.fill_box((LEFT, FRONT - 1, 23), (RIGHT, FRONT - 1, 23), "neon_cyan")
    # Overhanging overhanging hardwood counter top at COUNTER_TOP_Z = 26
    g.fill_box((LEFT, FRONT - 2, 25), (RIGHT, BACK, COUNTER_TOP_Z), "wood_top")
    g.recolor_box((LEFT, FRONT - 2, 25), (RIGHT, FRONT - 2, 25), "bezel")


def _add_countertop_gear(g: VoxelGrid) -> None:
    # Cylindrical stainless steel stock pot + simmering broth + glowing burner ring
    fill_cylinder(g, (-14.0, -2.0), 27, 27, 4.5, "steel_dark", axis="z")
    g.set((-14, -7, 27), "led_amber")
    fill_cylinder(g, (-14.0, -2.0), 28, 33, 4.0, "chrome", axis="z")
    fill_cylinder(g, (-14.0, -2.0), 33, 33, 3.0, "neon_yellow", axis="z")
    g.fill_box((-19, -3, 31), (-18, -1, 31), "bezel")
    g.fill_box((-10, -3, 31), (-9, -1, 31), "bezel")

    # Chopping block + stacked ceramic noodle bowls
    g.fill_box((-5, -6, 27), (3, 1, 27), "scrap_brown")
    g.fill_box((6, -5, 27), (10, -1, 28), "tech_white")
    g.fill_box((7, -4, 29), (9, -2, 30), "tech_white")
    g.recolor_box((6, -5, 28), (10, -1, 28), "cap_red")
    # Chopstick jar
    fill_cylinder(g, (13.0, -4.0), 27, 30, 1.2, "wood_top", axis="z")
    g.fill_box((13, -4, 31), (13, -3, 32), "tech_white")

    # Angled digital price screen on right end of counter
    g.fill_box((20, -6, 27), (25, -4, 28), "steel_dark")
    g.fill_box((18, -6, 29), (27, -4, 35), "bezel")
    g.recolor_box((19, -6, 30), (26, -6, 34), "vend_glass")
    g.recolor_box((20, -6, 33), (25, -6, 33), "neon_cyan")
    g.recolor_box((20, -6, 31), (23, -6, 31), "neon_yellow")


def _add_upper_frame_and_shelves(g: VoxelGrid) -> None:
    # Four corner structural posts (z=27..55)
    for x0 in (LEFT, RIGHT - 1):
        for y0 in (FRONT, BACK - 1):
            g.fill_box((x0, y0, COUNTER_TOP_Z + 1), (x0 + 1, y0 + 1, CANOPY_Z - 1), "post_grey")
    # Mid & upper back shelves along y=8..10 with condiment bottles
    for z in (36, 44):
        g.fill_box((LEFT + 2, 7, z), (RIGHT - 2, BACK, z), "vend_panel")
        g.recolor_box((LEFT + 2, 7, z), (RIGHT - 2, 7, z), "chrome")
    for idx, cx in enumerate(range(-24, 26, 7)):
        key = ("cap_red", "neon_yellow", "neon_cyan", "led_green")[idx % 4]
        fill_cylinder(g, (float(cx), 8.5), 37, 41, 1.1, key, axis="z")
        g.set((cx, 8, 42), "chrome")
    g.fill_box((-26, 8, 45), (-20, 9, 48), "steel_dark")
    g.fill_box((12, 8, 45), (20, 9, 48), "tech_white")


def _add_canopy_and_sign(g: VoxelGrid) -> None:
    # Multi-tiered canopy roof (x=-32..31) with red fascia valance & interior task lights
    g.fill_box((LEFT, FRONT - 3, CANOPY_Z), (RIGHT, BACK + 1, CANOPY_Z + 2), "post_grey")
    g.fill_box((LEFT + 1, FRONT - 2, CANOPY_Z + 3), (RIGHT - 1, BACK, CANOPY_Z + 4), "steel_dark")
    g.recolor_box((LEFT, FRONT - 3, CANOPY_Z), (RIGHT, FRONT - 3, CANOPY_Z), "cap_red")
    for lx in (-22, -7, 8, 22):
        g.fill_box((lx - 1, -2, CANOPY_Z - 1), (lx + 1, 0, CANOPY_Z - 1), "neon_yellow")

    # Hanging dual-color neon signboard beneath canopy front edge
    g.fill_box((-27, FRONT - 4, SIGN_Z[0]), (26, FRONT - 3, SIGN_Z[1]), "bezel")
    # Steel hanger struts connecting signboard to canopy
    for sx in (-20, 0, 19):
        g.fill_box((sx, FRONT - 3, SIGN_Z[1] + 1), (sx + 1, FRONT - 2, CANOPY_Z - 1), "chrome")
    # Glowing cyan top & bottom tube borders
    g.recolor_box((-26, FRONT - 4, SIGN_Z[0]), (25, FRONT - 4, SIGN_Z[0]), "neon_cyan")
    g.recolor_box((-26, FRONT - 4, SIGN_Z[1]), (25, FRONT - 4, SIGN_Z[1]), "neon_cyan")
    # Four bold magenta Kanji/cyber-glyph blocks
    sy = FRONT - 4
    for gx in (-22, -10, 2, 14):
        g.recolor_box((gx, sy, SIGN_Z[0] + 2), (gx + 7, sy, SIGN_Z[1] - 2), "neon_magenta")
        g.recolor_box((gx + 3, sy, SIGN_Z[0] + 2), (gx + 4, sy, SIGN_Z[1] - 2), "bezel")
        g.recolor_box((gx, sy, SIGN_Z[0] + 4), (gx + 7, sy, SIGN_Z[0] + 5), "bezel")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Pink spray tag on the right side cabinet
    for step in range(9):
        g.recolor_box((RIGHT, 2 - step, 8 + step), (RIGHT, 2 - step, 9 + step), "graffiti_pink")
        g.recolor_box((RIGHT, -6 + step, 8 + step), (RIGHT, -6 + step, 9 + step), "graffiti_pink")
    # Grease stains on counter top + taped skirt repair + partial dead magenta glyph
    g.recolor_box((-6, -7, COUNTER_TOP_Z), (2, -2, COUNTER_TOP_Z), "grime")
    g.recolor_box((-12, FRONT, 12), (-3, FRONT, 15), "tape_grey")
    g.recolor_box((LEFT + 2, FRONT + 1, 0), (LEFT + 12, FRONT + 1, 2), "rust")
    for x in range(14, 22):
        for z in range(SIGN_Z[0] + 2, SIGN_Z[1] - 1):
            if g.get((x, FRONT - 4, z)) == "neon_magenta":
                g.set((x, FRONT - 4, z), "neon_magenta_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_lower_stall(g)
    _add_countertop_gear(g)
    _add_upper_frame_and_shelves(g)
    _add_canopy_and_sign(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    specs = hd_variants(
        "noodle_stand",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=PREVIEW_DIR,
    )
    return specs
