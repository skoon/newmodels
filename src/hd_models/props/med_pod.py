"""Cyberpunk HD Street-Doc Surgical Bio-Pod: 1 x 2 world cells (0.88 x 1.76 m).

High-detail cybernetic trauma & Ripperdoc scanner bed with sloped armored
chassis, padded diagnostic berth, cylindrical scanner gantry arch with glowing
surgical arrays, side vitals console, and rear coolant cylinders.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 2)

WEAR_RULES = hd_wear_rules(
    {
        "tech_white": ("grime", "rust"),
        "tech_grey": ("grime", "rust"),
        "steel_dark": ("rust",),
        "vend_panel": ("grime",),
        "seat_red": ("grime",),
    },
    stain_count=30,
    stain_radius=(2, 3),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"tech_white", "tech_grey", "steel_dark"}),
)


def _add_chassis_and_mattress(g: VoxelGrid) -> None:
    # Heavy rubber/steel floor skid base (x=-13..12, y=-29..29, z=0..3)
    g.fill_box((-13, -29, 0), (12, 29, 3), "vend_base")
    g.recolor_box((-13, -29, 3), (12, 29, 3), "steel_dark")

    # Main diagnostic bed pedestal (x=-11..10, y=-27..26, z=4..18)
    g.fill_box((-11, -27, 4), (10, 26, 18), "tech_white")
    # Sloped front foot-end nose (-Y)
    fill_ramp(g, (-11, -30, 4), (10, -25, 18), "y", "tech_white", ascending=True)
    # Side recessed armor channels & glowing cyan status strips
    for x in (-11, 10):
        g.recolor_box((x, -23, 7), (x, 22, 13), "steel_dark")
        g.recolor_box((x, -20, 10), (x, 18, 11), "neon_cyan")

    # Padded surgical mattress (x=-9..8, y=-25..21, z=19..21)
    g.fill_box((-9, -25, 19), (8, 21, 21), "seat_red")
    for y in range(-20, 18, 8):
        g.recolor_box((-8, y, 21), (7, y + 1, 21), "boot_black")
    # Raised angled headrest pillow at +Y (z=22..26)
    fill_ramp(g, (-7, 12, 22), (6, 21, 26), "y", "seat_red", ascending=True)
    g.recolor_box((-5, 15, 25), (4, 20, 26), "tech_grey")


def _add_scanner_gantry(g: VoxelGrid) -> None:
    # Cylindrical scanner canopy arch over upper torso/head (y=-2..24, z=19..46)
    fill_arch(g, (-13, -2, 16), (12, 24, 46), "x", "tech_white", thickness=3)
    # Exterior dark armor bands & chrome ribs across the scanner hood
    for y_band in (0, 10, 20):
        fill_arch(g, (-13, y_band, 16), (12, y_band + 2, 46), "x", "steel_dark", thickness=3)
    fill_arch(g, (-13, -2, 16), (12, -2, 46), "x", "chrome", thickness=2)

    # Interior glowing surgical scan ring & laser emitters inside the arch ceiling
    g.fill_box((-6, 1, 41), (5, 21, 42), "bezel")
    g.fill_box((-4, 3, 41), (3, 19, 41), "neon_cyan")
    g.fill_box((-1, 6, 41), (0, 16, 41), "laser_red")

    # Rear bulkhead housing & twin vertical cryo-coolant cylinders (y=24..30)
    g.fill_box((-11, 24, 4), (10, 29, 42), "tech_grey")
    g.recolor_box((-9, 29, 8), (8, 29, 38), "steel_dark")
    for cx, glow in ((-6.0, "neon_cyan"), (5.0, "neon_magenta")):
        fill_cylinder(g, (cx, 27.5), 8, 44, 2.8, "steel_dark", axis="z")
        fill_cylinder(g, (cx, 27.5), 14, 38, 2.5, glow, axis="z")
        fill_cylinder(g, (cx, 27.5), 25, 26, 2.9, "chrome", axis="z")


def _add_side_vitals_console(g: VoxelGrid) -> None:
    # Articulated side biomonitor arm & holo-screen on left side (-X: x=-15..-12)
    g.fill_box((-15, -14, 14), (-12, -6, 36), "steel_dark")
    g.fill_box((-15, -18, 32), (-12, -2, 44), "bezel")
    # Front-facing vitals screen (-Y face of console + top face)
    g.recolor_box((-14, -18, 34), (-13, -18, 42), "led_green")
    g.recolor_box((-15, -16, 35), (-15, -4, 42), "neon_cyan")
    g.recolor_box((-15, -14, 38), (-15, -6, 39), "laser_red")
    g.set((-14, -18, 43), "led_amber")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Rust & fluid stains around lower chassis and rear tanks
    g.recolor_box((-11, -18, 4), (-11, 6, 9), "rust")
    g.recolor_box((-8, 24, 6), (7, 29, 14), "grime")
    # Taped mattress tear
    g.recolor_box((-4, -14, 21), (3, -11, 21), "tape_grey")
    # Graffiti tag on scanner hood side
    for step in range(6):
        g.recolor_box(
            (12, 3 + step, 24 + (step % 3)),
            (12, 4 + step, 26 + (step % 3)),
            "graffiti_pink",
        )


def _clean_med_pod() -> VoxelGrid:
    g = VoxelGrid()
    _add_chassis_and_mattress(g)
    _add_scanner_gantry(g)
    _add_side_vitals_console(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "med_pod",
        CATEGORY,
        _clean_med_pod(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.85, -1.0, 0.55),
    )
