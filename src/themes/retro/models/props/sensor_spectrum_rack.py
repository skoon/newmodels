"""Wall-mounted spectrum analyzer rack: oscillating 6-band equalizer bars & counter-rotating tape reels."""

from themes.retro.conventions import HALF_CELL
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec
from voxelkit.shapes import fill_cylinder

BACK = HALF_CELL - 1  # 31
FRONT = 12
INFO = AssetInfo(
    "sensor_spectrum_rack",
    "station",
    "props",
    footprint_cells=(1, 1),
    mount="wall",
    rig="readout",
    lights=(LightSpec("light_bars", PALETTE["led_cyan"].hex, 1.5, 3.0),),
)
MARKERS = (Marker("light_bars", (0.0, 8.0, 38.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())

BAR_XS = (-16, -10, -4, 2, 8, 14)  # each 3 voxels wide: x..x+2

PIVOTS = {
    "body": (0.0, 0.0, 0.0),
    "sweep_reel_l": (-10.5, 13.5, 68.5),
    "sweep_reel_r": (10.5, 13.5, 68.5),
    "pulse_diag": (0.0, 11.5, 53.5),
    **{f"bar_{i}": (float(x + 1), 13.5, 25.0) for i, x in enumerate(BAR_XS)},
}
PARENTS = {
    "body": None,
    "sweep_reel_l": "body",
    "sweep_reel_r": "body",
    "pulse_diag": "body",
    **{f"bar_{i}": "body" for i in range(len(BAR_XS))},
}


def _body() -> VoxelGrid:
    g = VoxelGrid()
    # Main cabinet flush to wall y=31
    g.fill_box((-24, FRONT, 0), (23, BACK, 84), "corp_cream")
    g.recolor_box((-24, FRONT, 0), (23, BACK, 3), "hull_dark")
    g.recolor_box((-24, FRONT, 4), (-22, BACK, 84), "corp_teal")
    g.recolor_box((21, FRONT, 4), (23, BACK, 84), "corp_teal")
    # Lower walnut switch panel
    g.recolor_box((-20, FRONT, 6), (19, FRONT, 20), "corp_walnut")
    for x in range(-16, 17, 5):
        g.fill_box((x, FRONT - 1, 11), (x + 2, FRONT - 1, 14), "corp_orange")
    # Recessed equalizer bay (y=12..14 cleared, backplate at y=15)
    g.clear_box((-19, FRONT, 24), (18, FRONT + 2, 49))
    g.recolor_box((-19, FRONT + 3, 24), (18, FRONT + 3, 49), "subfloor")
    # Divider strip
    g.recolor_box((-20, FRONT, 51), (19, FRONT, 56), "bezel")
    # Recessed upper tape-reel bay
    g.clear_box((-20, FRONT, 58), (19, FRONT + 2, 79))
    g.recolor_box((-20, FRONT + 3, 58), (19, FRONT + 3, 79), "bezel")
    return g


def _bar(x0: int, height: int) -> VoxelGrid:
    g = VoxelGrid()
    y = FRONT + 1  # inside recessed bay (y=13), zero overlap with body
    for dz in range(height):
        z = 25 + dz
        if dz < height // 2:
            key = "crt_green"
        elif dz < (height * 4) // 5:
            key = "led_amber"
        else:
            key = "led_cyan"
        g.fill_box((x0, y, z), (x0 + 2, y, z), key)
    return g


def _reel(cx: float) -> VoxelGrid:
    g = VoxelGrid()
    y = FRONT + 1
    fill_cylinder(g, (cx, 68.5), y, y, 7.5, "corp_chrome", axis="y")
    # Asymmetric spoke cutouts + orange tape rim so spin is visible
    for dx, dz in ((-3, 2), (3, -2), (0, -4)):
        g.set((round(cx) + dx, y, 68 + dz), "corp_orange")
    g.set((round(cx), y, 68), "led_amber")
    return g


def _pulse_diag() -> VoxelGrid:
    g = VoxelGrid()
    for i, x in enumerate(range(-16, 17, 4)):
        key = ("led_amber", "led_cyan", "led_green")[i % 3]
        g.fill_box((x, FRONT - 1, 53), (x + 1, FRONT - 1, 54), key)
    return g


def build_parts() -> dict[str, VoxelGrid]:
    heights = (20, 16, 22, 18, 21, 15)
    parts: dict[str, VoxelGrid] = {
        "body": _body(),
        "sweep_reel_l": _reel(-10.5),
        "sweep_reel_r": _reel(10.5),
        "pulse_diag": _pulse_diag(),
    }
    for i, (x0, h) in enumerate(zip(BAR_XS, heights)):
        parts[f"bar_{i}"] = _bar(x0, h)
    return parts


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
