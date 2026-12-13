"""Pure-Python tests for rig data structures, wiring, and glTF skin validation."""

import pytest

from voxelkit.config import HD_VOXEL_SIZE_M, VOXEL_SIZE_M
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Part, validate_spec
from voxelkit.rig import (
    Bone,
    RigSpec,
    goblin_rig,
    humanoid_rig,
    retro_humanoid_rig,
    scale_rig,
    spider_rig,
    validate_rig,
)


def _dummy_parts(names: tuple[str, ...]) -> tuple[Part, ...]:
    grid = VoxelGrid()
    grid.set((0, 0, 0), "steel")
    return tuple(Part(name=name, grid=grid) for name in names)


def test_humanoid_rig_structure_and_order() -> None:
    rig = humanoid_rig(1.0)
    expected_bones = (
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
    assert rig.bone_names() == tuple(row[0] for row in expected_bones)
    for bone, (name, head, tail, parent, align_z) in zip(rig.bones, expected_bones):
        assert bone == Bone(name=name, head=head, tail=tail, parent=parent, align_z=align_z)

    bindings = rig.binding_map()
    assert len(bindings) == 10
    assert "root" not in bindings.values()
    for part_name in rig.bone_names()[1:]:
        assert bindings[part_name] == part_name


def test_humanoid_rig_standard_and_hd_match_in_meters() -> None:
    std_rig = humanoid_rig(1.0)
    hd_rig = humanoid_rig(2.0)
    assert std_rig.bone_names() == hd_rig.bone_names()
    for std_bone, hd_bone in zip(std_rig.bones, hd_rig.bones):
        for axis in range(3):
            assert std_bone.head[axis] * VOXEL_SIZE_M == pytest.approx(
                hd_bone.head[axis] * HD_VOXEL_SIZE_M
            )
            assert std_bone.tail[axis] * VOXEL_SIZE_M == pytest.approx(
                hd_bone.tail[axis] * HD_VOXEL_SIZE_M
            )


def test_validate_rig_rejects_invalid_definitions() -> None:
    # Empty bones
    with pytest.raises(ValueError, match="no bones"):
        validate_rig(RigSpec("empty", (), ()), ())

    # Duplicate bone names
    dup_bones = (
        Bone("root", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
        Bone("root", (0.0, 0.0, 1.0), (0.0, 0.0, 2.0)),
    )
    with pytest.raises(ValueError, match="duplicate bone"):
        validate_rig(RigSpec("dup", dup_bones, ()), ())

    # Zero-length bone
    zero_len = (Bone("root", (1.0, 2.0, 3.0), (1.0, 2.0, 3.0)),)
    with pytest.raises(ValueError, match="zero length"):
        validate_rig(RigSpec("zero", zero_len, ()), ())

    # Unknown parent
    bad_parent = (Bone("torso", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), parent="missing"),)
    with pytest.raises(ValueError, match="unknown parent"):
        validate_rig(RigSpec("bad_parent", bad_parent, ()), ())

    # Cyclic parent
    cyclic = (
        Bone("a", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), parent="b"),
        Bone("b", (0.0, 0.0, 1.0), (0.0, 0.0, 2.0), parent="a"),
    )
    with pytest.raises(ValueError, match="cycle"):
        validate_rig(RigSpec("cyclic", cyclic, ()), ())

    base_bones = (Bone("root", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0)),)

    # Unknown part in bindings
    with pytest.raises(ValueError, match="unknown part"):
        validate_rig(RigSpec("u_part", base_bones, (("ghost", "root"),)), ("body",))

    # Duplicate part in bindings
    with pytest.raises(ValueError, match="duplicate.*part"):
        validate_rig(
            RigSpec("d_part", base_bones, (("body", "root"), ("body", "root"))),
            ("body",),
        )

    # Unknown bone in bindings
    with pytest.raises(ValueError, match="unknown bone"):
        validate_rig(RigSpec("u_bone", base_bones, (("body", "ghost"),)), ("body",))

    # Unbound part
    with pytest.raises(ValueError, match="unbound"):
        validate_rig(RigSpec("missing_part", base_bones, ()), ("body",))


def test_validate_spec_validates_rig_only_when_present() -> None:
    parts = _dummy_parts(("body",))
    unrigged = ModelSpec(name="box", category="furniture", parts=parts, rig=None)
    validate_spec(unrigged)

    bad_rig = RigSpec(
        name="bad",
        bones=(Bone("root", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0)),),
        part_bindings=(),
    )
    rigged = ModelSpec(name="bad_bot", category="people", parts=parts, rig=bad_rig)
    with pytest.raises(ValueError, match="unbound"):
        validate_spec(rigged)


def test_scale_goblin_spider_and_retro_rigs() -> None:
    std = humanoid_rig(1.0)
    scaled = scale_rig(std, 2.0)
    assert scaled == humanoid_rig(2.0)

    gob = goblin_rig()
    assert len(gob.bones) == 11
    assert gob.bone_names()[0] == "root"
    assert len(gob.binding_map()) == 10
    validate_rig(gob, gob.binding_map().keys())

    spd = spider_rig()
    assert len(spd.bones) == 11
    assert spd.bone_names() == (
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
    assert len(spd.binding_map()) == 10
    validate_rig(spd, spd.binding_map().keys())

    from themes.retro.templates.hd_body import RETRO_HUMANOID_RIG, SKELETON as RETRO_SKELETON

    assert len(RETRO_HUMANOID_RIG.bones) == 12
    assert len(RETRO_HUMANOID_RIG.binding_map()) == 11
    validate_rig(RETRO_HUMANOID_RIG, RETRO_SKELETON.keys())


def test_cyberpunk_standard_and_hd_people_carry_humanoid_rig() -> None:
    from hd_models import registry as hd_registry
    from hd_models.people.base_body import HD_HUMANOID_RIG
    from models import registry as std_registry
    from models.people.base_body import HUMANOID_RIG

    assert len(std_registry.PEOPLE) == 12
    for module in std_registry.PEOPLE:
        (spec,) = module.build()
        assert spec.rig == HUMANOID_RIG
        bones = {b.name: b for b in spec.rig.bones}
        for part in spec.parts:
            assert bones[spec.rig.binding_map()[part.name]].head == part.pivot

    assert len(hd_registry.PEOPLE) == 24
    for module in hd_registry.PEOPLE:
        (spec,) = module.build()
        assert spec.rig == HD_HUMANOID_RIG
        bones = {b.name: b for b in spec.rig.bones}
        for part in spec.parts:
            assert bones[spec.rig.binding_map()[part.name]].head == part.pivot


def test_all_themes_rig_scope_and_pivot_alignment() -> None:
    from hd_models.people.base_body import HD_HUMANOID_RIG
    from models.people.base_body import HUMANOID_RIG
    from themes import all_themes
    from themes.fantasy.hd_models.monsters.rigs import GOBLIN_RIG, SPIDER_RIG
    from themes.retro.models.enemies.rust_walker import RUST_WALKER_RIG
    from themes.retro.templates.hd_body import RETRO_HUMANOID_RIG

    rigged_counts: dict[str, int] = {}
    for theme_name, theme in all_themes().items():
        rigged = 0
        for spec in theme.all_specs():
            if spec.category == "people":
                assert spec.rig == HUMANOID_RIG, f"{theme_name}/{spec.name} missing HUMANOID_RIG"
                bones = {b.name: b for b in spec.rig.bones}
                for part in spec.parts:
                    assert bones[spec.rig.binding_map()[part.name]].head == part.pivot
                rigged += 1
            else:
                assert spec.rig is None, f"{theme_name}/{spec.name} should be unrigged"

        for spec in theme.all_hd_specs():
            if spec.category == "people":
                assert spec.rig == HD_HUMANOID_RIG, f"{theme_name} HD/{spec.name} missing HD_HUMANOID_RIG"
                rigged += 1
            elif spec.category == "monsters":
                if spec.name.startswith("goblin_"):
                    assert spec.rig == GOBLIN_RIG
                elif spec.name.endswith("_spider"):
                    assert spec.rig == SPIDER_RIG
                else:
                    assert spec.rig == HD_HUMANOID_RIG
                rigged += 1
            elif theme_name == "retro" and (
                spec.category == "characters"
                or spec.name.startswith(("security_bot_", "rust_walker_"))
            ):
                expected = RUST_WALKER_RIG if spec.name.startswith("rust_walker_") else RETRO_HUMANOID_RIG
                assert spec.rig == expected, f"retro/{spec.name} rig mismatch"
                rigged += 1
            else:
                assert spec.rig is None, f"{theme_name} HD/{spec.name} should be unrigged"
                continue

            bones = {b.name: b for b in spec.rig.bones}
            for part in spec.parts:
                assert bones[spec.rig.binding_map()[part.name]].head == part.pivot

        rigged_counts[theme_name] = rigged

    assert rigged_counts == {
        "cyberpunk": 36,
        "fantasy": 14,
        "scifi": 6,
        "superhero": 6,
        "retro": 22,
    }


def _skinned_glb_document_and_binary() -> tuple[dict, bytes]:
    import struct

    pos_bytes = b"".join(struct.pack("<3f", *v) for v in [(-1.0, -1.0, 0.0), (1.0, -1.0, 0.0), (0.0, 1.0, 0.0)])
    idx_bytes = struct.pack("<3H", 0, 1, 2)
    joints_bytes = struct.pack("<4B", 0, 0, 0, 0) * 3
    weights_bytes = struct.pack("<4f", 1.0, 0.0, 0.0, 0.0) * 3
    ibm_identity = (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
    ibm_bytes = struct.pack("<16f", *ibm_identity) * 2

    chunks = [pos_bytes, idx_bytes, joints_bytes, weights_bytes, ibm_bytes]
    views = []
    offset = 0
    for chunk in chunks:
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(chunk)})
        offset += len(chunk)
    binary = b"".join(chunks)

    doc = {
        "asset": {"version": "2.0", "generator": "test"},
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": views,
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": 3,
                "type": "VEC3",
                "min": [-1.0, -1.0, 0.0],
                "max": [1.0, 1.0, 0.0],
            },
            {"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"},
            {"bufferView": 2, "componentType": 5121, "count": 3, "type": "VEC4"},
            {"bufferView": 3, "componentType": 5126, "count": 3, "type": "VEC4"},
            {"bufferView": 4, "componentType": 5126, "count": 2, "type": "MAT4"},
        ],
        "meshes": [
            {
                "name": "tri",
                "primitives": [
                    {
                        "attributes": {"POSITION": 0, "JOINTS_0": 2, "WEIGHTS_0": 3},
                        "indices": 1,
                        "material": 0,
                    }
                ],
            }
        ],
        "materials": [{"name": "steel"}],
        "nodes": [
            {"name": "tri", "mesh": 0, "skin": 0},
            {"name": "root", "children": [2]},
            {"name": "torso"},
        ],
        "skins": [{"name": "humanoid", "joints": [1, 2], "inverseBindMatrices": 4}],
        "scenes": [{"nodes": [0, 1]}],
        "scene": 0,
    }
    return doc, binary


def _pack_glb(doc: dict, binary: bytes) -> bytes:
    import json
    import struct
    from voxelkit.glb import CHUNK_BIN, CHUNK_JSON, GLB_MAGIC

    json_chunk = json.dumps(doc).encode()
    json_chunk += b" " * (-len(json_chunk) % 4)
    padded_bin = binary + b"\x00" * (-len(binary) % 4)
    payload = (
        struct.pack("<II", len(json_chunk), CHUNK_JSON)
        + json_chunk
        + struct.pack("<II", len(padded_bin), CHUNK_BIN)
        + padded_bin
    )
    return struct.pack("<III", GLB_MAGIC, 2, 12 + len(payload)) + payload


def test_glb_validates_valid_skin_and_exposes_joint_names() -> None:
    from voxelkit.glb import parse_glb, validate_bytes

    doc, binary = _skinned_glb_document_and_binary()
    data = _pack_glb(doc, binary)
    assert validate_bytes(data) == []
    glb = parse_glb(data)
    assert len(glb.skins) == 1
    assert glb.node_names == {"tri", "root", "torso"}
    assert glb.skin_joint_names(0) == ["root", "torso"]


def test_glb_rejects_broken_skin_and_missing_skinning_attributes() -> None:
    from voxelkit.glb import validate_bytes

    doc, binary = _skinned_glb_document_and_binary()
    doc["skins"][0]["joints"] = [1, 99]
    assert validate_bytes(_pack_glb(doc, binary))

    doc, binary = _skinned_glb_document_and_binary()
    doc["accessors"][4]["type"] = "VEC3"
    assert validate_bytes(_pack_glb(doc, binary))

    doc, binary = _skinned_glb_document_and_binary()
    doc["nodes"][0]["skin"] = 5
    assert validate_bytes(_pack_glb(doc, binary))

    doc, binary = _skinned_glb_document_and_binary()
    del doc["meshes"][0]["primitives"][0]["attributes"]["WEIGHTS_0"]
    assert validate_bytes(_pack_glb(doc, binary))

    doc, binary = _skinned_glb_document_and_binary()
    del doc["meshes"][0]["primitives"][0]["attributes"]["JOINTS_0"]
    assert validate_bytes(_pack_glb(doc, binary))
