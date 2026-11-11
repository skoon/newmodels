"""Cryo-stasis pod: upright hibernation chamber with pressurized glass hatch and glowing blue stasis field."""

from themes.scifi.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Floor mounting ring (z=0..1, x=-6..5, y=-5..5)
    g.fill_box((-6, -5, 0), (5, 5, 1), "hull_dark")
    g.recolor_box((-6, -5, 0), (5, 5, 0), "carbon_black")

    # Upright pod rear shell (z=2..21, x=-6..5, y=0..5)
    g.fill_box((-6, 0, 2), (5, 5, 21), "hull_white")
    g.recolor_box((-5, 1, 2), (4, 4, 20), "hull_grey")

    # Pod side pillars (z=2..21)
    g.fill_box((-6, -4, 2), (-5, 0, 21), "hull_white")
    g.fill_box((4, -4, 2), (5, 0, 21), "hull_white")

    # Curved top ceiling cap (z=21..22)
    g.fill_box((-6, -4, 21), (5, 5, 22), "hull_white")

    # Interior glowing blue stasis field (z=3..19, y=0..3)
    g.fill_box((-3, 0, 3), (2, 2, 19), "shield_energy_blue")

    # Front glass observation window (z=5..18, y=-4)
    g.fill_box((-4, -4, 5), (3, -4, 18), "glass_cyan")

    # Diagnostic status console on left pod pillar
    g.fill_box((-6, -4, 11), (-5, -4, 13), "terminal_green")

    return furniture_variants("cryo_stasis_pod", g, DEFAULT_WEAR_RULES)
