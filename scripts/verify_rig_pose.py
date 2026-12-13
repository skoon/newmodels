"""Verify armature rest pose, rigid skinning, and Euler XYZ axis directions in Blender.

Run with:
    blender --background --python-exit-code 1 --python scripts/verify_rig_pose.py -- <blend_files...>
"""

from __future__ import annotations

import math
import sys

import bpy
from mathutils import Vector

EXPECTED_BONES = (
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
EXPECTED_HEIGHT_M = 1.76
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


def _reset_pose(arm_obj: bpy.types.Object) -> None:
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()


def verify_blend(path: str) -> None:
    bpy.ops.wm.open_mainfile(filepath=path)
    arms = [obj for obj in bpy.data.objects if obj.type == "ARMATURE"]
    assert len(arms) == 1, f"{path}: expected 1 armature, found {len(arms)}"
    arm_obj = arms[0]

    meshes = {obj.name: obj for obj in arm_obj.children if obj.type == "MESH"}
    expected_parts = set(EXPECTED_BONES[1:])
    assert set(meshes) == expected_parts, f"{path}: unexpected mesh children {sorted(meshes)}"

    assert tuple(arm_obj.pose.bones.keys()) == EXPECTED_BONES or set(arm_obj.pose.bones.keys()) == set(
        EXPECTED_BONES
    ), f"{path}: pose bones mismatch {list(arm_obj.pose.bones.keys())}"
    for name in EXPECTED_BONES:
        pb = arm_obj.pose.bones[name]
        assert pb.rotation_mode == "XYZ", f"{path}: {name} rotation_mode is {pb.rotation_mode!r}"

    _reset_pose(arm_obj)
    depsgraph = bpy.context.evaluated_depsgraph_get()

    rest_verts = {name: _world_verts(obj, depsgraph) for name, obj in meshes.items()}
    all_rest_z = [v.z for verts in rest_verts.values() for v in verts]
    min_z, max_z = min(all_rest_z), max(all_rest_z)
    assert math.isclose(min_z, 0.0, abs_tol=TOL), f"{path}: rest min_z={min_z}, expected 0.0"
    assert math.isclose(
        max_z - min_z, EXPECTED_HEIGHT_M, abs_tol=TOL
    ), f"{path}: rest height={max_z - min_z}, expected {EXPECTED_HEIGHT_M}"

    rest_dists = {name: _sample_pairwise_distances(verts) for name, verts in rest_verts.items()}
    rest_mean_y = {name: _mean_coord(verts, 1) for name, verts in rest_verts.items()}
    rest_mean_x = {name: _mean_coord(verts, 0) for name, verts in rest_verts.items()}

    # 1) Negative X on upper_arm_R swings arm + forearm forward (-Y) rigidly.
    arm_obj.pose.bones["upper_arm_R"].rotation_euler = (-0.7, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, min_swing in (("upper_arm_R", -0.01), ("lower_arm_R", -0.15)):
        posed = _world_verts(meshes[part_name], depsgraph)
        for d0, d1 in zip(rest_dists[part_name], _sample_pairwise_distances(posed)):
            assert math.isclose(d0, d1, abs_tol=TOL), f"{path}: {part_name} deformed non-rigidly"
        delta_y = _mean_coord(posed, 1) - rest_mean_y[part_name]
        assert delta_y < min_swing, f"{path}: {part_name} did not swing forward (-Y): delta_y={delta_y}"

    # 2) Negative X on upper_leg_L swings thigh + shin forward (-Y) rigidly.
    _reset_pose(arm_obj)
    arm_obj.pose.bones["upper_leg_L"].rotation_euler = (-0.7, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, min_swing in (("upper_leg_L", -0.01), ("lower_leg_L", -0.15)):
        posed = _world_verts(meshes[part_name], depsgraph)
        for d0, d1 in zip(rest_dists[part_name], _sample_pairwise_distances(posed)):
            assert math.isclose(d0, d1, abs_tol=TOL), f"{path}: {part_name} deformed non-rigidly"
        delta_y = _mean_coord(posed, 1) - rest_mean_y[part_name]
        assert delta_y < min_swing, f"{path}: {part_name} did not swing forward (-Y): delta_y={delta_y}"

    # 3) Positive X on torso pitches head forward (-Y) rigidly.
    _reset_pose(arm_obj)
    arm_obj.pose.bones["torso"].rotation_euler = (0.4, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    posed_head = _world_verts(meshes["head"], depsgraph)
    for d0, d1 in zip(rest_dists["head"], _sample_pairwise_distances(posed_head)):
        assert math.isclose(d0, d1, abs_tol=TOL), f"{path}: head deformed non-rigidly"
    head_delta_y = _mean_coord(posed_head, 1) - rest_mean_y["head"]
    assert head_delta_y < -0.1, f"{path}: head did not pitch forward (-Y): delta_y={head_delta_y}"

    # 4) Root bone translation moves every mesh rigidly +1.0 m in X.
    _reset_pose(arm_obj)
    arm_obj.pose.bones["root"].location = (1.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_name, obj in meshes.items():
        posed = _world_verts(obj, depsgraph)
        delta_x = _mean_coord(posed, 0) - rest_mean_x[part_name]
        assert math.isclose(
            delta_x, 1.0, abs_tol=TOL
        ), f"{path}: root translation moved {part_name} by {delta_x}, expected 1.0"

    print(f"OK pose check: {path}")


def main() -> None:
    for path in _parse_blend_paths(sys.argv):
        verify_blend(path)


if __name__ == "__main__":
    main()
