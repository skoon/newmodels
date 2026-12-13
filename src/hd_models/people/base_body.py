"""Shared 2x HD body: ten rigid parts on the standard skeleton at 64 voxels tall.

At ``HD_VOXEL_SIZE_M = 0.0275`` m, 64 voxels equals 1.76 m (identical to 32
voxels at 0.055 m), and all part names, hierarchy, and real-world joint pivots
match ``models.people.base_body.SKELETON``.
"""

from hd_models.common import hd_spec
from models.people.base_body import Outfit
from voxelkit.animation import HUMANOID_DEFAULT_CLIPS, AnimationClip
from voxelkit.config import HD_DETAIL_FACTOR, PERSON_HEIGHT_VOXELS
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Part, Vec3
from voxelkit.rig import RigSpec, humanoid_rig

HD_PERSON_HEIGHT_VOXELS: int = PERSON_HEIGHT_VOXELS * HD_DETAIL_FACTOR  # 64
DEFAULT_PERSON_PREVIEW_DIR: Vec3 = (0.7, -1.0, 0.35)
HD_HUMANOID_RIG = humanoid_rig(float(HD_DETAIL_FACTOR))

DEPTH = (-4, 3)
FRONT = DEPTH[0]
BACK = DEPTH[1]
FACE = -6
HEAD_BACK = 5
ARM_X = {"R": -14, "L": 8}
LEG_X = {"R": -8, "L": 2}

# part name -> (pivot in HD voxel space, parent)
SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "torso": ((0.0, 0.0, 22.0), None),
    "head": ((0.0, 0.0, 48.0), "torso"),
    "upper_arm_R": ((-11.0, 0.0, 44.0), "torso"),
    "lower_arm_R": ((-11.0, 0.0, 34.0), "upper_arm_R"),
    "upper_arm_L": ((11.0, 0.0, 44.0), "torso"),
    "lower_arm_L": ((11.0, 0.0, 34.0), "upper_arm_L"),
    "upper_leg_R": ((-5.0, 0.0, 22.0), "torso"),
    "lower_leg_R": ((-5.0, 0.0, 10.0), "upper_leg_R"),
    "upper_leg_L": ((5.0, 0.0, 22.0), "torso"),
    "lower_leg_L": ((5.0, 0.0, 10.0), "upper_leg_L"),
}


def _head(outfit: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    # Cranium & face block (x=-8..7, y=-6..5, z=48..61)
    g.fill_box((-8, FACE, 48), (7, HEAD_BACK, 61), outfit.skin)
    # Tapered lower jaw corner bevels at z=48..49
    for x in (-8, 7):
        g.clear_box((x, FACE, 48), (x, FACE + 1, 49))
    # Subtle sculpted nose bridge on front of face
    g.fill_box((-1, FACE - 1, 52), (0, FACE - 1, 54), outfit.skin)
    # Crown / hair top (z=62..63)
    g.fill_box((-8, FACE, 62), (7, HEAD_BACK, 63), outfit.head_top)
    return g


def _torso(outfit: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    # Main chest & abdomen (x=-8..7, y=-4..3, z=26..44)
    g.fill_box((-8, FRONT, 26), (7, BACK, 44), outfit.torso)
    # Pelvis base (z=22..23) & belt (z=24..25)
    g.fill_box((-8, FRONT, 22), (7, BACK, 23), outfit.legs)
    g.fill_box((-8, FRONT, 24), (7, BACK, 25), outfit.belt)
    # Collar & neck (z=45..47)
    g.fill_box((-5, FRONT, 45), (4, BACK, 47), outfit.collar)
    g.fill_box((-3, -2, 45), (2, 1, 47), outfit.skin)
    return g


def _upper_arm(x0: int, key: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 34), (x0 + 5, BACK, 44), key)
    return g


def _lower_arm(x0: int, sleeve: str, hand: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 26), (x0 + 5, BACK, 33), sleeve)
    # Hand block (z=22..25), slightly trimmer in depth with front thumb contour
    g.fill_box((x0, FRONT, 22), (x0 + 5, BACK - 1, 25), hand)
    return g


def _upper_leg(x0: int, key: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 10), (x0 + 5, BACK, 21), key)
    return g


def _lower_leg(x0: int, legs: str, boots: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((x0, FRONT, 8), (x0 + 5, BACK, 9), legs)
    g.fill_box((x0, FRONT, 0), (x0 + 5, BACK, 7), boots)
    # Sculpted boot toe box extending 2 voxels forward (-Y)
    g.fill_box((x0, FRONT - 2, 0), (x0 + 5, FRONT - 1, 3), boots)
    g.clear_box((x0, FRONT - 2, 3), (x0, FRONT - 2, 3))
    g.clear_box((x0 + 5, FRONT - 2, 3), (x0 + 5, FRONT - 2, 3))
    return g


def build_body(outfit: Outfit) -> dict[str, VoxelGrid]:
    """Return one 2x HD grid per skeleton part, in model voxel space."""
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


def paint_eyes(head: VoxelGrid, eye_key: str = "eye_dark", *, sclera: str | None = "corp_white") -> None:
    """Paint 2x HD eyes at z=54..55 on the FACE plane."""
    if sclera is not None:
        head.recolor_box((-6, FACE, 54), (-3, FACE, 55), sclera)
        head.recolor_box((2, FACE, 54), (5, FACE, 55), sclera)
    head.recolor_box((-5, FACE, 54), (-4, FACE, 55), eye_key)
    head.recolor_box((3, FACE, 54), (4, FACE, 55), eye_key)


def paint_brows_and_mouth(
    head: VoxelGrid,
    brow_key: str,
    mouth_key: str,
) -> None:
    """Paint 2x HD eyebrows (z=57) and mouth line (z=50)."""
    head.recolor_box((-6, FACE, 57), (-3, FACE, 57), brow_key)
    head.recolor_box((2, FACE, 57), (5, FACE, 57), brow_key)
    head.recolor_box((-2, FACE, 50), (1, FACE, 50), mouth_key)


def assemble(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    preview_dir: Vec3 = DEFAULT_PERSON_PREVIEW_DIR,
    rig: RigSpec | None = HD_HUMANOID_RIG,
    animations: tuple[AnimationClip, ...] | None = None,
) -> ModelSpec:
    if grids.keys() != SKELETON.keys():
        raise ValueError(f"{name}: body parts do not match the HD skeleton")
    parts = tuple(
        Part(part_name, grids[part_name], pivot=pivot, parent=parent)
        for part_name, (pivot, parent) in SKELETON.items()
    )
    resolved_animations = (
        (HUMANOID_DEFAULT_CLIPS if rig is not None else ())
        if animations is None
        else animations
    )
    return hd_spec(
        name=name,
        category="people",
        parts=parts,
        preview_dir=preview_dir,
        rig=rig,
        animations=resolved_animations,
    )


__all__ = [
    "ARM_X",
    "BACK",
    "DEFAULT_PERSON_PREVIEW_DIR",
    "DEPTH",
    "FACE",
    "FRONT",
    "HD_HUMANOID_RIG",
    "HD_PERSON_HEIGHT_VOXELS",
    "HEAD_BACK",
    "LEG_X",
    "Outfit",
    "SKELETON",
    "assemble",
    "build_body",
    "paint_brows_and_mouth",
    "paint_eyes",
]
