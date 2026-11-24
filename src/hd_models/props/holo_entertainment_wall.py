"""Cyberpunk HD Living Room — Holo Entertainment Wall: 2 x 1 cells (1.76 x 0.88 m).

Living-room media wall unit featuring a low dark-timber and steel AV credenza,
game console & media receiver decks, flanking cylindrical bass subwoofer towers,
and a panoramic wall-mounted neon-backlit display.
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
        "wood_top": ("grime",),
        "steel_dark": ("rust", "grime"),
        "rack_black": ("grime",),
        "rack_panel": ("grime",),
    },
    stain_count=32,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"wood_dark", "wood_top", "steel_dark", "rack_panel"}),
)


def _add_low_av_credenza(g: VoxelGrid) -> None:
    # Floor plinth & low media console cabinet (x=-21..20, y=-10..15, z=0..22)
    g.fill_box((-21, -9, 0), (20, 15, 2), "vend_base")
    g.fill_box((-22, -10, 3), (21, 15, 22), "wood_dark")
    g.fill_box((-22, -11, 21), (21, 15, 23), "wood_top")

    # Open center AV component shelf (x=-10..9, y=-10..12, z=6..19)
    g.clear_box((-10, -10, 6), (9, 11, 19))
    g.fill_box((-10, -9, 12), (9, 11, 13), "steel_dark")
    # Upper shelf: Cyber-console & neural VR dock
    g.fill_box((-8, -8, 14), (1, 4, 17), "rack_black")
    g.recolor_box((-7, -8, 15), (0, -8, 16), "neon_cyan")
    g.fill_box((3, -7, 14), (8, 3, 18), "deck_grey")
    g.set((5, -7, 16), "led_green")
    # Lower shelf: Hi-Fi amplifier with glowing VU meter bars
    g.fill_box((-8, -8, 6), (7, 6, 10), "rack_panel")
    g.recolor_box((-6, -8, 8), (-1, -8, 9), "neon_yellow")
    g.recolor_box((1, -8, 8), (5, -8, 9), "neon_magenta")

    # Left & right media cabinet doors with chrome pulls
    for x0, x1 in ((-20, -12), (11, 19)):
        g.fill_box((x0, -11, 6), (x1, -10, 19), "rack_panel")
        g.fill_box(((x0 + x1) // 2 - 1, -12, 11), ((x0 + x1) // 2 + 1, -11, 14), "chrome")


def _add_subwoofer_towers(g: VoxelGrid) -> None:
    # Flanking cylindrical acoustic speaker towers on left (-X) and right (+X)
    for cx in (-26.5, 25.5):
        g.fill_box((int(cx - 3.5), -9, 0), (int(cx + 3.5), 9, 3), "steel_dark")
        fill_cylinder(g, (cx, 0.0), 4, 58, 4.2, "rack_black", axis="z")
        for z_ring in (6, 24, 42, 56):
            fill_cylinder(g, (cx, 0.0), z_ring, z_ring + 1, 4.5, "chrome_dark", axis="z")
        # Front-facing speaker driver cones & glowing neon acoustic rings
        for z_cone in (15, 33, 49):
            fill_cylinder(g, (cx, float(z_cone)), -5, -4, 2.8, "steel_dark", axis="y")
            fill_cylinder(g, (cx, float(z_cone)), -5, -5, 1.4, "neon_cyan", axis="y")


def _add_panoramic_holo_screen(g: VoxelGrid) -> None:
    # Structural wall backing column behind the TV (x=-18..17, y=10..15, z=24..76)
    g.fill_box((-18, 10, 24), (17, 15, 76), "steel_dark")
    # Ambient magenta bias-lighting halo around the back of the display
    g.recolor_box((-21, 10, 32), (20, 10, 74), "neon_magenta")

    # Panoramic 65-inch flat/holo display (x=-20..19, y=6..9, z=34..72)
    g.fill_box((-20, 6, 34), (19, 9, 72), "bezel")
    g.fill_box((-18, 6, 36), (17, 6, 70), "corp_navy")

    # Stylized cyberpunk night-city broadcast scene on the screen
    # Glowing yellow/magenta synthwave sun
    fill_cylinder(g, (-4.0, 56.0), 6, 6, 7.5, "neon_magenta", axis="y")
    fill_cylinder(g, (-4.0, 56.0), 6, 6, 4.5, "neon_yellow", axis="y")
    # Cyan city horizon grid & skyscraper silhouettes
    g.recolor_box((-18, 6, 36), (17, 6, 44), "neon_cyan")
    for bx, bh in ((-16, 54), (-11, 49), (4, 62), (9, 58), (14, 52)):
        g.recolor_box((bx, 6, 38), (bx + 3, 6, bh), "rack_black")
        g.set((bx + 1, 6, bh - 2), "neon_yellow")

    # Center soundbar resting on credenza under the screen
    g.fill_box((-14, -3, 24), (13, 3, 27), "rack_black")
    g.recolor_box((-12, -3, 25), (11, -3, 25), "neon_cyan")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Cracked/static vertical bar on the TV screen
    g.recolor_box((6, 6, 36), (11, 6, 70), "neon_cyan_off")
    # Rust & grime on the right speaker tower and credenza top
    g.recolor_box((22, -5, 4), (29, 5, 22), "rust")
    g.recolor_box((-20, -10, 21), (-8, 2, 23), "grime")
    g.recolor_box((-18, -11, 8), (-13, -10, 12), "tape_grey")


def _clean_wall() -> VoxelGrid:
    g = VoxelGrid()
    _add_low_av_credenza(g)
    _add_subwoofer_towers(g)
    _add_panoramic_holo_screen(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "holo_entertainment_wall",
        CATEGORY,
        _clean_wall(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
