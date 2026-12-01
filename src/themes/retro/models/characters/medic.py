"""Medic: white suit with teal trims, green dome, red cross on the left shoulder, injector med-pack."""

from themes.retro.palette import PALETTE
from themes.retro.templates.hd_body import (
    CHARACTER_WEAR,
    DOME_MARKER,
    Outfit,
    add_dome_helmet,
    build_body,
    humanoid_variants,
)
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "medic",
    "shared",
    "characters",
    rig="humanoid",
    lights=(LightSpec("light_dome", PALETTE["dome_green"].hex, 0.8, 2.0),),
)
OUTFIT = Outfit("suit_white", "suit_teal", "suit_teal", "suit_white", "dome_green", skin="skin_light")


def _shoulder_cross(arm_l: VoxelGrid) -> None:
    """A red cross on the outer face of the left upper arm (+X side)."""
    face = 14
    arm_l.recolor_box((face, -1, 42), (face, 0, 48), "medical_red")
    arm_l.recolor_box((face, -3, 44), (face, 2, 46), "medical_red")


def _med_pack(torso: VoxelGrid) -> None:
    torso.fill_box((-7, 6, 37), (6, 11, 50), "suit_white")
    torso.fill_box((-7, 6, 37), (6, 11, 38), "suit_teal")
    torso.fill_box((-1, 12, 41), (0, 12, 47), "medical_red")
    torso.fill_box((-3, 12, 43), (2, 12, 45), "medical_red")
    for x0 in (-9, 7):  # injector arms rising from both sides of the pack
        torso.fill_box((x0, 8, 44), (x0 + 1, 9, 50), "steel")
        torso.fill_box((x0, 8, 51), (x0 + 1, 9, 54), "toxin_green")
        torso.fill_box((x0, 8, 55), (x0 + 1, 9, 55), "steel_dark")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _shoulder_cross(body["arm_l"])
    _med_pack(body["torso"])
    add_dome_helmet(body["head"], OUTFIT.dome, OUTFIT.suit_accent)
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(DOME_MARKER,))
