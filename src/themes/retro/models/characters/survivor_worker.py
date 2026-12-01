"""Derelict survivor worker: ragged yellow coveralls, tool belt, cracked amber dome and handheld lantern."""

from themes.retro.templates.hd_body import CHARACTER_WEAR, Outfit, add_dome_helmet, build_body, humanoid_variants
from themes.retro.templates.survivor_gear import LANTERN_LIGHT, LANTERN_MARKER, add_lantern, crack_dome, tear_suit
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "survivor_worker",
    "derelict",
    "characters",
    rig="humanoid",
    lights=(LANTERN_LIGHT,),
)
OUTFIT = Outfit("suit_yellow", "hull_dark", "rubber", "hull_dark", "dome_amber", skin="skin_mid", hair="hair_dark")

_TEARS = (
    ("torso", (-9, -6, 39), (-5, -6, 44)),
    ("arm_r", (-15, -3, 42), (-12, 0, 46)),
    ("leg_r", (-8, -4, 18), (-4, -2, 22)),
    ("shin_l", (3, -4, 8), (6, 0, 12)),
)


def _tool_belt(pelvis: VoxelGrid) -> None:
    pelvis.recolor_box((-8, -5, 30), (7, 4, 31), "rust_dark")
    for x0 in (-7, 2):
        pelvis.fill_box((x0, -7, 26), (x0 + 4, -6, 31), "rust_dark")
        pelvis.fill_box((x0, -7, 30), (x0 + 4, -7, 31), "hull_dark")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _tool_belt(body["pelvis"])
    tear_suit("survivor_worker", body, _TEARS)
    add_dome_helmet(body["head"], "dome_amber", "hull_dark")
    crack_dome("survivor_worker", body["head"], "dome_amber")
    add_lantern(body["forearm_l"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(LANTERN_MARKER,))
