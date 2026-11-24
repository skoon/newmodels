"""Cyberpunk HD Kitchen — Smart Prep Island & Induction Bar: 2 x 1 cells (1.76 x 0.88 m).

Free-standing cyberpunk kitchen island featuring a glowing glass-ceramic
induction cooktop, deep stainless sink with high-arc chrome faucet, glazed
under-counter synth-beverage chiller, and two tucked breakfast bar stools.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid, stamp

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "vend_body": ("grime", "rust"),
        "vend_panel": ("grime",),
        "steel": ("rust", "grime"),
        "steel_dark": ("rust",),
        "tech_white": ("grime",),
        "wood_top": ("grime",),
    },
    stain_count=36,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"vend_body", "vend_panel", "steel_dark", "tech_white"}),
)


def _make_bar_stool() -> VoxelGrid:
    """Compact tucked kitchen bar stool (10 x 9 x 23 voxels)."""
    s = VoxelGrid()
    s.fill_box((1, 3, 0), (8, 5, 1), "steel_dark")
    s.fill_box((4, 1, 0), (5, 7, 1), "steel_dark")
    fill_cylinder(s, (4.5, 4.0), 2, 19, 1.1, "chrome", axis="z")
    fill_cylinder(s, (4.5, 4.0), 7, 8, 2.8, "steel_dark", axis="z")
    fill_cylinder(s, (4.5, 4.0), 20, 22, 4.0, "seat_red", axis="z")
    return s


def _add_island_cabinet_and_chiller(g: VoxelGrid) -> None:
    # Recessed plinth with under-toe cyan LED strip (x=-29..28, y=-5..13, z=0..3)
    g.fill_box((-29, -5, 0), (28, 13, 3), "vend_base")
    g.recolor_box((-27, -5, 1), (26, -5, 1), "neon_cyan")

    # Main island cabinet body (x=-30..29, y=-6..14, z=4..31)
    g.fill_box((-30, -6, 4), (29, 14, 31), "vend_body")
    g.recolor_box((-30, -6, 4), (-28, 14, 31), "steel_dark")
    g.recolor_box((27, -6, 4), (29, 14, 31), "steel_dark")

    # Overhanging breakfast-bar waterfall countertop (x=-31..30, y=-13..15, z=32..34)
    g.fill_box((-31, -13, 32), (30, 15, 34), "tech_white")
    g.recolor_box((-31, -13, 32), (30, -13, 33), "steel")
    # Butchers-block wood breakfast bar strip along front overhang (y=-13..-7)
    g.recolor_box((-29, -13, 34), (28, -7, 34), "wood_top")
    g.fill_box((-28, -12, 31), (27, -12, 31), "neon_magenta")

    # Glazed beverage chiller on the +Y (cook's) face & front accent drawer bank
    g.fill_box((-26, -7, 6), (-3, -6, 29), "vend_glass")
    for z_shelf in (12, 20):
        g.fill_box((-24, -6, z_shelf), (-5, -5, z_shelf), "neon_cyan")
    # Right side storage drawers
    for z0 in (6, 14, 22):
        g.fill_box((2, -7, z0), (25, -6, z0 + 6), "vend_panel")
        g.fill_box((11, -8, z0 + 3), (16, -7, z0 + 4), "chrome")

    # Stamp two bar stools tucked under the -Y breakfast bar overhang
    stool = _make_bar_stool()
    stamp(g, stool, (-20, -15, 0))
    stamp(g, stool, (10, -15, 0))


def _add_cooktop_and_sink(g: VoxelGrid) -> None:
    # Left side of countertop: Black glass induction cooktop with glowing burner rings
    g.fill_box((-26, -3, 34), (-3, 12, 35), "bezel")
    fill_cylinder(g, (-19.0, 2.0), 35, 35, 3.8, "laser_red", axis="z")
    fill_cylinder(g, (-19.0, 2.0), 35, 35, 2.0, "bezel", axis="z")
    fill_cylinder(g, (-9.0, 7.0), 35, 35, 3.2, "led_amber", axis="z")
    fill_cylinder(g, (-9.0, 7.0), 35, 35, 1.6, "bezel", axis="z")
    # Stainless wok / saucepan resting on the rear burner
    fill_cylinder(g, (-19.0, 8.5), 36, 40, 3.0, "chrome", axis="z")
    fill_cylinder(g, (-19.0, 8.5), 38, 40, 2.2, "steel_dark", axis="z")
    g.fill_box((-25, 8, 39), (-22, 9, 40), "rack_black")
    # Touch slider controls on cooktop front
    g.recolor_box((-16, -2, 35), (-7, -2, 35), "neon_cyan")

    # Right side of countertop: Deep recessed stainless steel sink & gooseneck faucet
    g.fill_box((3, -2, 32), (25, 12, 35), "steel")
    g.clear_box((5, 0, 27), (23, 10, 35))
    g.fill_box((5, 0, 26), (23, 10, 26), "steel_dark")
    g.set((14, 5, 26), "rack_black")
    # High-arc chrome faucet at y=11
    fill_cylinder(g, (14.0, 11.5), 35, 45, 1.0, "chrome", axis="z")
    g.fill_box((13, 6, 44), (15, 12, 45), "chrome")
    g.fill_box((13, 6, 42), (15, 7, 43), "neon_cyan")  # smart water-temp ring


def _add_worn_detail(g: VoxelGrid) -> None:
    # Scorched grease stain around cooktop & rust below sink cabinet
    g.recolor_box((-27, -5, 34), (-2, 13, 34), "grime")
    g.recolor_box((4, -7, 6), (18, -6, 18), "rust")
    # Taped stool seat & dead induction burner segment
    g.recolor_box((-18, -13, 22), (-13, -10, 22), "tape_grey")
    g.recolor_box((-12, 5, 35), (-6, 10, 35), "led_amber_off")


def _clean_island() -> VoxelGrid:
    g = VoxelGrid()
    _add_island_cabinet_and_chiller(g)
    _add_cooktop_and_sink(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "smart_kitchen_island",
        CATEGORY,
        _clean_island(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.78, -1.0, 0.52),
    )
