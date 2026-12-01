"""Derelict survivor scientist: torn white lab coat to the knees, cracked cyan dome and handheld lantern."""

from themes.retro.templates.hd_body import CHARACTER_WEAR, Outfit, add_dome_helmet, build_body, humanoid_variants
from themes.retro.templates.survivor_gear import LANTERN_LIGHT, LANTERN_MARKER, add_lantern, crack_dome, tear_suit
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "survivor_scientist",
    "derelict",
    "characters",
    rig="humanoid",
    lights=(LANTERN_LIGHT,),
)
OUTFIT = Outfit("suit_white", "hull_dark", "rubber", "hull_dark", "dome_cyan", skin="skin_dark", hair="hair_dark")

_TEARS = (
    ("torso", (4, -6, 38), (8, -6, 43)),
    ("pelvis", (-7, -5, 27), (-4, -5, 31)),
    ("arm_l", (12, -3, 41), (15, 0, 45)),
    ("leg_l", (3, -4, 16), (6, -2, 20)),
)


def _under_suit(body: dict[str, VoxelGrid]) -> None:
    body["shin_r"].recolor_box((-8, -4, 6), (-2, 3, 13), "suit_dark")
    body["shin_l"].recolor_box((1, -4, 6), (7, 3, 13), "suit_dark")
    body["torso"].recolor_box((-2, -6, 36), (1, -6, 51), "suit_dark")
    body["pelvis"].recolor_box((-1, -5, 26), (0, -5, 33), "suit_dark")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _under_suit(body)
    tear_suit("survivor_scientist", body, _TEARS)
    add_dome_helmet(body["head"], "dome_cyan", "hull_dark")
    crack_dome("survivor_scientist", body["head"], "dome_cyan")
    add_lantern(body["forearm_l"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(LANTERN_MARKER,))
