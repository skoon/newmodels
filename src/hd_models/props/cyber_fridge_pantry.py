"""Cyberpunk HD Kitchen — Smart Fridge & Synth-Food Pantry: 2 x 1 cells (1.76 x 0.88 m).

Full-height built-in kitchen appliance wall sitting flush against +Y, featuring
a French-door smart refrigerator with illuminated glazed beverage door, ice/water
dispenser, inventory touchscreen, and a side protein-synthesizer oven tower.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "steel": ("rust", "grime"),
        "steel_dark": ("rust", "grime"),
        "tech_white": ("grime",),
        "vend_body": ("grime", "rust"),
        "vend_panel": ("grime",),
    },
    stain_count=36,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"steel", "steel_dark", "tech_white", "vend_body"}),
)


def _add_fridge_carcass_and_freezer(g: VoxelGrid) -> None:
    # Base kickplate with vent grille (x=-30..29, y=-11..15, z=0..3)
    g.fill_box((-30, -11, 0), (29, 15, 3), "vend_base")
    for x in range(-26, 25, 4):
        g.recolor_box((x, -11, 1), (x + 2, -11, 2), "rack_black")

    # Main appliance wall housing backed onto hi_y = 15 (z=4..82)
    g.fill_box((-30, -11, 4), (29, 15, 82), "steel_dark")

    # Left bay (x=-29..7): French-door smart refrigerator
    # Bottom pull-out deep-freezer drawer (z=4..26)
    g.fill_box((-28, -13, 5), (6, -11, 25), "steel")
    g.recolor_box((-27, -13, 6), (5, -13, 24), "tech_white")
    g.fill_box((-24, -14, 21), (2, -13, 22), "chrome")
    g.recolor_box((-14, -13, 23), (-8, -13, 23), "neon_cyan")


def _add_french_doors(g: VoxelGrid) -> None:
    # Left upper door (x=-28..-12, z=27..79): Brushed steel with ice dispenser & inventory screen
    g.fill_box((-28, -13, 27), (-12, -11, 79), "tech_white")
    g.fill_box((-14, -14, 34), (-13, -13, 68), "chrome")
    # Recessed ice & chilled synth-water alcove (z=38..50)
    g.fill_box((-25, -13, 38), (-17, -10, 50), "rack_black")
    g.fill_box((-24, -12, 48), (-18, -12, 49), "neon_cyan")
    # Smart inventory & recipe touchscreen above dispenser (z=54..72)
    g.fill_box((-25, -13, 54), (-16, -12, 72), "bezel")
    g.recolor_box((-24, -13, 56), (-17, -13, 70), "neon_cyan")
    g.recolor_box((-23, -13, 65), (-18, -13, 67), "neon_magenta")
    g.recolor_box((-23, -13, 60), (-19, -13, 62), "led_green")

    # Right upper door (x=-10..6, z=27..79): Glazed showcase door revealing lit shelves & drinks
    g.fill_box((-10, -13, 27), (6, -11, 79), "steel")
    g.fill_box((-10, -14, 34), (-9, -13, 68), "chrome")
    # Carve window opening into interior beverage bay (x=-7..4, y=-13..-3, z=31..75)
    g.clear_box((-7, -13, 31), (4, -3, 75))
    g.fill_box((-7, -3, 31), (4, -2, 75), "vend_panel")
    # Interior glowing LED shelf strips & cylindrical drink cans
    for z_shelf, can_key in ((32, "neon_magenta"), (46, "neon_yellow"), (60, "led_green")):
        g.fill_box((-7, -10, z_shelf), (4, -3, z_shelf + 1), "neon_cyan")
        for cx in (-5.0, -1.0, 2.5):
            fill_cylinder(g, (cx, -6.5), z_shelf + 2, z_shelf + 9, 1.4, can_key, axis="z")
            fill_cylinder(g, (cx, -6.5), z_shelf + 9, z_shelf + 9, 1.3, "chrome", axis="z")


def _add_synth_oven_pantry_tower(g: VoxelGrid) -> None:
    # Right bay (x=8..28, z=4..79): Protein-synthesizer microwave & pantry tower
    # Lower storage cabinet (z=5..26)
    g.fill_box((9, -13, 5), (27, -11, 25), "vend_panel")
    g.fill_box((11, -14, 12), (12, -13, 21), "chrome")

    # Mid-height Protein-Synthesizer / Convection Oven (z=28..52)
    g.fill_box((9, -13, 28), (27, -11, 52), "bezel")
    # Glowing amber cooking chamber window
    g.fill_box((11, -13, 32), (21, -11, 46), "vend_glass")
    g.fill_box((12, -12, 34), (20, -12, 44), "led_amber")
    g.fill_box((13, -12, 35), (19, -12, 36), "chrome")
    # Oven touch control strip on right
    g.set((24, -13, 45), "led_green")
    g.set((24, -13, 42), "neon_cyan")
    g.fill_box((23, -13, 34), (25, -13, 39), "laser_red")

    # Upper hydroponic herb / synth-ration dispenser bay (z=55..79)
    g.fill_box((9, -13, 55), (27, -11, 79), "vend_body")
    g.fill_box((11, -13, 59), (25, -11, 74), "vend_glass")
    g.fill_box((12, -12, 72), (24, -12, 73), "neon_magenta")
    for hx in range(13, 24, 3):
        g.fill_box((hx, -12, 60), (hx + 1, -12, 67), "led_green")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Rust streaks around ice dispenser & bottom freezer drawer
    g.recolor_box((-26, -13, 27), (-16, -11, 37), "rust")
    g.recolor_box((-27, -13, 6), (-14, -13, 14), "grime")
    # Taped cracked glass on protein oven & dead shelf light
    g.recolor_box((12, -13, 35), (19, -12, 38), "tape_grey")
    g.recolor_box((-7, -10, 60), (4, -3, 61), "neon_cyan_off")
    # Pink graffiti sticker on left fridge door
    g.recolor_box((-26, -13, 74), (-20, -13, 77), "graffiti_pink")


def _clean_fridge_pantry() -> VoxelGrid:
    g = VoxelGrid()
    _add_fridge_carcass_and_freezer(g)
    _add_french_doors(g)
    _add_synth_oven_pantry_tower(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "cyber_fridge_pantry",
        CATEGORY,
        _clean_fridge_pantry(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
