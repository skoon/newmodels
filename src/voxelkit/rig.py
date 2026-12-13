"""Engine-agnostic skeleton and skin binding descriptions for voxel models."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

Vec3 = tuple[float, float, float]


@dataclass(frozen=True)
class Bone:
    """A single bone in model voxel space; scaled by ``ModelSpec.voxel_size`` on build."""

    name: str
    head: Vec3
    tail: Vec3
    parent: str | None = None
    align_z: Vec3 = (0.0, -1.0, 0.0)


@dataclass(frozen=True)
class RigSpec:
    """An armature hierarchy paired with explicit ``(part_name, bone_name)`` bindings."""

    name: str
    bones: tuple[Bone, ...]
    part_bindings: tuple[tuple[str, str], ...]

    def bone_names(self) -> tuple[str, ...]:
        return tuple(bone.name for bone in self.bones)

    def binding_map(self) -> dict[str, str]:
        return dict(self.part_bindings)


def _scale_vec(vec: Vec3, scale: float) -> Vec3:
    return (vec[0] * scale, vec[1] * scale, vec[2] * scale)


def validate_rig(rig: RigSpec, part_names: Iterable[str]) -> None:
    """Verify bone names, acyclic hierarchy, non-zero lengths, and complete part bindings."""
    if not rig.bones:
        raise ValueError(f"{rig.name} has no bones")

    bones_by_name: dict[str, Bone] = {}
    for bone in rig.bones:
        if bone.name in bones_by_name:
            raise ValueError(f"{rig.name} has duplicate bone {bone.name!r}")
        if bone.head == bone.tail:
            raise ValueError(f"{rig.name}: bone {bone.name!r} has zero length")
        bones_by_name[bone.name] = bone

    for bone in rig.bones:
        if bone.parent is not None and bone.parent not in bones_by_name:
            raise ValueError(f"{rig.name}: bone {bone.name!r} has unknown parent {bone.parent!r}")

    # Detect parent cycles cleanly using three-color traversal.
    state: dict[str, int] = {}
    for name in bones_by_name:
        if state.get(name, 0) == 2:
            continue
        cur: str | None = name
        while cur is not None:
            cur_state = state.get(cur, 0)
            if cur_state == 2:
                break
            if cur_state == 1:
                raise ValueError(f"{rig.name}: bone parent cycle involving {cur!r}")
            state[cur] = 1
            cur = bones_by_name[cur].parent
        # Mark visited chain as done.
        cur = name
        while cur is not None and state.get(cur) == 1:
            state[cur] = 2
            cur = bones_by_name[cur].parent

    expected_parts = set(part_names)
    seen_parts: set[str] = set()
    for part_name, bone_name in rig.part_bindings:
        if part_name in seen_parts:
            raise ValueError(f"{rig.name}: duplicate part binding for {part_name!r}")
        if part_name not in expected_parts:
            raise ValueError(f"{rig.name}: binding references unknown part {part_name!r}")
        if bone_name not in bones_by_name:
            raise ValueError(f"{rig.name}: binding references unknown bone {bone_name!r}")
        seen_parts.add(part_name)

    missing_parts = expected_parts - seen_parts
    if missing_parts:
        raise ValueError(f"{rig.name}: unbound parts {sorted(missing_parts)}")


def humanoid_rig(scale: float = 1.0, *, name: str = "humanoid") -> RigSpec:
    """Build the shared 11-bone rigid humanoid rig in voxel space scaled by ``scale``."""
    raw_bones = (
        ("root", (0.0, 0.0, 0.0), (0.0, 0.0, 4.0), None, (0.0, -1.0, 0.0)),
        ("torso", (0.0, 0.0, 11.0), (0.0, 0.0, 24.0), "root", (0.0, -1.0, 0.0)),
        ("head", (0.0, 0.0, 24.0), (0.0, 0.0, 32.0), "torso", (0.0, -1.0, 0.0)),
        ("upper_arm_R", (-5.5, 0.0, 22.0), (-5.5, 0.0, 17.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_arm_R", (-5.5, 0.0, 17.0), (-5.5, 0.0, 11.0), "upper_arm_R", (0.0, 1.0, 0.0)),
        ("upper_arm_L", (5.5, 0.0, 22.0), (5.5, 0.0, 17.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_arm_L", (5.5, 0.0, 17.0), (5.5, 0.0, 11.0), "upper_arm_L", (0.0, 1.0, 0.0)),
        ("upper_leg_R", (-2.5, 0.0, 11.0), (-2.5, 0.0, 5.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_leg_R", (-2.5, 0.0, 5.0), (-2.5, 0.0, 0.0), "upper_leg_R", (0.0, 1.0, 0.0)),
        ("upper_leg_L", (2.5, 0.0, 11.0), (2.5, 0.0, 5.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_leg_L", (2.5, 0.0, 5.0), (2.5, 0.0, 0.0), "upper_leg_L", (0.0, 1.0, 0.0)),
    )
    bones = tuple(
        Bone(
            name=bone_name,
            head=_scale_vec(head, scale),
            tail=_scale_vec(tail, scale),
            parent=parent,
            align_z=align_z,
        )
        for bone_name, head, tail, parent, align_z in raw_bones
    )
    bindings = tuple((bone.name, bone.name) for bone in bones[1:])
    return RigSpec(name=name, bones=bones, part_bindings=bindings)
