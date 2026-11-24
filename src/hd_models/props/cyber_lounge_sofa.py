"""Cyberpunk HD Living Room — Cyber Lounge Sofa: 2 x 1 world cells (1.76 x 0.88 m).

Deep-tufted crimson synth-leather three-seater sofa backed onto the +Y cell edge,
featuring chrome tubular bolster rails, integrated armrest smart-consoles with
glowing drink warmers, throw pillows, and an under-chassis magenta neon strip.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "seat_red": ("grime",),
        "steel_dark": ("rust", "grime"),
        "rack_black": ("grime",),
        "wood_dark": ("grime",),
        "chrome": ("grime",),
    },
    stain_count=32,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"seat_red", "steel_dark", "wood_dark"}),
)


def _add_chassis_and_neon_base(g: VoxelGrid) -> None:
    # Sleek recessed steel skid base (x=-29..28, y=-11..15, z=0..3)
    g.fill_box((-29, -11, 0), (28, 15, 3), "vend_base")
    for x0 in (-29, -2, 25):
        g.fill_box((x0, -12, 0), (x0 + 3, 15, 3), "steel_dark")
    # Under-sofa ambient magenta neon mood strip
    g.fill_box((-24, -11, 1), (-3, -11, 2), "neon_magenta")
    g.fill_box((2, -11, 1), (23, -11, 2), "neon_magenta")

    # Main lower sofa deck & back frame (x=-30..29, y=-12..15, z=4..11)
    g.fill_box((-30, -12, 4), (29, 15, 11), "steel_dark")
    g.recolor_box((-28, -12, 6), (27, -12, 9), "wood_dark")


def _add_cushions_and_backrest(g: VoxelGrid) -> None:
    # 3 deep tufted seat cushions (z=12..17, y=-12..8)
    for x0, x1 in ((-23, -9), (-7, 6), (8, 22)):
        g.fill_box((x0, -12, 12), (x1, 8, 17), "seat_red")
        # Tuft seams & front rounded pipings
        g.recolor_box((x0 + 2, -4, 17), (x1 - 2, -3, 17), "wood_dark")
        g.recolor_box((x0 + 2, 2, 17), (x1 - 2, 3, 17), "wood_dark")

    # Angled high backrest against +Y wall (y=7..15, z=18..36)
    g.fill_box((-24, 9, 18), (23, 15, 36), "seat_red")
    g.recolor_box((-24, 14, 18), (23, 15, 36), "steel_dark")
    for x0, x1 in ((-23, -9), (-7, 6), (8, 22)):
        fill_ramp(g, (x0, 6, 18), (x1, 10, 34), "y", "seat_red", ascending=True)
        g.recolor_box((x0 + 2, 7, 25), (x1 - 2, 8, 26), "wood_dark")

    # Cylindrical top headrest bolster bar across the back
    fill_cylinder(g, (11.5, 36.0), -24, 23, 2.5, "seat_red", axis="x")
    fill_cylinder(g, (11.5, 36.0), -26, -24, 2.6, "chrome", axis="x")
    fill_cylinder(g, (11.5, 36.0), 23, 25, 2.6, "chrome", axis="x")

    # Accent throw pillows in the left and right corners
    fill_ramp(g, (-22, 1, 18), (-14, 7, 25), "y", "hoodie_teal", ascending=True)
    fill_ramp(g, (13, 1, 18), (21, 7, 25), "y", "corp_navy", ascending=True)


def _add_smart_armrests(g: VoxelGrid) -> None:
    # Wide armored armrests on left (-X) and right (+X) with built-in touchpads
    for x0, x1 in ((-30, -24), (23, 29)):
        g.fill_box((x0, -12, 12), (x1, 15, 24), "steel_dark")
        g.fill_box((x0 + 1, -11, 24), (x1 - 1, 13, 25), "seat_red")
        # Exterior chrome bolster guard tube
        ext_x = x0 if x0 < 0 else x1
        fill_cylinder(g, (float(ext_x), 20.0), -11, 13, 1.2, "chrome", axis="y")

    # Left armrest: embedded glowing holo-remote touchpad
    g.fill_box((-29, -10, 24), (-25, -3, 25), "bezel")
    g.recolor_box((-28, -9, 25), (-26, -4, 25), "neon_cyan")
    # Right armrest: illuminated drink coaster & synth-whiskey tumbler
    fill_cylinder(g, (26.0, -7.0), 24, 25, 2.2, "neon_cyan", axis="z")
    fill_cylinder(g, (26.0, -7.0), 26, 29, 1.6, "led_amber", axis="z")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Duct-taped cushion slash & spilled drink stain on center seat
    g.recolor_box((-18, -10, 17), (-11, -5, 17), "tape_grey")
    g.recolor_box((-4, -8, 17), (5, 1, 17), "grime")
    # Rust on right armrest frame & burned-out left under-glow strip
    g.recolor_box((23, -12, 4), (29, 4, 14), "rust")
    g.recolor_box((-24, -11, 1), (-10, -11, 2), "neon_magenta_off")


def _clean_sofa() -> VoxelGrid:
    g = VoxelGrid()
    _add_chassis_and_neon_base(g)
    _add_cushions_and_backrest(g)
    _add_smart_armrests(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "cyber_lounge_sofa",
        CATEGORY,
        _clean_sofa(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
