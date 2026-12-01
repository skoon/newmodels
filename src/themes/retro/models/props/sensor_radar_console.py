"""Orbital radar console: Space-Corp pedestal with rotating rooftop dish, sweeping scope arm & pulsing LEDs."""

from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo(
    "sensor_radar_console",
    "station",
    "props",
    footprint_cells=(1, 1),
    rig="readout",
    lights=(LightSpec("light_scope", PALETTE["crt_green"].hex, 1.6, 3.2),),
)
MARKERS = (Marker("light_scope", (0.0, -18.0, 44.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())

PIVOTS = {
    "body": (0.0, 0.0, 0.0),
    "sweep_radar": (-0.5, -13.5, 44.5),
    "rotor_dish": (-0.5, 2.5, 64.0),
    "pulse_leds_a": (-16.0, -15.0, 44.0),
    "pulse_leds_b": (15.0, -15.0, 44.0),
}
PARENTS = {
    "body": None,
    "sweep_radar": "body",
    "rotor_dish": "body",
    "pulse_leds_a": "body",
    "pulse_leds_b": "body",
}


def _body() -> VoxelGrid:
    g = VoxelGrid()
    # Base pedestal & sloped control deck
    g.fill_box((-20, -14, 0), (19, 14, 4), "corp_teal")
    g.fill_box((-18, -12, 5), (17, 13, 25), "corp_cream")
    g.recolor_box((-18, -12, 5), (17, -12, 25), "corp_teal")
    # Sloped lower keyboard deck
    for y in range(-18, -11):
        top_z = 24 + (y + 18) // 2
        g.fill_box((-20, y, 22), (19, y, top_z), "corp_cream")
    for x in range(-16, 16, 4):
        g.set((x, -16, 26), "bezel")
        g.set((x + 1, -14, 27), "corp_orange")
    # Upper radar scope housing (z=28..60)
    g.fill_box((-22, -14, 28), (21, 14, 60), "corp_cream")
    g.recolor_box((-22, -14, 28), (-20, 14, 60), "corp_teal")
    g.recolor_box((19, -14, 28), (21, 14, 60), "corp_teal")
    # Recessed circular radar scope face (y=-14..-12 cleared, back at y=-11)
    fill_cylinder(g, (-0.5, 44.5), -14, -12, 12.0, "bezel", axis="y")
    g.clear_box((-13, -14, 32), (12, -12, 57))
    fill_cylinder(g, (-0.5, 44.5), -11, -11, 11.0, "crt_green_dim", axis="y")
    # Crosshair ticks on scope backplane
    for d in (-9, -8, 7, 8):
        g.set((-1 + d, -11, 44), "crt_green")
        g.set((-1, -11, 44 + d), "crt_green")
    # Short mast collar on top (z=61..63, rotor_dish starts at z=64)
    fill_cylinder(g, (-0.5, 2.5), 61, 63, 3.0, "corp_chrome")
    return g


def _sweep_radar() -> VoxelGrid:
    # Radial sweep arm in front of scope backplane (y=-13, zero overlap with y=-11 backplane)
    g = VoxelGrid()
    g.fill_box((-1, -13, 44), (0, -13, 45), "crt_green")
    for dz in range(1, 10):
        g.set((0, -13, 44 + dz), "crt_green")
    g.set((0, -13, 53), "led_cyan")
    return g


def _rotor_dish() -> VoxelGrid:
    # Asymmetric parabolic scanner dish at z=64..82 so rotation is unmistakable
    g = VoxelGrid()
    g.fill_box((-1, 2, 64), (0, 3, 68), "corp_chrome")
    for dy in range(-5, 6):
        z_curve = 69 + (dy * dy) // 5
        g.fill_box((-7, 2 + dy, z_curve), (6, 2 + dy, z_curve + 1), "corp_cream")
    g.recolor_box((-7, -3, 74), (6, -3, 75), "corp_orange")
    g.recolor_box((-7, 7, 74), (6, 7, 75), "corp_orange")
    # Feed horn pointing forward/up
    g.fill_box((-1, -4, 72), (0, 1, 79), "corp_chrome")
    g.set((-1, -5, 80), "led_amber")
    return g


def _pulse_bank(x0: int, keys: tuple[str, ...]) -> VoxelGrid:
    g = VoxelGrid()
    for i, z in enumerate((38, 42, 46, 50)):
        g.fill_box((x0, -15, z), (x0 + 1, -15, z + 1), keys[i % len(keys)])
    return g


def build_parts() -> dict[str, VoxelGrid]:
    return {
        "body": _body(),
        "sweep_radar": _sweep_radar(),
        "rotor_dish": _rotor_dish(),
        "pulse_leds_a": _pulse_bank(-17, ("led_amber", "led_green")),
        "pulse_leds_b": _pulse_bank(14, ("led_red", "led_cyan")),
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
