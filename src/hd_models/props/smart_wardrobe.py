"""Cyberpunk HD Bedroom — Smart Wardrobe & Vanity Closet: 2 x 1 cells (1.76 x 0.88 m).

Built-in apartment wardrobe sitting flush against the +Y wall, featuring a
Left bay with hanging cyber-jackets visible behind a dark glazed door, a Right
bay with an LED-framed smart vanity mirror and biometric lock, and lower drawers.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "vend_body": ("grime", "rust"),
        "vend_panel": ("grime",),
        "steel_dark": ("rust",),
        "wood_dark": ("grime",),
        "wood_top": ("grime",),
    },
    stain_count=34,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"vend_body", "vend_panel", "steel_dark", "wood_dark"}),
)


def _add_cabinet_carcass_and_drawers(g: VoxelGrid) -> None:
    # Base kickplate with recessed floor LED strip (x=-30..29, y=-11..15, z=0..3)
    g.fill_box((-30, -11, 0), (29, 15, 3), "vend_base")
    g.recolor_box((-28, -11, 1), (27, -11, 1), "neon_cyan")

    # Main wardrobe outer shell backed against hi_y = 15 (z=4..82)
    g.fill_box((-30, -12, 4), (29, 15, 82), "wood_dark")
    # Outer metallic armor frame & center vertical divider
    g.recolor_box((-30, -12, 4), (-28, 15, 82), "steel_dark")
    g.recolor_box((27, -12, 4), (29, 15, 82), "steel_dark")
    g.recolor_box((-30, -12, 79), (29, 15, 82), "steel_dark")
    g.recolor_box((-2, -12, 4), (1, 15, 82), "steel_dark")

    # Lower 2-row drawer bank across both bays (z=4..24)
    g.recolor_box((-27, -12, 23), (26, 15, 24), "steel_dark")
    for x0, x1 in ((-26, -3), (2, 25)):
        for z0 in (6, 14):
            g.fill_box((x0, -13, z0), (x1, -12, z0 + 6), "wood_top")
            g.recolor_box((x0 + 1, -13, z0 + 1), (x1 - 1, -13, z0 + 5), "wood_dark")
            g.fill_box(((x0 + x1) // 2 - 3, -14, z0 + 3), ((x0 + x1) // 2 + 3, -13, z0 + 4), "chrome")


def _add_hanging_closet_bay(g: VoxelGrid) -> None:
    # Carve left hanging closet interior (x=-26..-3, y=-10..12, z=25..78)
    g.clear_box((-26, -12, 25), (-3, 12, 78))
    # Interior back panel & warm overhead closet LED bar
    g.fill_box((-26, 11, 25), (-3, 12, 78), "vend_panel")
    g.fill_box((-24, -4, 76), (-5, -2, 77), "neon_yellow")
    # Chrome clothes hanger rail at z=71
    fill_cylinder(g, (1.0, 71.0), -26, -3, 1.0, "chrome", axis="x")

    # 3 hanging cyberpunk jackets on the rail (profile silhouettes)
    for hx, color, trim in ((-21, "seat_red", "neon_cyan"), (-15, "hoodie_teal", "neon_magenta"), (-9, "corp_navy", "chrome")):
        g.fill_box((hx, 0, 68), (hx + 1, 2, 70), "chrome")
        g.fill_box((hx - 1, -5, 42), (hx + 2, 7, 67), color)
        g.recolor_box((hx - 1, -5, 42), (hx + 2, -5, 67), trim)

    # Bottom shoe shelf inside closet (z=25..31)
    g.fill_box((-26, -8, 32), (-3, 10, 33), "wood_top")
    for sx, boot_key in ((-23, "boot_black"), (-13, "shoe_white")):
        g.fill_box((sx, -6, 25), (sx + 6, 4, 29), boot_key)

    # Half-open dark glass sliding door covering the left half of the closet opening
    g.fill_box((-27, -12, 25), (-14, -11, 78), "vend_glass")
    g.recolor_box((-15, -12, 25), (-14, -11, 78), "chrome_dark")
    g.fill_box((-15, -13, 46), (-15, -12, 56), "chrome")


def _add_smart_mirror_bay(g: VoxelGrid) -> None:
    # Right door (x=2..26, z=25..78): Smart vanity mirror with glowing LED perimeter
    g.fill_box((2, -13, 25), (26, -12, 78), "vend_panel")
    # Reflective smart-mirror surface
    g.fill_box((5, -13, 28), (23, -13, 75), "chrome_dark")
    # Diagonal specular sheen bars on the mirror glass
    for step in range(12):
        g.recolor_box((7 + step, -13, 45 + step), (8 + step, -13, 48 + step), "chrome")
        g.recolor_box((8 + step, -13, 33 + step), (9 + step, -13, 35 + step), "chrome")

    # Glowing cyan/magenta LED vanity ring around the mirror
    g.recolor_box((4, -13, 27), (24, -13, 27), "neon_cyan")
    g.recolor_box((4, -13, 76), (24, -13, 76), "neon_cyan")
    g.recolor_box((4, -13, 27), (4, -13, 76), "neon_cyan")
    g.recolor_box((24, -13, 27), (24, -13, 76), "neon_cyan")
    # Embedded weather/time HUD widgets on the smart mirror
    g.recolor_box((7, -13, 69), (14, -13, 72), "neon_magenta")
    g.recolor_box((7, -13, 66), (11, -13, 67), "tech_white")

    # Biometric thumbprint door lock on center stile
    g.fill_box((-1, -13, 48), (0, -13, 53), "bezel")
    g.set((-1, -13, 51), "led_green")
    g.set((0, -13, 49), "led_amber")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Cracked/dead vanity LED corner & taped mirror crack
    g.recolor_box((14, -13, 76), (24, -13, 76), "neon_cyan_off")
    g.recolor_box((24, -13, 60), (24, -13, 76), "neon_cyan_off")
    g.recolor_box((16, -13, 32), (22, -13, 34), "tape_grey")
    # Grime and rust on lower drawers
    g.recolor_box((-26, -13, 6), (-12, -12, 12), "grime")
    g.recolor_box((27, -12, 8), (29, 10, 26), "rust")


def _clean_wardrobe() -> VoxelGrid:
    g = VoxelGrid()
    _add_cabinet_carcass_and_drawers(g)
    _add_hanging_closet_bay(g)
    _add_smart_mirror_bay(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "smart_wardrobe",
        CATEGORY,
        _clean_wardrobe(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
