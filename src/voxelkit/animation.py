"""Engine-agnostic keyframe animation clips and procedural humanoid locomotion."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

from voxelkit.rig import RigSpec, Vec3

HUMANOID_HIP_Z_M = 0.605
HUMANOID_THIGH_LEN_M = 0.330
HUMANOID_SHIN_LEN_M = 0.275

IDLE_FPS = 30
IDLE_FRAME_END = 120

WALK_FPS = 30
WALK_FRAME_END = 28
WALK_STRIDE_M = 1.00
WALK_GROUND_SPEED_MPS = WALK_STRIDE_M / (WALK_FRAME_END / WALK_FPS)


@dataclass(frozen=True)
class BoneKeyframe:
    """Single-frame bone-local pose in metres and Euler ``'XYZ'`` radians."""

    location: Vec3 | None = None
    rotation_euler: Vec3 | None = None


@dataclass(frozen=True)
class AnimationClip:
    """Named clip of per-bone frame samples baked at a fixed frame rate."""

    name: str
    fps: int
    frame_end: int
    loop: bool
    ground_speed_mps: float | None
    tracks: Mapping[str, tuple[BoneKeyframe, ...]]

    @property
    def duration_s(self) -> float:
        return self.frame_end / self.fps


def validate_clip(clip: AnimationClip, rig: RigSpec) -> None:
    """Verify clip metadata, bone targets, loop closure, and in-place root constraints."""
    if not clip.name:
        raise ValueError("animation clip name must be non-empty")
    if clip.fps <= 0:
        raise ValueError(f"{clip.name}: fps must be positive, got {clip.fps}")
    if clip.frame_end <= 0:
        raise ValueError(f"{clip.name}: frame_end must be positive, got {clip.frame_end}")
    if not clip.tracks:
        raise ValueError(f"{clip.name}: clip has no bone tracks")

    valid_bones = set(rig.bone_names())
    expected_frames = clip.frame_end + 1
    for bone_name, frames in clip.tracks.items():
        if bone_name not in valid_bones:
            raise ValueError(f"{clip.name}: unknown bone {bone_name!r} for rig {rig.name!r}")
        if len(frames) != expected_frames:
            raise ValueError(
                f"{clip.name}/{bone_name}: expected {expected_frames} frames, got {len(frames)}"
            )
        if clip.loop and frames[0] != frames[-1]:
            raise ValueError(f"{clip.name}/{bone_name}: looping clip first and last frame differ")

    root_track = clip.tracks.get("root")
    if root_track is not None:
        for idx, kf in enumerate(root_track):
            if kf.location is not None and (kf.location[0] != 0.0 or kf.location[2] != 0.0):
                raise ValueError(
                    f"{clip.name}/root frame {idx}: horizontal root translation {kf.location} not allowed"
                )


def solve_leg_ik(
    y_foot: float,
    z_foot: float,
    z_hip: float,
    l1: float = HUMANOID_THIGH_LEN_M,
    l2: float = HUMANOID_SHIN_LEN_M,
) -> tuple[float, float]:
    """Solve planar 2-bone leg IK returning ``(upper_leg_x, lower_leg_x)`` in radians."""
    h = z_hip - z_foot
    d2 = y_foot * y_foot + h * h
    cos_k = max(-1.0, min(1.0, (d2 - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)))
    theta2 = math.acos(cos_k)
    phi = math.atan2(y_foot, h)
    beta = math.atan2(l2 * math.sin(theta2), l1 + l2 * math.cos(theta2))
    theta1 = phi - beta
    return (theta1, theta2)


def leg_foot_position(
    upper_x: float,
    lower_x: float,
    z_hip: float,
    l1: float = HUMANOID_THIGH_LEN_M,
    l2: float = HUMANOID_SHIN_LEN_M,
) -> tuple[float, float]:
    """Compute ankle/sole point ``(y, z)`` in model space for given leg X angles."""
    y = l1 * math.sin(upper_x) + l2 * math.sin(upper_x + lower_x)
    z = z_hip - l1 * math.cos(upper_x) - l2 * math.cos(upper_x + lower_x)
    return (y, z)


def humanoid_idle_clip() -> AnimationClip:
    """Build a 4 s looping breathing idle clip at 30 fps with planted feet."""
    tracks: dict[str, list[BoneKeyframe]] = {
        name: []
        for name in (
            "torso",
            "head",
            "upper_arm_R",
            "lower_arm_R",
            "upper_arm_L",
            "lower_arm_L",
            "upper_leg_R",
            "upper_leg_L",
        )
    }

    for frame in range(IDLE_FRAME_END + 1):
        u = 0.0 if frame == IDLE_FRAME_END else frame / IDLE_FRAME_END
        breath = 0.5 * (1.0 - math.cos(4.0 * math.pi * u))
        torso_x = math.radians(1.5) * breath
        head_y = math.radians(3.0) * math.sin(2.0 * math.pi * u)
        arm_pitch = -math.radians(1.5) * breath
        arm_abduct = math.radians(4.5 + 1.5 * breath)
        elbow_x = -math.radians(4.0 + 1.0 * breath)

        tracks["torso"].append(BoneKeyframe(rotation_euler=(torso_x, 0.0, 0.0)))
        tracks["head"].append(BoneKeyframe(rotation_euler=(-0.8 * torso_x, head_y, 0.0)))
        tracks["upper_leg_R"].append(BoneKeyframe(rotation_euler=(-torso_x, 0.0, 0.0)))
        tracks["upper_leg_L"].append(BoneKeyframe(rotation_euler=(-torso_x, 0.0, 0.0)))
        tracks["upper_arm_R"].append(BoneKeyframe(rotation_euler=(arm_pitch, 0.0, arm_abduct)))
        tracks["upper_arm_L"].append(BoneKeyframe(rotation_euler=(arm_pitch, 0.0, -arm_abduct)))
        tracks["lower_arm_R"].append(BoneKeyframe(rotation_euler=(elbow_x, 0.0, 0.0)))
        tracks["lower_arm_L"].append(BoneKeyframe(rotation_euler=(elbow_x, 0.0, 0.0)))

    return AnimationClip(
        name="idle",
        fps=IDLE_FPS,
        frame_end=IDLE_FRAME_END,
        loop=True,
        ground_speed_mps=None,
        tracks={k: tuple(v) for k, v in tracks.items()},
    )


def _walk_foot_target(phase: float) -> tuple[float, float]:
    """Return desired ankle target ``(y, z)`` in model space for cycle ``phase in [0, 1)``."""
    half_stride = 0.25
    if phase <= 0.5:
        return (-half_stride + WALK_STRIDE_M * phase, 0.0)
    swing_u = (phase - 0.5) * 2.0
    return (
        half_stride * math.cos(math.pi * swing_u) - 0.10 * math.sin(math.pi * swing_u),
        0.26 * math.sin(math.pi * swing_u),
    )


def humanoid_walk_clip() -> AnimationClip:
    """Build a 28-frame (0.9333 s at 30 fps) in-place two-step walk loop."""
    tracks: dict[str, list[BoneKeyframe]] = {
        name: []
        for name in (
            "root",
            "upper_arm_R",
            "lower_arm_R",
            "upper_arm_L",
            "lower_arm_L",
            "upper_leg_R",
            "lower_leg_R",
            "upper_leg_L",
            "lower_leg_L",
        )
    }

    arm_abduct = math.radians(5.0)
    for frame in range(WALK_FRAME_END + 1):
        u = 0.0 if frame == WALK_FRAME_END else frame / WALK_FRAME_END
        dz = -0.028 * (1.0 + math.cos(4.0 * math.pi * u))
        z_hip = HUMANOID_HIP_Z_M + dz

        # Root local +Y maps to world +Z; local X and Z stay 0.0.
        tracks["root"].append(BoneKeyframe(location=(0.0, dz, 0.0)))

        ul_x, ll_x = solve_leg_ik(*_walk_foot_target(u), z_hip)
        phase_r = (u + 0.5) % 1.0
        ur_x, lr_x = solve_leg_ik(*_walk_foot_target(phase_r), z_hip)

        tracks["upper_leg_L"].append(BoneKeyframe(rotation_euler=(ul_x, 0.0, 0.0)))
        tracks["lower_leg_L"].append(BoneKeyframe(rotation_euler=(ll_x, 0.0, 0.0)))
        tracks["upper_leg_R"].append(BoneKeyframe(rotation_euler=(ur_x, 0.0, 0.0)))
        tracks["lower_leg_R"].append(BoneKeyframe(rotation_euler=(lr_x, 0.0, 0.0)))

        swing = math.cos(2.0 * math.pi * u)
        tracks["upper_arm_L"].append(
            BoneKeyframe(rotation_euler=(math.radians(24.0) * swing, 0.0, -arm_abduct))
        )
        tracks["upper_arm_R"].append(
            BoneKeyframe(rotation_euler=(-math.radians(24.0) * swing, 0.0, arm_abduct))
        )
        tracks["lower_arm_L"].append(
            BoneKeyframe(rotation_euler=(-math.radians(14.0 - 10.0 * swing), 0.0, 0.0))
        )
        tracks["lower_arm_R"].append(
            BoneKeyframe(rotation_euler=(-math.radians(14.0 + 10.0 * swing), 0.0, 0.0))
        )

    return AnimationClip(
        name="walk",
        fps=WALK_FPS,
        frame_end=WALK_FRAME_END,
        loop=True,
        ground_speed_mps=WALK_GROUND_SPEED_MPS,
        tracks={k: tuple(v) for k, v in tracks.items()},
    )


HUMANOID_DEFAULT_CLIPS: tuple[AnimationClip, ...] = (
    humanoid_idle_clip(),
    humanoid_walk_clip(),
)
