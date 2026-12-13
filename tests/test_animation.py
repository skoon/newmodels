"""Unit tests for pure-Python procedural voxel animations and GLB animation checks."""

from __future__ import annotations

import json
import math
import struct

import pytest

from themes import all_themes
from voxelkit.animation import (
    HUMANOID_DEFAULT_CLIPS,
    HUMANOID_HIP_Z_M,
    AnimationClip,
    BoneKeyframe,
    humanoid_idle_clip,
    humanoid_walk_clip,
    leg_foot_position,
    solve_leg_ik,
    validate_clip,
)
from voxelkit.glb import CHUNK_BIN, CHUNK_JSON, GLB_MAGIC, parse_glb, validate_bytes
from voxelkit.rig import humanoid_rig

RIG = humanoid_rig(1.0)


def _pack_glb(document: dict, binary: bytes) -> bytes:
    json_chunk = json.dumps(document).encode()
    json_chunk += b" " * (-len(json_chunk) % 4)
    bin_chunk = binary + b"\x00" * (-len(binary) % 4)
    header_plus = 12 + 8 + len(json_chunk) + 8 + len(bin_chunk)
    return (
        struct.pack("<III", GLB_MAGIC, 2, header_plus)
        + struct.pack("<II", len(json_chunk), CHUNK_JSON)
        + json_chunk
        + struct.pack("<II", len(bin_chunk), CHUNK_BIN)
        + bin_chunk
    )


def _animated_glb_bytes(*, target_node: int = 0, sampler_index: int = 0) -> bytes:
    verts = b"".join(struct.pack("<3f", *v) for v in ((-1.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)))
    idxs = struct.pack("<3H", 0, 1, 2)
    times = struct.pack("<2f", 0.0, 1.0)
    rots = struct.pack("<8f", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
    binary = verts + idxs + times + rots
    doc = {
        "asset": {"version": "2.0"},
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(verts)},
            {"buffer": 0, "byteOffset": len(verts), "byteLength": len(idxs)},
            {"buffer": 0, "byteOffset": len(verts) + len(idxs), "byteLength": len(times)},
            {"buffer": 0, "byteOffset": len(verts) + len(idxs) + len(times), "byteLength": len(rots)},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [-1, 0, 0], "max": [1, 1, 0]},
            {"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"},
            {"bufferView": 2, "componentType": 5126, "count": 2, "type": "SCALAR", "min": [0.0], "max": [1.0]},
            {"bufferView": 3, "componentType": 5126, "count": 2, "type": "VEC4"},
        ],
        "meshes": [{"name": "tri", "primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
        "materials": [{"name": "steel"}],
        "nodes": [{"name": "tri", "mesh": 0}],
        "scenes": [{"nodes": [0]}],
        "scene": 0,
        "animations": [
            {
                "name": "idle",
                "samplers": [{"input": 2, "output": 3, "interpolation": "LINEAR"}],
                "channels": [{"sampler": sampler_index, "target": {"node": target_node, "path": "rotation"}}],
            }
        ],
    }
    return _pack_glb(doc, binary)


class TestClipValidation:
    def test_rejects_empty_name(self) -> None:
        clip = AnimationClip("", 30, 10, True, None, {"torso": (BoneKeyframe(),) * 11})
        with pytest.raises(ValueError, match="non-empty"):
            validate_clip(clip, RIG)

    def test_rejects_unknown_bone(self) -> None:
        clip = AnimationClip("idle", 30, 10, True, None, {"wings": (BoneKeyframe(),) * 11})
        with pytest.raises(ValueError, match="unknown bone"):
            validate_clip(clip, RIG)

    def test_rejects_wrong_frame_count(self) -> None:
        clip = AnimationClip("idle", 30, 10, True, None, {"torso": (BoneKeyframe(),) * 5})
        with pytest.raises(ValueError, match="expected 11 frames"):
            validate_clip(clip, RIG)

    def test_rejects_open_loop(self) -> None:
        frames = (BoneKeyframe(rotation_euler=(0.0, 0.0, 0.0)), BoneKeyframe(rotation_euler=(0.1, 0.0, 0.0)))
        clip = AnimationClip("idle", 30, 1, True, None, {"torso": frames})
        with pytest.raises(ValueError, match="first and last frame differ"):
            validate_clip(clip, RIG)

    def test_rejects_horizontal_root_motion(self) -> None:
        frames = (BoneKeyframe(location=(0.01, 0.0, 0.0)), BoneKeyframe(location=(0.01, 0.0, 0.0)))
        clip = AnimationClip("walk", 30, 1, True, None, {"root": frames})
        with pytest.raises(ValueError, match="horizontal root translation"):
            validate_clip(clip, RIG)


class TestHumanoidIdleClip:
    def test_idle_timing_loop_and_planted_legs(self) -> None:
        idle = humanoid_idle_clip()
        validate_clip(idle, RIG)
        assert idle.name == "idle"
        assert idle.fps == 30
        assert idle.frame_end == 120
        assert idle.duration_s == pytest.approx(4.0)
        assert "root" not in idle.tracks

        for frame_idx in range(idle.frame_end + 1):
            torso_rot = idle.tracks["torso"][frame_idx].rotation_euler
            head_rot = idle.tracks["head"][frame_idx].rotation_euler
            leg_r_rot = idle.tracks["upper_leg_R"][frame_idx].rotation_euler
            leg_l_rot = idle.tracks["upper_leg_L"][frame_idx].rotation_euler
            arm_r_rot = idle.tracks["upper_arm_R"][frame_idx].rotation_euler
            arm_l_rot = idle.tracks["upper_arm_L"][frame_idx].rotation_euler
            assert torso_rot is not None and head_rot is not None
            assert leg_r_rot is not None and leg_l_rot is not None
            assert arm_r_rot is not None and arm_l_rot is not None

            # Upper legs cancel torso X rotation so feet remain frozen on the floor.
            assert abs(torso_rot[0] + leg_r_rot[0]) < 1e-12
            assert abs(torso_rot[0] + leg_l_rot[0]) < 1e-12
            # Arms stay slightly abducted off hips without clipping torso.
            assert arm_r_rot[2] >= math.radians(4.0) - 1e-9
            assert arm_l_rot[2] <= -math.radians(4.0) + 1e-9
            # Head stays level within < 1 degree.
            assert abs(torso_rot[0] + head_rot[0]) < math.radians(1.0)


class TestHumanoidWalkClip:
    def test_walk_timing_ground_speed_and_fk_constraints(self) -> None:
        walk = humanoid_walk_clip()
        validate_clip(walk, RIG)
        assert walk.name == "walk"
        assert walk.fps == 30
        assert walk.frame_end == 28
        assert walk.duration_s == pytest.approx(28 / 30)
        assert walk.ground_speed_mps == pytest.approx(1.0 / (28 / 30))
        assert 0.95 <= walk.ground_speed_mps <= 1.2

        # Vertical bob <= 6 cm and returns to exact start height.
        dz_values = []
        for kf in walk.tracks["root"]:
            assert kf.location is not None
            assert kf.location[0] == 0.0 and kf.location[2] == 0.0
            dz_values.append(kf.location[1])
        assert max(abs(dz) for dz in dz_values) <= 0.06
        assert dz_values[0] == pytest.approx(dz_values[-1])

        # Planted foot world position (y - v * t, z) has < 1e-9 m drift for L (0..14) and R (14..28).
        speed = walk.ground_speed_mps
        for side, stance_frames in (("L", range(0, 15)), ("R", range(14, 29))):
            world_ys = []
            world_zs = []
            for f in stance_frames:
                z_hip = HUMANOID_HIP_Z_M + dz_values[f]
                ux = walk.tracks[f"upper_leg_{side}"][f].rotation_euler[0]  # type: ignore[index]
                lx = walk.tracks[f"lower_leg_{side}"][f].rotation_euler[0]  # type: ignore[index]
                y_ankle, z_ankle = leg_foot_position(ux, lx, z_hip)
                t = f / walk.fps
                world_ys.append(y_ankle - speed * t)
                world_zs.append(z_ankle)
            assert max(world_ys) - min(world_ys) < 1e-9
            assert max(abs(z) for z in world_zs) < 1e-9

        # Mid-swing foot target reaches >= 0.17 m (well above 10 cm clearance).
        for side, swing_frame in (("R", 7), ("L", 21)):
            z_hip = HUMANOID_HIP_Z_M + dz_values[swing_frame]
            ux = walk.tracks[f"upper_leg_{side}"][swing_frame].rotation_euler[0]  # type: ignore[index]
            lx = walk.tracks[f"lower_leg_{side}"][swing_frame].rotation_euler[0]  # type: ignore[index]
            _, z_ankle = leg_foot_position(ux, lx, z_hip)
            toe_z = z_ankle - 0.165 * math.sin(ux + lx)
            assert z_ankle >= 0.17
            assert toe_z >= 0.12

        # Arms counter-swing their own legs at frame 0 (L leg fwd -> L arm back, R arm fwd) and frame 14.
        assert walk.tracks["upper_arm_L"][0].rotation_euler[0] > 0.0  # type: ignore[index]
        assert walk.tracks["upper_arm_R"][0].rotation_euler[0] < 0.0  # type: ignore[index]
        assert walk.tracks["upper_arm_L"][14].rotation_euler[0] < 0.0  # type: ignore[index]
        assert walk.tracks["upper_arm_R"][14].rotation_euler[0] > 0.0  # type: ignore[index]


def test_all_58_humanoid_rig_models_carry_default_clips() -> None:
    animated_counts: dict[str, int] = {}
    for theme_name, theme in all_themes().items():
        all_specs = list(theme.all_specs()) + list(theme.all_hd_specs())
        animated = [spec for spec in all_specs if spec.animations]
        animated_counts[theme_name] = len(animated)
        for spec in animated:
            assert spec.rig is not None
            assert spec.rig.name == "humanoid"
            assert [clip.name for clip in spec.animations] == ["idle", "walk"]
            assert spec.animations == HUMANOID_DEFAULT_CLIPS
    assert animated_counts == {"cyberpunk": 36, "fantasy": 10, "scifi": 6, "superhero": 6, "retro": 0}
    assert sum(animated_counts.values()) == 58


def test_glb_animation_reader_and_validator() -> None:
    good = _animated_glb_bytes()
    assert validate_bytes(good) == []
    glb = parse_glb(good)
    assert glb.animation_names == ["idle"]

    bad_node = _animated_glb_bytes(target_node=99)
    assert any("target node 99 is out of range" in err for err in validate_bytes(bad_node))

    bad_sampler = _animated_glb_bytes(sampler_index=4)
    assert any("missing sampler 4" in err for err in validate_bytes(bad_sampler))
