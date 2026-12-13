"""Engine-agnostic skeleton and skin binding descriptions for voxel models."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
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


def scale_rig(rig: RigSpec, factor: float) -> RigSpec:
    """Return a copy of ``rig`` with every bone's head and tail scaled by ``factor``."""
    scaled_bones = tuple(
        Bone(
            name=bone.name,
            head=_scale_vec(bone.head, factor),
            tail=_scale_vec(bone.tail, factor),
            parent=bone.parent,
            align_z=bone.align_z,
        )
        for bone in rig.bones
    )
    return RigSpec(name=rig.name, bones=scaled_bones, part_bindings=rig.part_bindings)


def goblin_rig(*, name: str = "goblin") -> RigSpec:
    """Build the 11-bone rigid goblin rig in 2x HD voxel space (44 voxels tall)."""
    raw_bones = (
        ("root", (0.0, 0.0, 0.0), (0.0, 0.0, 6.0), None, (0.0, -1.0, 0.0)),
        ("torso", (0.0, 0.0, 14.0), (0.0, 0.0, 31.0), "root", (0.0, -1.0, 0.0)),
        ("head", (0.0, 0.0, 31.0), (0.0, 0.0, 44.0), "torso", (0.0, -1.0, 0.0)),
        ("upper_arm_R", (-8.0, 0.0, 29.0), (-8.0, 0.0, 21.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_arm_R", (-8.0, 0.0, 21.0), (-8.0, 0.0, 13.0), "upper_arm_R", (0.0, 1.0, 0.0)),
        ("upper_arm_L", (8.0, 0.0, 29.0), (8.0, 0.0, 21.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_arm_L", (8.0, 0.0, 21.0), (8.0, 0.0, 13.0), "upper_arm_L", (0.0, 1.0, 0.0)),
        ("upper_leg_R", (-4.0, 0.0, 14.0), (-4.0, 0.0, 7.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_leg_R", (-4.0, 0.0, 7.0), (-4.0, 0.0, 0.0), "upper_leg_R", (0.0, 1.0, 0.0)),
        ("upper_leg_L", (4.0, 0.0, 14.0), (4.0, 0.0, 7.0), "torso", (0.0, 1.0, 0.0)),
        ("lower_leg_L", (4.0, 0.0, 7.0), (4.0, 0.0, 0.0), "upper_leg_L", (0.0, 1.0, 0.0)),
    )
    bones = tuple(
        Bone(name=b, head=h, tail=t, parent=p, align_z=az)
        for b, h, t, p, az in raw_bones
    )
    bindings = tuple((bone.name, bone.name) for bone in bones[1:])
    return RigSpec(name=name, bones=bones, part_bindings=bindings)


def spider_rig(*, name: str = "spider") -> RigSpec:
    """Build the 11-bone rigid arachnid rig in 2x HD voxel space."""
    leg_bones = []
    for idx, y_hip in enumerate((-9.0, -6.0, -3.0, 0.0), start=1):
        leg_bones.append(
            Bone(
                name=f"leg_R{idx}",
                head=(-8.0, y_hip, 8.5),
                tail=(-18.0, y_hip, 8.5),
                parent="cephalothorax",
                align_z=(0.0, 0.0, 1.0),
            )
        )
    for idx, y_hip in enumerate((-9.0, -6.0, -3.0, 0.0), start=1):
        leg_bones.append(
            Bone(
                name=f"leg_L{idx}",
                head=(8.0, y_hip, 8.5),
                tail=(18.0, y_hip, 8.5),
                parent="cephalothorax",
                align_z=(0.0, 0.0, 1.0),
            )
        )
    bones = (
        Bone("root", (0.0, 0.0, 0.0), (0.0, 0.0, 6.0), parent=None, align_z=(0.0, -1.0, 0.0)),
        Bone("cephalothorax", (0.0, -4.0, 8.0), (0.0, -12.0, 8.0), parent="root", align_z=(0.0, 0.0, 1.0)),
        Bone("abdomen", (0.0, 3.0, 9.0), (0.0, 21.0, 12.0), parent="cephalothorax", align_z=(0.0, 0.0, 1.0)),
        *leg_bones,
    )
    bindings = tuple((bone.name, bone.name) for bone in bones[1:])
    return RigSpec(name=name, bones=bones, part_bindings=bindings)


def retro_humanoid_rig(
    pivots: Mapping[str, Vec3],
    *,
    height_z: float = 64.0,
    hand_z: float = 28.0,
    name: str = "retro_humanoid",
) -> RigSpec:
    """Build the 12-bone rigid Retro humanoid rig (root + pelvis/torso/head + 8 limb segments)."""
    head_p = pivots["head"]
    bones = (
        Bone("root", (0.0, 0.0, 0.0), (0.0, 0.0, 8.0), parent=None, align_z=(0.0, -1.0, 0.0)),
        Bone("pelvis", pivots["pelvis"], pivots["torso"], parent="root", align_z=(0.0, -1.0, 0.0)),
        Bone("torso", pivots["torso"], head_p, parent="pelvis", align_z=(0.0, -1.0, 0.0)),
        Bone("head", head_p, (head_p[0], head_p[1], height_z), parent="torso", align_z=(0.0, -1.0, 0.0)),
        Bone("arm_r", pivots["arm_r"], pivots["forearm_r"], parent="torso", align_z=(0.0, 1.0, 0.0)),
        Bone(
            "forearm_r",
            pivots["forearm_r"],
            (pivots["forearm_r"][0], pivots["forearm_r"][1], hand_z),
            parent="arm_r",
            align_z=(0.0, 1.0, 0.0),
        ),
        Bone("arm_l", pivots["arm_l"], pivots["forearm_l"], parent="torso", align_z=(0.0, 1.0, 0.0)),
        Bone(
            "forearm_l",
            pivots["forearm_l"],
            (pivots["forearm_l"][0], pivots["forearm_l"][1], hand_z),
            parent="arm_l",
            align_z=(0.0, 1.0, 0.0),
        ),
        Bone("leg_r", pivots["leg_r"], pivots["shin_r"], parent="pelvis", align_z=(0.0, 1.0, 0.0)),
        Bone(
            "shin_r",
            pivots["shin_r"],
            (pivots["shin_r"][0], pivots["shin_r"][1], 0.0),
            parent="leg_r",
            align_z=(0.0, 1.0, 0.0),
        ),
        Bone("leg_l", pivots["leg_l"], pivots["shin_l"], parent="pelvis", align_z=(0.0, 1.0, 0.0)),
        Bone(
            "shin_l",
            pivots["shin_l"],
            (pivots["shin_l"][0], pivots["shin_l"][1], 0.0),
            parent="leg_l",
            align_z=(0.0, 1.0, 0.0),
        ),
    )
    bindings = tuple((bone.name, bone.name) for bone in bones[1:])
    return RigSpec(name=name, bones=bones, part_bindings=bindings)
