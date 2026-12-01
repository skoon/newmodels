"""Derelict survivor pilot: torn teal flight jacket, comms headset on cracked green dome and handheld lantern."""

from themes.retro.templates.hd_body import CHARACTER_WEAR, Outfit, add_dome_helmet, build_body, humanoid_variants
from themes.retro.templates.survivor_gear import LANTERN_LIGHT, LANTERN_MARKER, add_lantern, crack_dome, tear_suit
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "survivor_pilot",
    "derelict",
    "characters",
    rig="humanoid",
    lights=(LANTERN_LIGHT,),
)
OUTFIT = Outfit("corp_teal", "hull_dark", "rubber", "hull_dark", "dome_green", skin="skin_light", hair="hair_dark")

_TEARS = (
    ("torso", (-8, -6, 38), (-4, -6, 43)),
    ("arm_r", (-15, -3, 41), (-12, 0, 45)),
    ("leg_r", (-7, -4, 16), (-4, -2, 21)),
    ("shin_l", (2, -4, 7), (6, 0, 11)),
)


def _flight_jacket(body: dict[str, VoxelGrid]) -> None:
    body["torso"].recolor_box((-4, -6, 48), (3, -6, 51), "rust_dark")
    body["arm_l"].recolor_box((15, -2, 44), (15, 1, 48), "corp_orange")


def _headset(head: VoxelGrid) -> None:
    for x0, x1 in ((-10, -9), (9, 10)):
        head.fill_box((x0, -2, 56), (x1, 1, 60), "bezel")
    head.fill_box((-10, -1, 61), (-10, 0, 66), "steel")
    head.fill_box((9, -1, 61), (9, 0, 66), "steel")
    head.fill_box((-9, -1, 67), (8, 0, 67), "steel")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _flight_jacket(body)
    tear_suit("survivor_pilot", body, _TEARS)
    add_dome_helmet(body["head"], "dome_green", "hull_dark")
    crack_dome("survivor_pilot", body["head"], "dome_green")
    _headset(body["head"])
    add_lantern(body["forearm_l"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(LANTERN_MARKER,))
