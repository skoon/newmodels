"""Shared blocky body: ten rigid parts on one skeleton, colored by an Outfit.

Characters face -Y, so their right side is -X and left side is +X.
Feet rest on z=0 and the body is centered on x=0, y=0. Archetypes add
their own details on top of the grids returned by build_body().
"""

from dataclasses import dataclass

from voxelkit.animation import HUMANOID_DEFAULT_CLIPS, AnimationClip
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Part, Vec3
from voxelkit.rig import RigSpec, humanoid_rig

HUMANOID_RIG = humanoid_rig(1.0)

DEPTH = (-2, 1)
FRONT = DEPTH[0]
BACK = DEPTH[1]
FACE = -3
ARM_X = {"R": -7, "L": 4}
LEG_X = {"R": -4, "L": 1}

# part name -> (pivot, parent)
SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "torso": ((0.0, 0.0, 11.0), None),
    "head": ((0.0, 0.0, 24.0), "torso"),
    "upper_arm_R": ((-5.5, 0.0, 22.0), "torso"),
    "lower_arm_R": ((-5.5, 0.0, 17.0), "upper_arm_R"),
    "upper_arm_L": ((5.5, 0.0, 22.0), "torso"),
    "lower_arm_L": ((5.5, 0.0, 17.0), "upper_arm_L"),
    "upper_leg_R": ((-2.5, 0.0, 11.0), "torso"),
    "lower_leg_R": ((-2.5, 0.0, 5.0), "upper_leg_R"),
    "upper_leg_L": ((2.5, 0.0, 11.0), "torso"),
    "lower_leg_L": ((2.5, 0.0, 5.0), "upper_leg_L"),
}


@dataclass(frozen=True)
class Outfit:
    """Palette key for each body region."""

    skin: str
    head_top: str
    collar: str
    torso: str
    belt: str
    legs: str
    boots: str
    upper_arm_R: str
    lower_arm_R: str
    hand_R: str
    upper_arm_L: str
    lower_arm_L: str
    hand_L: str


def _head(outfit: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-4, FACE, 24), (3, 2, 30), outfit.skin)
    g.fill_box((-4, FACE, 31), (3, 2, 31), outfit.head_top)
    return g


def _torso(outfit: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-4, FRONT, 13), (3, BACK, 22), outfit.torso)
    g.fill_box((-4, FRONT, 11), (3, BACK, 11), outfit.legs)
    g.fill_box((-4, FRONT, 12), (3, BACK, 12), outfit.belt)
    g.fill_box((-2, FRONT, 23), (1, BACK, 23), outfit.collar)
    g.fill_box((-1, -1, 23), (0, 0, 23), outfit.skin)
    return g


def _upper_arm(x0: int, key: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 17), (x0 + 2, BACK, 22), key)
    return g


def _lower_arm(x0: int, sleeve: str, hand: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 13), (x0 + 2, BACK, 16), sleeve)
    g.fill_box((x0, FRONT, 11), (x0 + 2, BACK, 12), hand)
    return g


def _upper_leg(x0: int, key: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 5), (x0 + 2, BACK, 10), key)
    return g


def _lower_leg(x0: int, legs: str, boots: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 4), (x0 + 2, BACK, 4), legs)
    g.fill_box((x0, FRONT, 0), (x0 + 2, BACK, 3), boots)
    g.fill_box((x0, FRONT - 1, 0), (x0 + 2, FRONT - 1, 1), boots)
    return g


def build_body(outfit: Outfit) -> dict[str, VoxelGrid]:
    """One grid per skeleton part, in model voxel space."""
    return {
        "torso": _torso(outfit),
        "head": _head(outfit),
        "upper_arm_R": _upper_arm(ARM_X["R"], outfit.upper_arm_R),
        "lower_arm_R": _lower_arm(ARM_X["R"], outfit.lower_arm_R, outfit.hand_R),
        "upper_arm_L": _upper_arm(ARM_X["L"], outfit.upper_arm_L),
        "lower_arm_L": _lower_arm(ARM_X["L"], outfit.lower_arm_L, outfit.hand_L),
        "upper_leg_R": _upper_leg(LEG_X["R"], outfit.legs),
        "lower_leg_R": _lower_leg(LEG_X["R"], outfit.legs, outfit.boots),
        "upper_leg_L": _upper_leg(LEG_X["L"], outfit.legs),
        "lower_leg_L": _lower_leg(LEG_X["L"], outfit.legs, outfit.boots),
    }


def assemble(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    rig: RigSpec | None = HUMANOID_RIG,
    animations: tuple[AnimationClip, ...] | None = None,
) -> ModelSpec:
    if grids.keys() != SKELETON.keys():
        raise ValueError(f"{name}: body parts do not match the skeleton")
    parts = tuple(
        Part(part_name, grids[part_name], pivot=pivot, parent=parent)
        for part_name, (pivot, parent) in SKELETON.items()
    )
    resolved_animations = (
        (HUMANOID_DEFAULT_CLIPS if rig is not None else ())
        if animations is None
        else animations
    )
    return ModelSpec(
        name=name,
        category="people",
        parts=parts,
        rig=rig,
        animations=resolved_animations,
    )
