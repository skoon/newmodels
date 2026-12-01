"""Station doctor: a long white lab coat open over a dark suit, and a red-cross shoulder plate."""

from themes.retro.templates.hd_body import CHARACTER_WEAR, Outfit, build_body, humanoid_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("station_doctor", "station", "characters", rig="humanoid")
# the suit slot is the coat; the dark under-suit shows at the shins and down the open front
OUTFIT = Outfit("suit_white", "suit_white", "rubber", "suit_white", "glass_dark", skin="skin_dark", hair="hair_dark")


def _under_suit(body: dict[str, VoxelGrid]) -> None:
    """The coat ends at the knees: dark suit on the shins, and a dark shirt down the open coat front."""
    body["shin_r"].recolor_box((-8, -4, 6), (-2, 3, 13), "suit_dark")
    body["shin_l"].recolor_box((1, -4, 6), (7, 3, 13), "suit_dark")
    body["torso"].recolor_box((-2, -6, 36), (1, -6, 51), "suit_dark")
    body["pelvis"].recolor_box((-1, -5, 26), (0, -5, 33), "suit_dark")


def _shoulder_plate(arm_r: VoxelGrid) -> None:
    """A hull_dark plate on the outer right shoulder with a medical_red cross."""
    face = -16
    arm_r.fill_box((face, -3, 43), (face, 2, 51), "hull_dark")
    arm_r.recolor_box((face, -1, 44), (face, 0, 50), "medical_red")
    arm_r.recolor_box((face, -3, 46), (face, 2, 47), "medical_red")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _under_suit(body)
    _shoulder_plate(body["arm_r"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR)
