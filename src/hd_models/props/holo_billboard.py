"""Cyberpunk HD Holographic Transit Billboard & Data Kiosk: 2 x 1 cells (1.76 x 0.88 m).

Heavy street-level armored terminal with twin net-access kiosks at pedestrian
height and a cantilevered upper holographic projector frame displaying glowing
multi-layer neon graphics.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, hollow_grid, mirror_x, stamp

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "steel_dark": ("rust", "grime"),
        "vend_body": ("grime", "rust"),
        "vend_panel": ("grime",),
        "tech_grey": ("grime", "rust"),
        "chrome": ("grime",),
    },
    stain_count=34,
    stain_radius=(2, 3),
    chip_chance=0.03,
    dead_chance=0.14,
    chip_keys=frozenset({"steel_dark", "vend_body", "tech_grey"}),
)


def _add_base_and_kiosks(g: VoxelGrid) -> None:
    half = VoxelGrid()
    # Heavy street plinth (x=0..29, y=-13..14, z=0..5)
    half.fill_box((0, -13, 0), (29, 14, 5), "vend_base")
    fill_ramp(half, (0, -14, 0), (29, -11, 5), "y", "steel_dark", ascending=True)
    half.recolor_box((27, -13, 0), (29, 14, 5), "steel_dark")

    # Outer cylindrical hydraulic support column (x=23..28)
    fill_cylinder(half, (25.0, 2.0), 6, 94, 3.0, "steel_dark", axis="z")
    for z_ring in (10, 30, 54, 78, 92):
        fill_cylinder(half, (25.0, 2.0), z_ring, z_ring + 2, 3.6, "chrome", axis="z")

    # Lower pedestrian terminal body (x=0..21, y=-8..10, z=6..54)
    half.fill_box((0, -8, 6), (21, 10, 54), "vend_body")
    half.recolor_box((0, -8, 6), (21, 10, 9), "steel_dark")
    # Sloped keyboard/wrist deck (y=-12..-8, z=28..32)
    fill_ramp(half, (2, -12, 28), (19, -8, 32), "y", "steel_dark", ascending=True)
    half.recolor_box((4, -11, 31), (17, -9, 32), "key_grey")

    # Recessed touchscreen kiosk terminal on front (-Y)
    half.fill_box((3, -9, 34), (18, -7, 50), "bezel")
    half.fill_box((5, -9, 36), (16, -9, 48), "neon_cyan")
    # UI bars on screen
    half.recolor_box((7, -9, 44), (14, -9, 45), "tech_white")
    half.recolor_box((7, -9, 40), (12, -9, 41), "neon_magenta")
    # Card reader slot & status LEDs
    half.fill_box((19, -9, 36), (20, -8, 43), "rack_black")
    half.set((19, -9, 41), "led_green")
    half.set((19, -9, 38), "led_amber")

    # Lower cooling louver grille on front skirt (z=12..24)
    half.fill_box((4, -8, 12), (17, -8, 24), "vend_panel")
    for z in range(14, 24, 2):
        half.recolor_box((6, -8, z), (15, -8, z), "rack_black")

    full = mirror_x(half, axis_x=0.0)
    stamp(g, full)

    # Central divider pillar between the two pedestrian terminals
    g.fill_box((-2, -9, 6), (1, 10, 56), "steel_dark")
    g.fill_box((-1, -9, 12), (0, -9, 50), "neon_magenta")


def _add_upper_holo_frame(g: VoxelGrid) -> None:
    # Cantilevered upper projector frame (x=-27..26, y=-10..8, z=56..102)
    g.fill_box((-27, -6, 56), (26, 8, 60), "steel_dark")
    g.fill_box((-27, -6, 98), (26, 8, 102), "steel_dark")
    # Arched top crown over the projector
    fill_arch(g, (-27, -7, 94), (26, 8, 104), "x", "tech_grey", thickness=3)

    # Dark glass holographic projection field (x=-22..21, y=-4..2, z=61..97)
    g.fill_box((-22, -4, 61), (21, 2, 97), "vend_glass")
    # Emitter bars top and bottom
    g.fill_box((-21, -5, 61), (20, -4, 62), "neon_cyan")
    g.fill_box((-21, -5, 96), (20, -4, 97), "neon_cyan")

    # Multi-layer 3D hologram floating on the front plane (y=-6..-5)
    # Glowing magenta cyber-sun / ring
    fill_cylinder(g, (-8.0, 80.0), -5, -5, 9.0, "neon_magenta", axis="y")
    fill_cylinder(g, (-8.0, 80.0), -5, -5, 6.2, "vend_glass", axis="y")
    fill_cylinder(g, (-8.0, 80.0), -6, -5, 3.0, "neon_yellow", axis="y")

    # Cyan holographic skyline / data bars on right side of display
    for idx, (x0, h) in enumerate(((4, 74), (8, 84), (12, 91), (16, 79))):
        key = "neon_cyan" if idx % 2 == 0 else "neon_magenta"
        g.fill_box((x0, -6, 65), (x0 + 2, -5, h), key)
    # Bottom ticker bar
    g.fill_box((-18, -6, 65), (0, -5, 67), "neon_yellow")

    # Rear power transformer box & cable conduits (+Y)
    g.fill_box((-14, 10, 14), (13, 14, 48), "tech_grey")
    g.recolor_box((-12, 14, 18), (11, 14, 44), "steel_dark")
    for x in (-8, 0, 8):
        fill_cylinder(g, (float(x), 11.0), 48, 96, 1.2, "pipe_steel", axis="z")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Graffiti slash across lower right terminal
    for step in range(9):
        g.recolor_box(
            (6 + step, -8, 12 + (step % 4)),
            (7 + step, -8, 15 + (step % 4)),
            "graffiti_pink",
        )
    # Rust streaks down left hydraulic column
    g.recolor_box((-28, -1, 12), (-23, 5, 42), "rust")
    # Dead/flickering hologram bar & cracked left kiosk screen corner
    g.recolor_box((12, -6, 80), (14, -5, 91), "neon_cyan_off")
    g.recolor_box((-17, -9, 44), (-11, -9, 48), "neon_cyan_off")
    g.recolor_box((-20, -12, 29), (-13, -10, 32), "tape_grey")


def _clean_billboard() -> VoxelGrid:
    g = VoxelGrid()
    _add_base_and_kiosks(g)
    _add_upper_holo_frame(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "holo_billboard",
        CATEGORY,
        _clean_billboard(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
