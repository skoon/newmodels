"""Cyberpunk HD Bedroom — Capsule Smart-Bed: 2 x 2 world cells (1.76 x 1.76 m).

Recessed cyber-apartment sleeping pod featuring an arched acoustic canopy hood,
quilted mattress and dual pillows, headboard warm reading strip, side smart-alarm
console, storage drawers, and under-frame cyan neon mood lighting.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 2)

WEAR_RULES = hd_wear_rules(
    {
        "vend_body": ("grime", "rust"),
        "vend_panel": ("grime",),
        "steel_dark": ("rust",),
        "seat_red": ("grime",),
        "corp_white": ("grime",),
        "wood_top": ("grime",),
    },
    stain_count=36,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"vend_body", "vend_panel", "steel_dark"}),
)


def _add_bed_frame_and_drawers(g: VoxelGrid) -> None:
    # Recessed floor plinth with under-frame cyan glow strip (x=-22..29, y=-28..30, z=0..3)
    g.fill_box((-22, -28, 0), (29, 30, 3), "vend_base")
    g.recolor_box((-21, -28, 2), (28, -28, 2), "neon_cyan")
    g.recolor_box((-22, -26, 2), (-22, 28, 2), "neon_cyan")

    # Main platform bed deck (x=-24..30, y=-29..30, z=4..14)
    g.fill_box((-24, -29, 4), (30, 30, 14), "vend_body")
    g.recolor_box((-24, -29, 13), (30, 30, 14), "steel_dark")

    # Under-bed pull-out storage drawers on left (-X) and front (-Y)
    for y0 in (-22, -6):
        g.fill_box((-25, y0, 5), (-24, y0 + 12, 11), "vend_panel")
        g.fill_box((-25, y0 + 4, 8), (-25, y0 + 7, 9), "chrome")
    for x0 in (-16, 6):
        g.fill_box((x0, -30, 5), (x0 + 16, -29, 11), "vend_panel")
        g.fill_box((x0 + 6, -30, 8), (x0 + 9, -30, 9), "chrome")

    # Integrated left nightstand wing (x=-30..-24, y=8..30, z=0..22)
    g.fill_box((-30, 8, 0), (-24, 30, 22), "steel_dark")
    g.fill_box((-30, 8, 21), (-24, 30, 22), "wood_top")
    # Smart alarm clock & wireless charging pad on nightstand
    g.fill_box((-29, 14, 23), (-26, 22, 26), "bezel")
    g.recolor_box((-29, 15, 24), (-29, 21, 25), "neon_magenta")
    fill_cylinder(g, (-27.5, 10.5), 23, 27, 1.4, "neon_cyan", axis="z")


def _add_mattress_and_bedding(g: VoxelGrid) -> None:
    # Thick memory-foam mattress (x=-21..27, y=-27..25, z=15..20)
    g.fill_box((-21, -27, 15), (27, 25, 20), "corp_white")
    # Quilted crimson duvet covering lower two-thirds of the bed (y=-27..11)
    g.fill_box((-22, -28, 16), (28, 11, 21), "seat_red")
    # Duvet fold-back cuff & quilted ribs
    g.fill_box((-22, 8, 16), (28, 12, 22), "corp_white")
    for y_rib in range(-22, 6, 7):
        g.recolor_box((-21, y_rib, 21), (27, y_rib + 1, 21), "wood_dark")

    # Twin angled ergonomic pillows at headboard end (+Y: y=14..24, z=21..25)
    for x0, x1 in ((-18, 1), (5, 24)):
        fill_ramp(g, (x0, 14, 21), (x1, 24, 25), "y", "corp_white", ascending=True)
        g.recolor_box((x0 + 1, 16, 24), (x1 - 1, 23, 25), "tech_white")


def _add_canopy_hood_and_headboard(g: VoxelGrid) -> None:
    # Solid acoustic headboard bulkhead at +Y (x=-24..30, y=26..30, z=15..54)
    g.fill_box((-24, 26, 15), (30, 30, 54), "steel_dark")
    g.recolor_box((-21, 26, 22), (27, 26, 44), "vend_panel")
    # Warm headboard reading light bar + twin status LEDs
    g.fill_box((-16, 25, 36), (22, 26, 38), "bezel")
    g.recolor_box((-14, 25, 37), (20, 25, 37), "neon_yellow")
    g.set((-19, 26, 32), "led_green")
    g.set((25, 26, 32), "led_amber")

    # Arched capsule privacy canopy hood over the head of the bed (y=4..30, z=15..56)
    fill_arch(g, (-24, 4, 15), (30, 30, 56), "x", "vend_body", thickness=3)
    fill_arch(g, (-24, 4, 15), (30, 6, 56), "x", "steel_dark", thickness=3)
    # Glowing interior ceiling ambient strip inside the canopy arch
    g.fill_box((-8, 7, 51), (14, 24, 52), "neon_cyan")
    # Exterior side telemetry window & vents on canopy hood
    for x in (-24, 30):
        g.recolor_box((x, 10, 26), (x, 22, 36), "vend_glass")
        g.recolor_box((x, 10, 25), (x, 22, 25), "neon_magenta")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Stained mattress & duvet patches
    g.recolor_box((-12, -18, 21), (4, -6, 21), "grime")
    g.recolor_box((8, 16, 23), (18, 22, 25), "apron_stain")
    # Rust along lower bed frame & duct-taped canopy seam
    g.recolor_box((-24, -20, 4), (-24, 4, 12), "rust")
    g.recolor_box((14, 4, 46), (26, 8, 52), "tape_grey")
    # Graffiti tag on right canopy flank
    for step in range(8):
        g.recolor_box(
            (30, 10 + step, 16 + (step % 4)),
            (30, 11 + step, 18 + (step % 4)),
            "graffiti_pink",
        )


def _clean_bed() -> VoxelGrid:
    g = VoxelGrid()
    _add_bed_frame_and_drawers(g)
    _add_mattress_and_bedding(g)
    _add_canopy_hood_and_headboard(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "capsule_bed",
        CATEGORY,
        _clean_bed(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.52),
    )
