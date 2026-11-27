"""Soldier: orange armoured suit, boxy shoulder pads, lit chest plate, cyan dome, heavy backpack."""

from themes.retro import details
from themes.retro.palette import PALETTE
from themes.retro.templates.hd_body import (
    CHARACTER_WEAR,
    DOME_MARKER,
    Outfit,
    add_dome_helmet,
    build_body,
    humanoid_variants,
    mirror_part,
)
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "soldier",
    "shared",
    "characters",
    rig="humanoid",
    lights=(LightSpec("light_dome", PALETTE["dome_cyan"].hex, 0.8, 2.0),),
)
OUTFIT = Outfit("suit_orange", "hull_dark", "rubber", "rubber", "dome_cyan", skin="skin_mid")


def _shoulder_pad(arm: VoxelGrid) -> None:
    arm.fill_box((-16, -4, 46), (-11, 3, 52), "hull_dark")
    arm.fill_box((-16, -4, 52), (-11, 3, 52), "hull")


def _chest_plate(torso: VoxelGrid) -> None:
    torso.fill_box((-7, -7, 39), (6, -7, 49), "hull_dark")
    torso.fill_box((-6, -7, 40), (5, -7, 48), "hull")
    for x in (-4, 3):
        torso.set((x, -7, 46), "led_cyan")


def _backpack(torso: VoxelGrid) -> None:
    torso.fill_box((-8, 6, 36), (7, 11, 51), "hull_dark")
    for z in range(40, 50, 3):
        torso.fill_box((-6, 12, z), (5, 12, z), "subfloor")
        torso.fill_box((-6, 12, z + 1), (5, 12, z + 1), "hull_dark")
    torso.fill_box((-8, 12, 37), (7, 12, 39), "hull")
    details.hazard_stripes(torso, (-8, 12, 37), (7, 12, 39), period=4)


def _knee_plate(leg: VoxelGrid) -> None:
    leg.fill_box((-8, -5, 14), (-2, -5, 18), "hull_dark")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _shoulder_pad(body["arm_r"])
    body["arm_l"] = mirror_part(body["arm_r"])
    _chest_plate(body["torso"])
    _backpack(body["torso"])
    _knee_plate(body["leg_r"])
    body["leg_l"] = mirror_part(body["leg_r"])
    add_dome_helmet(body["head"], OUTFIT.dome, OUTFIT.suit_accent)
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(DOME_MARKER,))
