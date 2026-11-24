"""Cyberpunk HD Office — Executive Netrunner Desk & Chair: 2 x 1 cells (1.76 x 0.88 m).

Cantilevered dark-wood and steel command workstation featuring a triple curved
holographic monitor array, backlit mechanical keyboard, liquid-cooled tower PC,
desk lamp, and a sculpted high-back ergonomic swivel chair.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "desk_top": ("grime",),
        "wood_dark": ("grime",),
        "steel_dark": ("rust", "grime"),
        "rack_panel": ("grime",),
        "seat_red": ("grime",),
    },
    stain_count=32,
    stain_radius=(2, 3),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"desk_top", "wood_dark", "steel_dark"}),
)


def _add_desk_and_pc_pedestal(g: VoxelGrid) -> None:
    # Left cantilevered steel C-leg (x=-30..-26, y=-8..13, z=0..27)
    g.fill_box((-30, -8, 0), (-26, 13, 3), "steel_dark")
    g.fill_box((-30, 6, 4), (-26, 13, 27), "steel_dark")
    g.recolor_box((-30, -6, 1), (-30, 11, 2), "neon_cyan")

    # Right pedestal cabinet & liquid-cooled PC tower bay (x=14..29, y=-8..13, z=0..27)
    g.fill_box((14, -8, 0), (29, 13, 27), "rack_black")
    g.recolor_box((14, -8, 0), (29, 13, 2), "steel_dark")
    # Front glass window on PC tower showing glowing GPU & coolant tubes
    g.fill_box((16, -9, 5), (27, -8, 24), "vend_glass")
    g.fill_box((18, -8, 15), (25, -8, 18), "neon_magenta")
    g.fill_box((19, -8, 8), (21, -8, 14), "neon_cyan")
    g.set((27, -9, 25), "led_green")

    # Modesty front privacy panel (+Y side is front of desk so chair sits at -Y)
    g.fill_box((-26, 10, 10), (14, 13, 27), "wood_dark")
    g.fill_box((-22, 14, 16), (10, 14, 22), "bezel")
    g.recolor_box((-20, 14, 18), (8, 14, 20), "neon_cyan")

    # Thick bevelled desktop slab (x=-31..30, y=-10..14, z=28..30)
    g.fill_box((-31, -10, 28), (30, 14, 30), "desk_top")
    g.recolor_box((-31, -10, 28), (30, -10, 29), "steel_dark")
    g.recolor_box((-31, 14, 29), (30, 14, 29), "neon_magenta")


def _add_monitors_and_peripherals(g: VoxelGrid) -> None:
    # Dual articulated monitor riser arms at y=8..11
    for x in (-12, 8):
        g.fill_box((x, 8, 31), (x + 2, 11, 37), "steel_dark")

    # Center ultra-wide monitor (x=-13..11, y=7..9, z=36..50)
    g.fill_box((-13, 7, 36), (11, 9, 50), "bezel")
    g.fill_box((-11, 7, 38), (9, 7, 48), "neon_cyan")
    # Code / waveform windows on center display
    g.recolor_box((-9, 7, 44), (1, 7, 46), "tech_white")
    g.recolor_box((3, 7, 40), (7, 7, 46), "neon_magenta")

    # Angled left & right side wing monitors
    fill_ramp(g, (-27, 2, 36), (-14, 8, 49), "x", "bezel", ascending=True)
    g.fill_box((-26, 3, 37), (-15, 7, 49), "bezel")
    g.recolor_box((-24, 3, 39), (-16, 4, 47), "led_green")

    g.fill_box((12, 3, 37), (25, 7, 49), "bezel")
    g.recolor_box((14, 3, 39), (23, 4, 47), "neon_magenta")

    # Illuminated mechanical keyboard & mouse pad on desktop (z=31)
    g.fill_box((-12, -6, 31), (10, 1, 31), "rack_black")
    g.fill_box((-10, -5, 31), (4, 0, 32), "key_grey")
    g.recolor_box((-10, -5, 31), (4, -5, 31), "neon_magenta")
    g.fill_box((6, -3, 31), (8, 0, 32), "chrome_dark")
    g.set((7, -2, 32), "neon_cyan")

    # Cantilevered LED desk lamp on far left (-X) & synth-coffee mug on right
    fill_cylinder(g, (-28.0, -4.0), 31, 46, 1.0, "chrome", axis="z")
    g.fill_box((-29, -6, 46), (-20, -3, 47), "chrome_dark")
    g.recolor_box((-27, -6, 46), (-21, -3, 46), "neon_yellow")
    fill_cylinder(g, (24.0, -5.0), 31, 35, 1.8, "cap_red", axis="z")


def _add_executive_chair(g: VoxelGrid) -> None:
    # 5-star wheeled chair base tucked at front (-Y: x=-9..7, y=-15..-3)
    g.fill_box((-9, -10, 0), (7, -8, 1), "steel_dark")
    g.fill_box((-2, -15, 0), (0, -3, 1), "steel_dark")
    fill_cylinder(g, (-1.0, -9.0), 2, 15, 1.4, "chrome", axis="z")

    # Padded crimson seat cushion (x=-8..6, y=-14..-3, z=16..18)
    g.fill_box((-8, -14, 16), (6, -3, 18), "seat_red")
    g.recolor_box((-8, -14, 16), (6, -3, 16), "rack_black")

    # High ergonomic backrest + headrest at -Y edge (y=-15..-13, z=19..44)
    g.fill_box((-7, -15, 19), (5, -13, 38), "seat_red")
    g.fill_box((-5, -15, 39), (3, -13, 45), "seat_red")
    g.recolor_box((-7, -15, 19), (5, -15, 45), "rack_black")
    g.recolor_box((-3, -15, 36), (1, -15, 37), "neon_cyan")

    # Sculpted armrests
    for x0 in (-9, 6):
        g.fill_box((x0, -13, 18), (x0 + 1, -6, 24), "steel_dark")
        g.fill_box((x0, -14, 24), (x0 + 1, -5, 25), "rack_black")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Coffee spill stain on desktop & taped chair backrest
    g.recolor_box((16, -7, 30), (26, -1, 30), "grime")
    g.recolor_box((-5, -15, 28), (3, -15, 31), "tape_grey")
    # Cracked/dead left wing monitor
    g.recolor_box((-24, 3, 39), (-16, 4, 47), "led_green_off")
    g.recolor_box((-30, 6, 4), (-26, 13, 16), "rust")


def _clean_desk() -> VoxelGrid:
    g = VoxelGrid()
    _add_desk_and_pc_pedestal(g)
    _add_monitors_and_peripherals(g)
    _add_executive_chair(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "exec_desk",
        CATEGORY,
        _clean_desk(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.52),
    )
