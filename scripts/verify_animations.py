"""Verify exported idle and walk animations against the full acceptance checklist.

Run inside Blender:
    blender --background --python-exit-code 1 --python scripts/verify_animations.py -- out/people/street_merc.blend ...
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from voxelkit.animation import IDLE_FPS, IDLE_FRAME_END, WALK_FPS, WALK_FRAME_END, WALK_GROUND_SPEED_MPS  # noqa: E402
from voxelkit.glb import accessor_elements, read_glb, validate_glb  # noqa: E402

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


def _mesh_world_verts(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph) -> list[Vector]:
    eval_obj = obj.evaluated_get(depsgraph)
    eval_mesh = eval_obj.to_mesh()
    try:
        mat = eval_obj.matrix_world
        return [mat @ v.co for v in eval_mesh.vertices]
    finally:
        eval_obj.to_mesh_clear()


def _loop_close_error(a: tuple[float, ...], b: tuple[float, ...], path: str) -> float:
    if path == "rotation":
        diff_pos = max(abs(x - y) for x, y in zip(a, b))
        diff_neg = max(abs(x + y) for x, y in zip(a, b))
        return min(diff_pos, diff_neg)
    return max(abs(x - y) for x, y in zip(a, b))


def _verify_glb(glb_path: Path) -> dict[str, str]:
    problems = validate_glb(glb_path)
    if problems:
        raise AssertionError(f"{glb_path}: validate_glb failed: {problems}")

    raw_text = glb_path.read_bytes()
    glb = read_glb(glb_path)
    if "animations" not in glb.document or raw_text.count(b'"animations"') < 1:
        raise AssertionError(f"{glb_path}: missing animations block")

    if sorted(glb.animation_names) != ["idle", "walk"]:
        raise AssertionError(f"{glb_path}: unexpected animations {glb.animation_names}")

    if not glb.skins:
        raise AssertionError(f"{glb_path}: missing glTF skin")
    joint_set = set(glb.skins[0]["joints"])
    joint_names = glb.skin_joint_names(0)
    if len(joint_names) != 11 or set(joint_names) != set(EXPECTED_BONES):
        raise AssertionError(f"{glb_path}: unexpected joints {joint_names}")

    root_node_idx = glb.skins[0]["joints"][joint_names.index("root")]
    summary: dict[str, str] = {}

    for anim in glb.animations:
        name = anim["name"]
        max_time = 0.0
        max_loop_err = 0.0
        for chan in anim["channels"]:
            target = chan["target"]
            path = target["path"]
            node_idx = target["node"]
            if node_idx not in joint_set:
                raise AssertionError(f"{glb_path}/{name}: non-joint node channel {node_idx}")
            if path == "scale":
                raise AssertionError(f"{glb_path}/{name}: unexpected scale channel")

            sampler = anim["samplers"][chan["sampler"]]
            times = [e[0] for e in accessor_elements(glb, sampler["input"])]
            vals = accessor_elements(glb, sampler["output"])
            max_time = max(max_time, times[-1])
            max_loop_err = max(max_loop_err, _loop_close_error(vals[0], vals[-1], path))

            if node_idx == root_node_idx and path == "translation":
                # In Y-up glTF space, XZ are horizontal and Y is vertical bob.
                xs = [abs(v[0]) for v in vals]
                zs = [abs(v[2]) for v in vals]
                ys = [v[1] for v in vals]
                if max(xs) > 1e-6 or max(zs) > 1e-6:
                    raise AssertionError(f"{glb_path}/{name}: GLB root XZ nonzero ({max(xs)}, {max(zs)})")
                if name == "idle" and max(abs(y) for y in ys) > 1e-6:
                    raise AssertionError(f"{glb_path}/idle: GLB root Y nonzero ({max(abs(y) for y in ys)})")
                if name == "walk" and max(abs(y) for y in ys) > 0.06 + 1e-6:
                    raise AssertionError(f"{glb_path}/walk: GLB root bob exceeds 6 cm ({max(abs(y) for y in ys)})")

        expected_dur = IDLE_FRAME_END / IDLE_FPS if name == "idle" else WALK_FRAME_END / WALK_FPS
        if abs(max_time - expected_dur) > 1e-4:
            raise AssertionError(f"{glb_path}/{name}: duration {max_time:.4f}s != {expected_dur:.4f}s")
        if max_loop_err > 1e-5:
            raise AssertionError(f"{glb_path}/{name}: loop mismatch {max_loop_err:.6f}")
        summary[name] = f"{max_time:.4f}s"

    return summary


def _set_action(arm: bpy.types.Object, action_name: str) -> None:
    action = bpy.data.actions[action_name]
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = action
    if action.slots:
        arm.animation_data.action_slot = action.slots[0]


def _verify_blend(blend_path: Path) -> dict[str, float]:
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene
    if scene.render.fps != IDLE_FPS:
        raise AssertionError(f"{blend_path}: fps={scene.render.fps}, expected {IDLE_FPS}")

    arms = [obj for obj in bpy.data.objects if obj.type == "ARMATURE"]
    if len(arms) != 1:
        raise AssertionError(f"{blend_path}: expected 1 armature, got {len(arms)}")
    arm = arms[0]
    if tuple(arm.scale) != (1.0, 1.0, 1.0):
        raise AssertionError(f"{blend_path}: armature scale {tuple(arm.scale)} != (1,1,1)")
    if tuple(arm.data.bones.keys()) != EXPECTED_BONES:
        raise AssertionError(f"{blend_path}: bone order {tuple(arm.data.bones.keys())}")
    if arm.animation_data is not None and arm.animation_data.action is not None:
        raise AssertionError(f"{blend_path}: rest scene should not have an active action")

    mesh_objs = {obj.name: obj for obj in arm.children if obj.type == "MESH"}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    all_rest_z = [
        v.z
        for obj in mesh_objs.values()
        for v in _mesh_world_verts(obj, depsgraph)
    ]
    min_rest_z = min(all_rest_z)
    max_rest_z = max(all_rest_z)
    if abs(min_rest_z) > 1e-5 or abs(max_rest_z - 1.76) > 1e-5:
        raise AssertionError(f"{blend_path}: rest height range [{min_rest_z:.5f}, {max_rest_z:.5f}]")

    # 1. Idle checks (frames 0..120)
    _set_action(arm, "idle")
    scene.frame_set(0)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    rest_foot_l = _mesh_world_verts(mesh_objs["lower_leg_L"], depsgraph)
    rest_foot_r = _mesh_world_verts(mesh_objs["lower_leg_R"], depsgraph)
    max_idle_foot_drift = 0.0
    max_head_tilt_deg = 0.0
    for f in range(IDLE_FRAME_END + 1):
        scene.frame_set(f)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        for ref, name in ((rest_foot_l, "lower_leg_L"), (rest_foot_r, "lower_leg_R")):
            cur = _mesh_world_verts(mesh_objs[name], depsgraph)
            drift = max((a - b).length for a, b in zip(cur, ref))
            max_idle_foot_drift = max(max_idle_foot_drift, drift)
        head_y = (arm.matrix_world @ arm.pose.bones["head"].matrix).col[1].to_3d().normalized()
        tilt_deg = math.degrees(head_y.angle(Vector((0.0, 0.0, 1.0))))
        max_head_tilt_deg = max(max_head_tilt_deg, tilt_deg)
        root_head = arm.matrix_world @ arm.pose.bones["root"].head
        if root_head.length > 1e-6:
            raise AssertionError(f"{blend_path}/idle frame {f}: root moved {tuple(root_head)}")

    if max_idle_foot_drift >= 0.0005:
        raise AssertionError(f"{blend_path}/idle: foot moved {max_idle_foot_drift:.5f} m")
    if max_head_tilt_deg >= 2.0:
        raise AssertionError(f"{blend_path}/idle: head tilted {max_head_tilt_deg:.2f} deg")

    # 2. Walk checks (frames 0..28)
    _set_action(arm, "walk")
    max_root_xz = 0.0
    max_root_bob = 0.0
    root_z_start = None
    root_z_end = None
    max_planted_drift = 0.0
    max_planted_z = 0.0

    for side, frames, bone_name in (
        ("L", range(0, 15), "lower_leg_L"),
        ("R", range(14, 29), "lower_leg_R"),
    ):
        ys = []
        for f in frames:
            scene.frame_set(f)
            depsgraph = bpy.context.evaluated_depsgraph_get()
            root_head = arm.matrix_world @ arm.pose.bones["root"].head
            max_root_xz = max(max_root_xz, abs(root_head.x), abs(root_head.y))
            max_root_bob = max(max_root_bob, abs(root_head.z))
            if f == 0:
                root_z_start = root_head.z
            if f == WALK_FRAME_END:
                root_z_end = root_head.z
            tail = arm.matrix_world @ arm.pose.bones[bone_name].tail
            ys.append(tail.y - WALK_GROUND_SPEED_MPS * (f / WALK_FPS))
            max_planted_z = max(max_planted_z, abs(tail.z))
        max_planted_drift = max(max_planted_drift, max(ys) - min(ys))

    if max_root_xz > 1e-6:
        raise AssertionError(f"{blend_path}/walk: horizontal root drift {max_root_xz:.6f} m")
    if max_root_bob > 0.06 + 1e-6:
        raise AssertionError(f"{blend_path}/walk: root bob {max_root_bob:.5f} m > 0.06 m")
    assert root_z_start is not None and root_z_end is not None
    if abs(root_z_start - root_z_end) > 1e-6:
        raise AssertionError(f"{blend_path}/walk: root loop mismatch {abs(root_z_start - root_z_end):.6f} m")
    if max_planted_drift >= 0.001 or max_planted_z >= 0.001:
        raise AssertionError(
            f"{blend_path}/walk: planted foot drift horiz={max_planted_drift:.5f} m vert={max_planted_z:.5f} m"
        )

    # Mid-swing clearance
    min_swing_clearance = float("inf")
    for frame, part_name in ((7, "lower_leg_R"), (21, "lower_leg_L")):
        scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        clearance = min(v.z for v in _mesh_world_verts(mesh_objs[part_name], depsgraph))
        min_swing_clearance = min(min_swing_clearance, clearance)
    if min_swing_clearance < 0.10:
        raise AssertionError(f"{blend_path}/walk: swing clearance {min_swing_clearance:.4f} m < 0.10 m")

    # Arm counter-swing: in Blender world, -Y is forward and +Y is backward.
    scene.frame_set(0)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    arm_l_y0 = sum(v.y for v in _mesh_world_verts(mesh_objs["lower_arm_L"], depsgraph)) / len(mesh_objs["lower_arm_L"].data.vertices)
    arm_r_y0 = sum(v.y for v in _mesh_world_verts(mesh_objs["lower_arm_R"], depsgraph)) / len(mesh_objs["lower_arm_R"].data.vertices)
    if not (arm_l_y0 > 0.05 and arm_r_y0 < -0.05):
        raise AssertionError(f"{blend_path}/walk frame 0: arm counter-swing failed L={arm_l_y0:.3f} R={arm_r_y0:.3f}")

    scene.frame_set(14)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    arm_l_y14 = sum(v.y for v in _mesh_world_verts(mesh_objs["lower_arm_L"], depsgraph)) / len(mesh_objs["lower_arm_L"].data.vertices)
    arm_r_y14 = sum(v.y for v in _mesh_world_verts(mesh_objs["lower_arm_R"], depsgraph)) / len(mesh_objs["lower_arm_R"].data.vertices)
    if not (arm_r_y14 > 0.05 and arm_l_y14 < -0.05):
        raise AssertionError(f"{blend_path}/walk frame 14: arm counter-swing failed L={arm_l_y14:.3f} R={arm_r_y14:.3f}")

    return {
        "height_m": max_rest_z - min_rest_z,
        "idle_foot_drift_m": max_idle_foot_drift,
        "idle_head_tilt_deg": max_head_tilt_deg,
        "walk_bob_m": max_root_bob,
        "walk_planted_drift_m": max_planted_drift,
        "walk_swing_clearance_m": min_swing_clearance,
    }


def main() -> None:
    if "--" not in sys.argv:
        raise SystemExit("pass model .blend or .glb paths after --")
    paths = [Path(arg) for arg in sys.argv[sys.argv.index("--") + 1 :]]
    if not paths:
        raise SystemExit("no model paths provided")

    for raw in paths:
        blend_path = raw.with_suffix(".blend")
        glb_path = raw.with_suffix(".glb")
        glb_summary = _verify_glb(glb_path)
        metrics = _verify_blend(blend_path)
        rel = glb_path.relative_to(ROOT).as_posix() if glb_path.is_relative_to(ROOT) else glb_path.as_posix()
        print(
            f"PASS {rel}: idle={glb_summary['idle']} walk={glb_summary['walk']} "
            f"speed={WALK_GROUND_SPEED_MPS:.4f}m/s height={metrics['height_m']:.3f}m "
            f"idle_drift={metrics['idle_foot_drift_m']*1000:.3f}mm "
            f"head_tilt={metrics['idle_head_tilt_deg']:.2f}deg "
            f"walk_bob={metrics['walk_bob_m']*100:.2f}cm "
            f"planted_drift={metrics['walk_planted_drift_m']*1000:.3f}mm "
            f"swing_clear={metrics['walk_swing_clearance_m']*100:.2f}cm"
        )


if __name__ == "__main__":
    main()
