"""Cyberpunk HD Office — Server Credenza & Mainframe Wall: 2 x 1 cells (1.76 x 0.88 m).

Corporate office data-archive credenza and dual blade-server rack unit with
glazed server telemetry doors, blinking LED matrices, document lockboxes,
holo-projector clock, and overhead coolant manifolds.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "rack_black": ("grime",),
        "rack_panel": ("grime", "rust"),
        "steel_dark": ("rust", "grime"),
        "tech_grey": ("grime", "rust"),
        "wood_top": ("grime",),
    },
    stain_count=34,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"rack_panel", "steel_dark", "tech_grey"}),
)


def _add_server_tower(g: VoxelGrid) -> None:
    # Heavy rubber/steel floor base across whole 2x1 unit (x=-30..29, y=-11..15, z=0..3)
    g.fill_box((-30, -11, 0), (29, 15, 3), "vend_base")
    g.recolor_box((-30, -11, 3), (29, -11, 3), "steel_dark")

    # Left full-height blade server mainframe rack (x=-30..-3, y=-11..15, z=4..80)
    g.fill_box((-30, -11, 4), (-3, 15, 80), "rack_black")
    g.recolor_box((-30, -11, 4), (-28, 15, 80), "steel_dark")
    g.recolor_box((-5, -11, 4), (-3, 15, 80), "steel_dark")
    g.recolor_box((-30, -11, 77), (-3, 15, 80), "steel_dark")

    # Recessed server bay behind front glass trim
    g.fill_box((-27, -11, 8), (-6, -9, 75), "rack_panel")
    # 7 horizontal blade-server modules with blinking LED telemetry
    for idx, z0 in enumerate(range(10, 72, 9)):
        g.fill_box((-26, -12, z0), (-7, -11, z0 + 6), "bezel")
        g.recolor_box((-25, -12, z0 + 1), (-12, -12, z0 + 2), "steel_dark")
        led_a = "led_green" if idx % 2 == 0 else "neon_cyan"
        led_b = "led_amber" if idx % 3 == 0 else "neon_magenta"
        for lx in range(-24, -13, 3):
            g.set((lx, -12, z0 + 4), led_a)
        g.recolor_box((-10, -12, z0 + 2), (-8, -12, z0 + 4), led_b)

    # Vertical cyan light pipes flanking the server blades
    g.fill_box((-27, -12, 10), (-27, -12, 73), "neon_cyan")
    g.fill_box((-6, -12, 10), (-6, -12, 73), "neon_cyan")


def _add_archive_credenza(g: VoxelGrid) -> None:
    # Right side office credenza & encrypted filing safe (x=-2..29, y=-11..15, z=4..36)
    g.fill_box((-2, -11, 4), (29, 15, 36), "tech_grey")
    g.fill_box((-2, -12, 35), (29, 15, 37), "wood_top")

    # Twin encrypted safe doors with biometric status bars
    for x0, x1 in ((0, 12), (15, 27)):
        g.fill_box((x0, -12, 7), (x1, -11, 32), "rack_panel")
        g.fill_box((x0 + 2, -13, 18), (x0 + 3, -12, 24), "chrome")
        g.set((x0 + 2, -13, 26), "led_green")

    # Desktop 3D holo-printer / document terminal on credenza top (x=2..25, z=38..54)
    g.fill_box((2, -7, 38), (24, 11, 43), "steel_dark")
    g.fill_box((4, -5, 44), (22, 9, 54), "vend_glass")
    # Glowing wireframe hologram cube inside the printer hood
    g.fill_box((10, -1, 46), (16, 5, 51), "neon_magenta")
    g.fill_box((2, -7, 54), (24, 11, 56), "steel_dark")
    g.recolor_box((5, -7, 55), (21, -7, 55), "neon_cyan")

    # Upper wall-mounted data ticker & overhead coolant pipes (x=-2..29, y=6..15, z=62..78)
    g.fill_box((0, 7, 62), (28, 15, 78), "bezel")
    g.fill_box((2, 7, 65), (26, 7, 75), "neon_cyan")
    g.recolor_box((4, 7, 69), (18, 7, 72), "neon_yellow")
    fill_cylinder(g, (11.0, 59.0), -3, 28, 1.5, "pipe_steel", axis="x")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Overheated red warning blade & dead LEDs in server rack
    g.recolor_box((-24, -12, 37), (-8, -12, 41), "laser_red")
    g.recolor_box((-27, -12, 50), (-27, -12, 73), "neon_cyan_off")
    # Rust & grime along credenza doors and coolant pipe
    g.recolor_box((0, -12, 7), (12, -11, 16), "rust")
    g.recolor_box((14, -12, 35), (26, 6, 37), "grime")
    g.recolor_box((4, 7, 65), (12, 7, 75), "tape_grey")


def _clean_credenza() -> VoxelGrid:
    g = VoxelGrid()
    _add_server_tower(g)
    _add_archive_credenza(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "office_server_cred",
        CATEGORY,
        _clean_credenza(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
