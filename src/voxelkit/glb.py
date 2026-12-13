"""Dependency-free GLB reader and validator for the build's glTF exports.

An engine that refuses an export fails late and quietly, so this module checks
the file the way a loader would: container framing, buffer and bufferView
lengths, accessor strides, index ranges and mesh/material/node links. It parses
real GLB bytes rather than trusting the exporter to have done the right thing.
"""

from __future__ import annotations

import json
import struct
from dataclasses import dataclass
from pathlib import Path

GLB_MAGIC = 0x46546C67  # b"glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942
COMPONENT_SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
COMPONENT_FORMAT = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
TYPE_COMPONENTS = {
    "SCALAR": 1,
    "VEC2": 2,
    "VEC3": 3,
    "VEC4": 4,
    "MAT2": 4,
    "MAT3": 9,
    "MAT4": 16,
}
INDEX_COMPONENTS = (5121, 5123, 5125)
TRIANGLE_MODE = 4
VALID_MODES = range(7)


class GlbError(ValueError):
    """The bytes are not a binary glTF file a loader could open."""


@dataclass(frozen=True)
class Glb:
    document: dict
    binary: bytes

    @property
    def nodes(self) -> list[dict]:
        return self.document.get("nodes", [])

    @property
    def meshes(self) -> list[dict]:
        return self.document.get("meshes", [])

    @property
    def materials(self) -> list[dict]:
        return self.document.get("materials", [])

    @property
    def accessors(self) -> list[dict]:
        return self.document.get("accessors", [])

    @property
    def mesh_nodes(self) -> list[dict]:
        return [node for node in self.nodes if "mesh" in node]

    @property
    def material_names(self) -> set[str]:
        return {material.get("name", "") for material in self.materials}

    @property
    def skins(self) -> list[dict]:
        return self.document.get("skins", [])

    @property
    def node_names(self) -> set[str]:
        return {node.get("name", "") for node in self.nodes}

    @property
    def animations(self) -> list[dict]:
        return self.document.get("animations", [])

    @property
    def animation_names(self) -> list[str]:
        return [animation.get("name", "") for animation in self.animations]

    def skin_joint_names(self, skin_index: int = 0) -> list[str]:
        """Return node names for every joint referenced by ``skin_index``."""
        joints = self.skins[skin_index].get("joints", [])
        return [self.nodes[joint].get("name", "") for joint in joints]


def parse_glb(data: bytes) -> Glb:
    """Split a GLB container into its JSON document and binary chunk."""
    if len(data) < 12:
        raise GlbError(f"{len(data)} bytes is too short for a GLB header")
    magic, version, declared = struct.unpack_from("<III", data, 0)
    if magic != GLB_MAGIC:
        raise GlbError("bad magic: not a binary glTF container")
    if version != 2:
        raise GlbError(f"unsupported glTF container version {version}")
    if declared != len(data):
        raise GlbError(f"header declares {declared} bytes but the file holds {len(data)}")

    offset, index, document, binary = 12, 0, None, b""
    while offset < declared:
        if offset + 8 > declared:
            raise GlbError(f"chunk {index} header runs past the end of the file")
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        if chunk_length % 4:
            raise GlbError(f"chunk {index} length {chunk_length} is not 4-byte aligned")
        end = offset + chunk_length
        if end > declared:
            raise GlbError(f"chunk {index} runs {end - declared} bytes past the file end")
        payload = data[offset:end]
        offset = end
        if index == 0 and chunk_type != CHUNK_JSON:
            raise GlbError("the first chunk is not the JSON chunk")
        if chunk_type == CHUNK_JSON:
            try:
                document = json.loads(payload.decode("utf-8").rstrip("\x00 "))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise GlbError(f"JSON chunk does not parse: {exc}") from exc
        elif chunk_type == CHUNK_BIN:
            binary = payload
        index += 1

    if document is None:
        raise GlbError("no JSON chunk")
    asset_version = str(document.get("asset", {}).get("version", ""))
    if not asset_version.startswith("2"):
        raise GlbError(f"asset.version is {asset_version!r}, expected 2.x")
    return Glb(document=document, binary=binary)


def read_glb(path: str | Path) -> Glb:
    return parse_glb(Path(path).read_bytes())


def _buffer_bytes(glb: Glb, buffer_index: int) -> bytes:
    buffers = glb.document.get("buffers", [])
    if not 0 <= buffer_index < len(buffers):
        raise GlbError(f"buffer {buffer_index} does not exist")
    buffer = buffers[buffer_index]
    if "uri" in buffer:
        raise GlbError(f"buffer {buffer_index} points at an external or data URI")
    declared = int(buffer.get("byteLength", 0))
    if declared > len(glb.binary):
        raise GlbError(
            f"buffer {buffer_index} declares {declared} bytes, the binary chunk holds "
            f"{len(glb.binary)}"
        )
    return glb.binary


def _accessor_layout(glb: Glb, index: int) -> tuple[bytes, int, int, str, int]:
    """Return (payload, byte offset, stride, struct format, element count)."""
    if not 0 <= index < len(glb.accessors):
        raise GlbError(f"accessor {index} does not exist")
    accessor = glb.accessors[index]
    component_type = accessor.get("componentType")
    kind = accessor.get("type")
    if component_type not in COMPONENT_SIZE:
        raise GlbError(f"accessor {index} has unknown componentType {component_type}")
    if kind not in TYPE_COMPONENTS:
        raise GlbError(f"accessor {index} has unknown type {kind}")
    count = int(accessor.get("count", 0))
    if count <= 0:
        raise GlbError(f"accessor {index} declares {count} elements")

    components = TYPE_COMPONENTS[kind]
    element_size = COMPONENT_SIZE[component_type] * components
    fmt = "<" + COMPONENT_FORMAT[component_type] * components

    if "bufferView" not in accessor:
        # A sparse or all-zero accessor needs no storage; treat it as zeroed.
        return b"\x00" * (element_size * count), 0, element_size, fmt, count

    view_index = accessor["bufferView"]
    views = glb.document.get("bufferViews", [])
    if not 0 <= view_index < len(views):
        raise GlbError(f"accessor {index} uses bufferView {view_index}, which does not exist")
    view = views[view_index]
    payload = _buffer_bytes(glb, int(view.get("buffer", 0)))
    view_start = int(view.get("byteOffset", 0))
    view_end = view_start + int(view.get("byteLength", 0))
    if view_end > int(glb.document["buffers"][int(view.get("buffer", 0))]["byteLength"]):
        raise GlbError(f"bufferView {view_index} ends past the buffer it points into")

    stride = int(view.get("byteStride") or element_size)
    offset = int(accessor.get("byteOffset", 0))
    needed = offset + stride * (count - 1) + element_size
    if needed > view_end - view_start:
        raise GlbError(
            f"accessor {index} needs {needed} bytes of bufferView {view_index} but it "
            f"holds {view_end - view_start}"
        )
    return payload[view_start:view_end], offset, stride, fmt, count


def accessor_elements(glb: Glb, index: int) -> list[tuple[float, ...]]:
    payload, offset, stride, fmt, count = _accessor_layout(glb, index)
    unpack = struct.Struct(fmt).unpack_from
    return [unpack(payload, offset + stride * i) for i in range(count)]


def accessor_max(glb: Glb, index: int) -> float:
    payload, offset, stride, fmt, count = _accessor_layout(glb, index)
    unpack = struct.Struct(fmt).unpack_from
    return max(unpack(payload, offset + stride * i)[0] for i in range(count))


def validate_bytes(data: bytes) -> list[str]:
    """Return every problem a loader would hit with these bytes; empty means usable."""
    try:
        glb = parse_glb(data)
    except GlbError as exc:
        return [str(exc)]

    problems: list[str] = []
    if not glb.meshes:
        problems.append("document has no meshes")
    if not glb.materials:
        problems.append("document has no materials")
    if not glb.mesh_nodes:
        problems.append("no node in the scene references a mesh")

    for index, accessor in enumerate(glb.accessors):
        try:
            accessor_elements(glb, index)
        except GlbError as exc:
            problems.append(str(exc))
            continue
        components = TYPE_COMPONENTS[accessor["type"]]
        for key in ("min", "max"):
            values = accessor.get(key)
            if values is None:
                continue
            if len(values) != components:
                problems.append(
                    f"accessor {index} {key} has {len(values)} values, expected {components}"
                )
                continue
            if any(value != value or value in (float("inf"), float("-inf")) for value in values):
                problems.append(f"accessor {index} {key} holds a non-finite value")
            elif key == "max" and len(accessor.get("min", [])) == len(values):
                if any(low > high for low, high in zip(accessor["min"], values)):
                    problems.append(f"accessor {index} min exceeds max")

    for mesh_index, mesh in enumerate(glb.meshes):
        primitives = mesh.get("primitives") or []
        if not primitives:
            problems.append(f"mesh {mesh_index} has no primitives")
        for primitive_index, primitive in enumerate(primitives):
            label = f"mesh {mesh_index} primitive {primitive_index}"
            attributes = primitive.get("attributes") or {}
            if "POSITION" not in attributes:
                problems.append(f"{label} has no POSITION attribute")
                continue
            mode = primitive.get("mode", TRIANGLE_MODE)
            if mode not in VALID_MODES:
                problems.append(f"{label} has invalid primitive mode {mode}")

            try:
                positions = accessor_elements(glb, attributes["POSITION"])
            except GlbError as exc:
                problems.append(f"{label}: {exc}")
                continue
            if not positions:
                problems.append(f"{label} has no vertices")
                continue
            if "NORMAL" in attributes:
                try:
                    normals = accessor_elements(glb, attributes["NORMAL"])
                except GlbError as exc:
                    problems.append(f"{label}: {exc}")
                    continue
                if len(normals) != len(positions):
                    problems.append(
                        f"{label} has {len(normals)} normals for {len(positions)} vertices"
                    )

            if "indices" in primitive:
                indices_index = primitive["indices"]
                if not 0 <= indices_index < len(glb.accessors):
                    problems.append(f"{label} indices point at missing accessor {indices_index}")
                    continue
                component_type = glb.accessors[indices_index].get("componentType")
                if component_type not in INDEX_COMPONENTS:
                    problems.append(
                        f"{label} indices use componentType {component_type}, not an integer width"
                    )
                    continue
                try:
                    top = accessor_max(glb, indices_index)
                except GlbError as exc:
                    problems.append(f"{label}: {exc}")
                    continue
                if top >= len(positions):
                    problems.append(
                        f"{label} index {int(top)} is outside the {len(positions)} vertex range"
                    )
                count = int(glb.accessors[indices_index].get("count", 0))
                if mode == TRIANGLE_MODE and count % 3:
                    problems.append(f"{label} has {count} indices, not a multiple of three")

            material = primitive.get("material")
            if material is not None and not 0 <= material < len(glb.materials):
                problems.append(f"{label} references material {material}, which does not exist")

    for skin_index, skin in enumerate(glb.skins):
        joints = skin.get("joints") or []
        if not joints:
            problems.append(f"skin {skin_index} has no joints")
        for joint in joints:
            if not 0 <= joint < len(glb.nodes):
                problems.append(f"skin {skin_index} references joint node {joint}, which does not exist")
        skeleton = skin.get("skeleton")
        if skeleton is not None and not 0 <= skeleton < len(glb.nodes):
            problems.append(f"skin {skin_index} references skeleton node {skeleton}, which does not exist")
        ibm = skin.get("inverseBindMatrices")
        if ibm is not None:
            if not 0 <= ibm < len(glb.accessors):
                problems.append(f"skin {skin_index} inverseBindMatrices points at missing accessor {ibm}")
            else:
                acc = glb.accessors[ibm]
                if acc.get("type") != "MAT4":
                    problems.append(f"skin {skin_index} inverseBindMatrices uses type {acc.get('type')}, expected MAT4")
                if int(acc.get("count", 0)) < len(joints):
                    problems.append(
                        f"skin {skin_index} inverseBindMatrices has {acc.get('count', 0)} matrices for {len(joints)} joints"
                    )

    for node_index, node in enumerate(glb.nodes):
        if "mesh" in node and not 0 <= node["mesh"] < len(glb.meshes):
            problems.append(f"node {node_index} references mesh {node['mesh']}, which is missing")
        if "skin" in node and not 0 <= node["skin"] < len(glb.skins):
            problems.append(f"node {node_index} references skin {node['skin']}, which does not exist")
        if "mesh" in node and "skin" in node and 0 <= node["mesh"] < len(glb.meshes):
            mesh = glb.meshes[node["mesh"]]
            for primitive_index, primitive in enumerate(mesh.get("primitives") or []):
                attributes = primitive.get("attributes") or {}
                pos_index = attributes.get("POSITION")
                pos_count = int(glb.accessors[pos_index].get("count", 0)) if pos_index is not None and 0 <= pos_index < len(glb.accessors) else None
                for attr in ("JOINTS_0", "WEIGHTS_0"):
                    if attr not in attributes:
                        problems.append(
                            f"skinned node {node_index} mesh {node['mesh']} primitive {primitive_index} has no {attr} attribute"
                        )
                        continue
                    attr_index = attributes[attr]
                    if not 0 <= attr_index < len(glb.accessors):
                        problems.append(f"node {node_index} {attr} points at missing accessor {attr_index}")
                    elif pos_count is not None and int(glb.accessors[attr_index].get("count", 0)) != pos_count:
                        problems.append(
                            f"node {node_index} {attr} has {glb.accessors[attr_index].get('count', 0)} elements for {pos_count} vertices"
                        )
        for child in node.get("children", []):
            if not 0 <= child < len(glb.nodes):
                problems.append(f"node {node_index} has child {child} out of range")
    for scene_index, scene in enumerate(glb.document.get("scenes", [])):
        for root in scene.get("nodes", []):
            if not 0 <= root < len(glb.nodes):
                problems.append(f"scene {scene_index} root {root} is out of range")

    valid_paths = {"translation", "rotation", "scale", "weights"}
    for anim_index, animation in enumerate(glb.animations):
        samplers = animation.get("samplers") or []
        if not samplers:
            problems.append(f"animation {anim_index} has no samplers")
        for sampler_index, sampler in enumerate(samplers):
            s_label = f"animation {anim_index} sampler {sampler_index}"
            inp_idx = sampler.get("input")
            out_idx = sampler.get("output")
            if inp_idx is None or not 0 <= inp_idx < len(glb.accessors):
                problems.append(f"{s_label} input points at missing accessor {inp_idx}")
                continue
            if out_idx is None or not 0 <= out_idx < len(glb.accessors):
                problems.append(f"{s_label} output points at missing accessor {out_idx}")
                continue
            inp_acc = glb.accessors[inp_idx]
            out_acc = glb.accessors[out_idx]
            if inp_acc.get("type") != "SCALAR":
                problems.append(f"{s_label} input uses type {inp_acc.get('type')}, expected SCALAR")
            try:
                times = [elem[0] for elem in accessor_elements(glb, inp_idx)]
            except GlbError as exc:
                problems.append(f"{s_label} input: {exc}")
                continue
            if any(t < 0.0 for t in times):
                problems.append(f"{s_label} has negative keyframe time")
            if any(times[i] > times[i + 1] for i in range(len(times) - 1)):
                problems.append(f"{s_label} timestamps are not monotonic")
            interp = sampler.get("interpolation", "LINEAR")
            expected_out = len(times) * 3 if interp == "CUBICSPLINE" else len(times)
            out_count = int(out_acc.get("count", 0))
            if out_count != expected_out:
                problems.append(
                    f"{s_label} output has {out_count} elements for {len(times)} keyframes"
                )
        channels = animation.get("channels") or []
        if not channels:
            problems.append(f"animation {anim_index} has no channels")
        for chan_index, channel in enumerate(channels):
            c_label = f"animation {anim_index} channel {chan_index}"
            s_idx = channel.get("sampler")
            if s_idx is None or not 0 <= s_idx < len(samplers):
                problems.append(f"{c_label} references missing sampler {s_idx}")
            target = channel.get("target") or {}
            node_idx = target.get("node")
            if node_idx is not None and not 0 <= node_idx < len(glb.nodes):
                problems.append(f"{c_label} target node {node_idx} is out of range")
            path = target.get("path")
            if path not in valid_paths:
                problems.append(f"{c_label} has invalid target path {path!r}")

    return problems


def validate_glb(path: str | Path) -> list[str]:
    """Validate one file on disk; unreadable files report as a single problem."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        return [f"cannot read file: {exc}"]
    return validate_bytes(data)


def summarise(glb: Glb) -> dict[str, int]:
    """Counts worth printing in a check report."""
    vertices = triangles = 0
    for mesh in glb.meshes:
        for primitive in mesh.get("primitives", []):
            positions = primitive.get("attributes", {}).get("POSITION")
            if positions is None:
                continue
            vertex_count = int(glb.accessors[positions].get("count", 0))
            vertices += vertex_count
            if "indices" in primitive:
                index_count = int(glb.accessors[primitive["indices"]].get("count", 0))
            else:
                index_count = vertex_count
            triangles += index_count // 3
    return {
        "meshes": len(glb.meshes),
        "nodes": len(glb.mesh_nodes),
        "materials": len(glb.materials),
        "vertices": vertices,
        "triangles": triangles,
    }
