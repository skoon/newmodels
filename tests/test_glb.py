"""Tests for the GLB validator: it must pass good files and catch broken ones."""

import json
import struct

import pytest

from voxelkit.glb import (
    CHUNK_BIN,
    CHUNK_JSON,
    GLB_MAGIC,
    GlbError,
    accessor_elements,
    parse_glb,
    summarise,
    validate_bytes,
)

POSITIONS = [(-1.0, -1.0, 0.0), (1.0, -1.0, 0.0), (0.0, 1.0, 0.0)]


def _document(
    vertex_count: int = 3,
    indices: tuple[int, ...] = (0, 1, 2),
    position_components: int = 3,
    material: int | None = 0,
    position_accessor: int = 0,
) -> dict:
    binary_size = 12 * vertex_count + 2 * len(indices)
    return {
        "asset": {"version": "2.0", "generator": "test"},
        "buffers": [{"byteLength": binary_size}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": 12 * vertex_count},
            {"buffer": 0, "byteOffset": 12 * vertex_count, "byteLength": 2 * len(indices)},
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": vertex_count,
                "type": "VEC3" if position_components == 3 else "VEC2",
                "min": [-1.0, -1.0, 0.0][:position_components],
                "max": [1.0, 1.0, 0.0][:position_components],
            },
            {
                "bufferView": 1,
                "componentType": 5123,
                "count": len(indices),
                "type": "SCALAR",
            },
        ],
        "meshes": [
            {
                "name": "tri",
                "primitives": [
                    {
                        "attributes": {"POSITION": position_accessor},
                        "indices": 1,
                        "material": material,
                    }
                ],
            }
        ],
        "materials": [
            {
                "name": "steel",
                "pbrMetallicRoughness": {"baseColorFactor": [1.0, 1.0, 1.0, 1.0]},
            }
        ],
        "nodes": [{"name": "tri", "mesh": 0}],
        "scenes": [{"nodes": [0]}],
        "scene": 0,
    }


def _binary(vertex_count: int = 3, indices: tuple[int, ...] = (0, 1, 2)) -> bytes:
    vertices = (POSITIONS * vertex_count)[:vertex_count]
    data = b"".join(struct.pack("<3f", *vertex) for vertex in vertices)
    return data + struct.pack(f"<{len(indices)}H", *indices)


def _glb(
    document: dict | None = None,
    binary: bytes | None = None,
    *,
    magic: int = GLB_MAGIC,
    version: int = 2,
    declared_length: int | None = None,
) -> bytes:
    json_chunk = json.dumps(document or _document()).encode()
    json_chunk += b" " * (-len(json_chunk) % 4)
    chunk = struct.pack("<II", len(json_chunk), CHUNK_JSON) + json_chunk
    if binary is None:
        binary = _binary()
    padded = binary + b"\x00" * (-len(binary) % 4)
    chunk += struct.pack("<II", len(padded), CHUNK_BIN) + padded
    total = declared_length if declared_length is not None else 12 + len(chunk)
    return struct.pack("<III", magic, version, total) + chunk


def _problems(document: dict, binary: bytes | None = None) -> list[str]:
    return validate_bytes(_glb(document, binary))


def test_parses_a_minimal_container() -> None:
    glb = parse_glb(_glb())
    assert glb.document["asset"]["version"] == "2.0"
    assert len(glb.binary) == len(_binary()) + (-len(_binary()) % 4)
    assert glb.mesh_nodes == [{"name": "tri", "mesh": 0}]


def test_reads_positions_through_the_accessor() -> None:
    glb = parse_glb(_glb())
    positions = [tuple(round(value, 5) for value in element)
                 for element in accessor_elements(glb, 0)]
    assert positions == [(round(x, 5), round(y, 5), round(z, 5)) for x, y, z in POSITIONS]


def test_summarises_counts() -> None:
    assert summarise(parse_glb(_glb())) == {
        "meshes": 1,
        "nodes": 1,
        "materials": 1,
        "vertices": 3,
        "triangles": 1,
    }


def test_accepts_a_well_formed_export() -> None:
    assert _problems(_document()) == []


def test_rejects_wrong_magic() -> None:
    assert "bad magic" in validate_bytes(_glb(magic=0x00000000))[0]


def test_rejects_unsupported_version() -> None:
    assert "unsupported glTF container version" in validate_bytes(_glb(version=1))[0]


def test_rejects_length_mismatch() -> None:
    problems = validate_bytes(_glb(declared_length=9999))
    assert "header declares 9999 bytes" in problems[0]


def test_rejects_truncated_file() -> None:
    data = _glb()
    problems = validate_bytes(data[:-8])
    assert "header declares" in problems[0] or "past the file end" in problems[0]


def test_rejects_unpadded_chunk_length() -> None:
    data = bytearray(_glb())
    struct.pack_into("<I", data, 12, 6)  # odd chunk length in the JSON header
    problems = validate_bytes(bytes(data))
    assert any("4-byte aligned" in problem or "past the file end" in problem
               for problem in problems)


def test_rejects_first_chunk_that_is_not_json() -> None:
    json_chunk = b"{}" + b" " * 2
    chunk = struct.pack("<II", len(json_chunk), CHUNK_BIN) + json_chunk
    data = struct.pack("<III", GLB_MAGIC, 2, 12 + len(chunk)) + chunk
    assert "first chunk is not the JSON chunk" in validate_bytes(data)[0]


def test_rejects_accessor_reading_past_its_buffer_view() -> None:
    document = _document(vertex_count=3)
    document["accessors"][0]["count"] = 12  # only 36 bytes are available
    problems = _problems(document)
    assert any("accessor 0 needs" in problem for problem in problems)


def test_rejects_buffer_byte_length_beyond_the_binary_chunk() -> None:
    document = _document()
    document["buffers"][0]["byteLength"] = 4096
    problems = _problems(document)
    assert any("declares 4096 bytes" in problem for problem in problems)


def test_rejects_index_outside_the_vertex_range() -> None:
    problems = _problems(_document(), _binary(indices=(0, 1, 9)))
    assert any("index 9 is outside the 3 vertex range" in problem for problem in problems)


def test_rejects_float_indices() -> None:
    document = _document()
    document["accessors"][1]["componentType"] = 5126
    problems = _problems(document)
    assert any("not an integer width" in problem for problem in problems)


def test_rejects_primitive_without_positions() -> None:
    document = _document()
    document["meshes"][0]["primitives"][0]["attributes"] = {}
    problems = _problems(document)
    assert any("has no POSITION attribute" in problem for problem in problems)


def test_rejects_dangling_material_reference() -> None:
    problems = _problems(_document(material=4))
    assert any("references material 4" in problem for problem in problems)


def test_rejects_document_without_meshes_or_materials() -> None:
    document = _document()
    document["meshes"] = []
    document["materials"] = []
    problems = _problems(document)
    assert "document has no meshes" in problems
    assert "document has no materials" in problems


def test_rejects_dangling_node_mesh_and_scene_root() -> None:
    document = _document()
    document["nodes"] = [{"name": "tri", "mesh": 7}]
    document["scenes"] = [{"nodes": [3]}]
    problems = _problems(document)
    assert any("references mesh 7" in problem for problem in problems)
    assert any("root 3 is out of range" in problem for problem in problems)


def test_rejects_non_finite_and_inconsistent_bounds() -> None:
    document = _document()
    document["accessors"][0]["max"] = [1.0, float("nan"), 0.0]
    assert any("non-finite" in problem for problem in _problems(document))
    document = _document()
    document["accessors"][0]["min"] = [5.0, -1.0, 0.0]
    assert any("min exceeds max" in problem for problem in _problems(document))


def test_rejects_short_bounds_vector() -> None:
    document = _document()
    document["accessors"][0]["max"] = [1.0, 1.0]
    problems = _problems(document)
    assert any("max has 2 values, expected 3" in problem for problem in problems)


def test_rejects_missing_accessor_type() -> None:
    document = _document()
    document["accessors"][0]["type"] = "VEC7"
    problems = _problems(document)
    assert any("unknown type VEC7" in problem for problem in problems)


def test_parse_error_is_reported_not_raised() -> None:
    assert validate_bytes(b"not a glb at all") == ["bad magic: not a binary glTF container"]


def test_external_buffer_is_rejected() -> None:
    document = _document()
    document["buffers"][0]["uri"] = "buffer.bin"
    problems = _problems(document)
    assert any("external or data URI" in problem for problem in problems)


def test_unreadable_path_reports_the_problem(tmp_path) -> None:
    from voxelkit.glb import validate_glb

    assert validate_glb(tmp_path / "missing.glb")[0].startswith("cannot read file")


def test_glb_error_is_a_value_error() -> None:
    with pytest.raises(GlbError):
        parse_glb(b"")
