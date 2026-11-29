"""Tulip-base holo telemetry podium with counter-rotating orbital rings, pulsing core & analog dial needle."""

from math import cos, sin, tau

from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec
from voxelkit.shapes import fill_cylinder, fill_sphere

INFO = AssetInfo(
    "sensor_holo_pedestal",
    "station",
    "props",
    footprint_cells=(1, 1),
    rig="readout",
    lights=(LightSpec("light_holo", PALETTE["dome_cyan"].hex, 1.8, 3.5),),
)
MARKERS = (Marker("light_holo", (0.0, 0.0, 60.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())

PIVOTS = {
    "body": (0.0, 0.0, 0.0),
    "rotor_ring_outer": (-0.5, -0.5, 60.0),
    "rotor_ring_inner": (-0.5, -0.5, 60.0),
    "pulse_core": (-0.5, -0.5, 60.0),
    "needle_flux": (-0.5, -15.5, 22.0),
}
PARENTS = {
    "body": None,
    "rotor_ring_outer": "body",
    "rotor_ring_inner": "body",
    "pulse_core": "body",
    "needle_flux": "body",
}


def _body() -> VoxelGrid:
    g = VoxelGrid()
    # Flared tulip base
    fill_cylinder(g, (-0.5, -0.5), 0, 2, 16.0, "corp_chrome")
    fill_cylinder(g, (-0.5, -0.5), 3, 8, 13.0, "corp_cream")
    # Stem & front analog gauge housing
    fill_cylinder(g, (-0.5, -0.5), 9, 31, 10.0, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 11, 13, 11.0, "corp_orange")
    # Front circular gauge bezel (y=-14..-11)
    fill_cylinder(g, (-0.5, 22.0), -14, -10, 6.0, "bezel", axis="y")
    fill_cylinder(g, (-0.5, 22.0), -14, -14, 4.5, "corp_cream", axis="y")
    # Upper flared console collar & emitter well
    fill_cylinder(g, (-0.5, -0.5), 32, 39, 17.0, "corp_teal")
    fill_cylinder(g, (-0.5, -0.5), 40, 42, 18.0, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 40, 42, 12.0, "subfloor")
    fill_cylinder(g, (-0.5, -0.5), 40, 41, 8.0, "led_cyan")
    # Keypad pips around front rim
    for x in (-10, -5, 4, 9):
        g.set((x, -16, 40), "led_amber")
    return g


def _ring(radius: float, z_mid: int, tilt_z: int, key: str, node_key: str) -> VoxelGrid:
    g = VoxelGrid()
    steps = 48
    for i in range(steps):
        ang = tau * i / steps
        x = round(-0.5 + radius * cos(ang))
        y = round(-0.5 + radius * sin(ang))
        z = z_mid + round(tilt_z * sin(ang))
        g.set((x, y, z), node_key if i % 12 == 0 else key)
    return g


def _pulse_core() -> VoxelGrid:
    g = VoxelGrid()
    fill_sphere(g, (-0.5, -0.5, 60.0), 3.6, "dome_cyan")
    return g


def _needle_flux() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-1, -15, 22), (0, -15, 26), "led_red")
    g.set((-1, -15, 22), "corp_orange")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    return {
        "body": _body(),
        "rotor_ring_outer": _ring(15.0, 60, 3, "dome_cyan", "led_cyan"),
        "rotor_ring_inner": _ring(9.5, 60, -2, "dome_amber", "led_amber"),
        "pulse_core": _pulse_core(),
        "needle_flux": _needle_flux(),
    }


def build() -> list[ModelSpec]:
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=True,
        pivots=PIVOTS,
        parents=PARENTS,
        markers=MARKERS,
        rules=RULES,
    )
