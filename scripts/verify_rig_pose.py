"""Verify armature rest pose, rigid skinning, and Euler XYZ axis directions in Blender.

Supports all character & monster rig types:
- ``humanoid`` (11 bones, 1.76 m)
- ``goblin`` (11 bones, 1.21 m)
- ``spider`` (11 bones, 8-leg arachnid)
- ``retro_humanoid`` / ``rust_walker`` (12 bones + optional bone-parented EMPTY markers)

Run with:
    blender --background --python-exit-code 1 --python scripts/verify_rig_pose.py -- <blend_files...>
"""

from __future__ import annotations

import math
import sys

import bpy
from mathutils import Vector

HUMANOID_BONES = (
    "root",
    "torso",
    "head",
    "upper_arm_R",
    "lower_arm_R",
    "upper_arm_L",
    "lower_arm_L",
    "upper_leg_R",
    "lower_leg_R",
    "upper_leg_L",
    "lower_leg_L",
)
SPIDER_BONES = (
    "root",
    "cephalothorax",
    "abdomen",
    "leg_R1",
    "leg_R2",
    "leg_R3",
    "leg_R4",
    "leg_L1",
    "leg_L2",
    "leg_L3",
    "leg_L4",
)
RETRO_BONES = (
    "root",
    "pelvis",
    "torso",
    "head",
    "arm_r",
    "forearm_r",
    "arm_l",
    "forearm_l",
    "leg_r",
    "shin_r",
    "leg_l",
    "shin_l",
)
TOL = 1e-4


def _parse_blend_paths(argv: list[str]) -> list[str]:
    if "--" not in argv:
        raise SystemExit("pass one or more .blend paths after '--'")
    paths = [arg for arg in argv[argv.index("--") + 1 :] if arg]
    if not paths:
        raise SystemExit("no .blend paths supplied after '--'")
    return paths


def _world_verts(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph) -> list[Vector]:
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    try:
        mat = eval_obj.matrix_world
        return [mat @ v.co for v in mesh.vertices]
    finally:
        eval_obj.to_mesh_clear()


def _sample_pairwise_distances(verts: list[Vector], count: int = 8) -> list[float]:
    step = max(1, len(verts) // count)
    sample = verts[::step][:count]
    dists: list[float] = []
    for i in range(len(sample)):
        for j in range(i + 1, len(sample)):
            dists.append((sample[i] - sample[j]).length)
    return dists


def _mean_coord(verts: list[Vector], axis: int) -> float:
    return sum(v[axis] for v in verts) / len(verts)


def _assert_rigid(
    path: str, part_name: str, obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph, rest_dists: dict[str, list[float]]
) -> list[Vector]:
    posed = _world_verts(obj, depsgraph)
    for d0, d1 in zip(rest_dists[part_name], _sample_pairwise_distances(posed)):
        assert math.isclose(d0, d1, abs_tol=TOL), f"{path}: {part_name} deformed non-rigidly"
    return posed


def _reset_pose(arm_obj: bpy.types.Object) -> None:
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()


def _verify_bones_and_setup(
    path: str, arm_obj: bpy.types.Object, expected_bones: tuple[str, ...]
) -> tuple[dict[str, bpy.types.Object], dict[str, bpy.types.Object], dict[str, list[Vector]], dict[str, list[float]], dict[str, float]]:
    meshes = {obj.name: obj for obj in arm_obj.children if obj.type == "MESH"}
    empties = {obj.name: obj for obj in arm_obj.children if obj.type == "EMPTY"}
    assert set(meshes) == set(expected_bones[1:]), f"{path}: unexpected meshes {sorted(meshes)}"
    assert set(arm_obj.pose.bones.keys()) == set(expected_bones), (
        f"{path}: pose bones mismatch {list(arm_obj.pose.bones.keys())}"
    )
    for name in expected_bones:
        pb = arm_obj.pose.bones[name]
        assert pb.rotation_mode == "XYZ", f"{path}: {name} rotation_mode={pb.rotation_mode!r}"

    _reset_pose(arm_obj)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    rest_verts = {name: _world_verts(obj, depsgraph) for name, obj in meshes.items()}
    rest_dists = {name: _sample_pairwise_distances(verts) for name, verts in rest_verts.items()}
    rest_mean_x = {name: _mean_coord(verts, 0) for name, verts in rest_verts.items()}
    return meshes, empties, rest_verts, rest_dists, rest_mean_x


def _assert_root_translation(
    path: str, arm_obj: bpy.types.Object, meshes: dict[str, bpy.types.Object], rest_mean_x: dict[str, float]
) -> None:
    _reset_pose(arm_obj)
    arm_obj.pose.bones["root"].location = (1.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, obj in meshes.items():
        posed = _world_verts(obj, depsgraph)
        delta_x = _mean_coord(posed, 0) - rest_mean_x[part_name]
        assert math.isclose(delta_x, 1.0, abs_tol=TOL), f"{path}: root moved {part_name} by {delta_x}"


def _verify_humanoid(path: str, arm_obj: bpy.types.Object) -> None:
    meshes, _, rest_verts, rest_dists, rest_mean_x = _verify_bones_and_setup(path, arm_obj, HUMANOID_BONES)
    expected_height = 1.21 if arm_obj.data.name == "goblin" else 1.76
    all_rest_z = [v.z for verts in rest_verts.values() for v in verts]
    min_z, max_z = min(all_rest_z), max(all_rest_z)
    assert math.isclose(min_z, 0.0, abs_tol=TOL), f"{path}: rest min_z={min_z}"
    assert math.isclose(max_z - min_z, expected_height, abs_tol=TOL), (
        f"{path}: rest height={max_z - min_z}, expected {expected_height}"
    )

    rest_mean_y = {name: _mean_coord(verts, 1) for name, verts in rest_verts.items()}

    arm_obj.pose.bones["upper_arm_R"].rotation_euler = (-0.7, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, min_swing in (("upper_arm_R", -0.01), ("lower_arm_R", -0.15)):
        posed = _assert_rigid(path, part_name, meshes[part_name], depsgraph, rest_dists)
        delta_y = _mean_coord(posed, 1) - rest_mean_y[part_name]
        assert delta_y < min_swing, f"{path}: {part_name} delta_y={delta_y}"

    _reset_pose(arm_obj)
    arm_obj.pose.bones["upper_leg_L"].rotation_euler = (-0.7, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, min_swing in (("upper_leg_L", -0.01), ("lower_leg_L", -0.15)):
        posed = _assert_rigid(path, part_name, meshes[part_name], depsgraph, rest_dists)
        delta_y = _mean_coord(posed, 1) - rest_mean_y[part_name]
        assert delta_y < min_swing, f"{path}: {part_name} delta_y={delta_y}"

    _reset_pose(arm_obj)
    arm_obj.pose.bones["torso"].rotation_euler = (0.4, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    posed_head = _assert_rigid(path, "head", meshes["head"], depsgraph, rest_dists)
    assert _mean_coord(posed_head, 1) - rest_mean_y["head"] < -0.1

    _assert_root_translation(path, arm_obj, meshes, rest_mean_x)


def _verify_spider(path: str, arm_obj: bpy.types.Object) -> None:
    meshes, _, rest_verts, rest_dists, rest_mean_x = _verify_bones_and_setup(path, arm_obj, SPIDER_BONES)
    min_z = min(v.z for verts in rest_verts.values() for v in verts)
    assert math.isclose(min_z, 0.0, abs_tol=TOL), f"{path}: spider rest min_z={min_z}"
    rest_mean_z = {name: _mean_coord(verts, 2) for name, verts in rest_verts.items()}

    # Positive X on leg_R1 (align_z=+Z, tail=-X) and leg_L1 (tail=+X)?
    # Check empirically that both front legs lift cleanly and rigidly; record observed Z signs.
    arm_obj.pose.bones["leg_R1"].rotation_euler = (0.5, 0.0, 0.0)
    arm_obj.pose.bones["leg_L1"].rotation_euler = (0.5, 0.0, 0.0)
    arm_obj.pose.bones["abdomen"].rotation_euler = (0.4, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name in ("leg_R1", "leg_L1"):
        posed = _assert_rigid(path, part_name, meshes[part_name], depsgraph, rest_dists)
        delta_z = _mean_coord(posed, 2) - rest_mean_z[part_name]
        assert delta_z > 0.05, f"{path}: {part_name} did not lift upward with +0.5 X (delta_z={delta_z})"
    _assert_rigid(path, "abdomen", meshes["abdomen"], depsgraph, rest_dists)

    _assert_root_translation(path, arm_obj, meshes, rest_mean_x)


def _verify_retro(path: str, arm_obj: bpy.types.Object) -> None:
    meshes, empties, rest_verts, rest_dists, rest_mean_x = _verify_bones_and_setup(path, arm_obj, RETRO_BONES)
    min_z = min(v.z for verts in rest_verts.values() for v in verts)
    assert math.isclose(min_z, 0.0, abs_tol=TOL), f"{path}: retro rest min_z={min_z}"
    rest_mean_y = {name: _mean_coord(verts, 1) for name, verts in rest_verts.items()}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    rest_marker_pos = {
        name: emp.evaluated_get(depsgraph).matrix_world.translation.copy()
        for name, emp in empties.items()
    }

    arm_obj.pose.bones["arm_r"].rotation_euler = (-0.7, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, min_swing in (("arm_r", -0.01), ("forearm_r", -0.15)):
        posed = _assert_rigid(path, part_name, meshes[part_name], depsgraph, rest_dists)
        assert _mean_coord(posed, 1) - rest_mean_y[part_name] < min_swing
    if "hand_r" in empties:
        hand_pos = empties["hand_r"].evaluated_get(depsgraph).matrix_world.translation
        assert hand_pos.y - rest_marker_pos["hand_r"].y < -0.15, f"{path}: hand_r marker did not swing with forearm_r"

    _reset_pose(arm_obj)
    arm_obj.pose.bones["leg_l"].rotation_euler = (-0.7, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, min_swing in (("leg_l", -0.01), ("shin_l", -0.15)):
        posed = _assert_rigid(path, part_name, meshes[part_name], depsgraph, rest_dists)
        assert _mean_coord(posed, 1) - rest_mean_y[part_name] < min_swing

    _reset_pose(arm_obj)
    arm_obj.pose.bones["torso"].rotation_euler = (0.4, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    posed_head = _assert_rigid(path, "head", meshes["head"], depsgraph, rest_dists)
    assert _mean_coord(posed_head, 1) - rest_mean_y["head"] < -0.1

    _assert_root_translation(path, arm_obj, meshes, rest_mean_x)


def verify_blend(path: str) -> None:
    bpy.ops.wm.open_mainfile(filepath=path)
    arms = [obj for obj in bpy.data.objects if obj.type == "ARMATURE"]
    assert len(arms) == 1, f"{path}: expected 1 armature, found {len(arms)}"
    arm_obj = arms[0]
    bone_names = set(arm_obj.pose.bones.keys())
    if "cephalothorax" in bone_names:
        _verify_spider(path, arm_obj)
    elif "pelvis" in bone_names:
        _verify_retro(path, arm_obj)
    else:
        _verify_humanoid(path, arm_obj)
    print(f"OK pose check: {path}")


def main() -> None:
    for path in _parse_blend_paths(sys.argv):
        verify_blend(path)


if __name__ == "__main__":
    main()
