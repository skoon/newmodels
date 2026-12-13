"""Blender-only layer: turn ModelSpecs into objects, export them and render previews."""

from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from voxelkit.animation import AnimationClip
from voxelkit.config import EXPORT_FORMATS, PREVIEW_RESOLUTION_PX
from voxelkit.mesher import build_mesh
from voxelkit.model import ModelSpec, Part, Vec3, validate_spec
from voxelkit.palette import PALETTE, PaletteEntry, hex_to_linear_rgb
from voxelkit.rig import Bone
from voxelkit.theme import RenderPreset
from collections.abc import Mapping

BACKDROP_COLOR = (0.012, 0.014, 0.03, 1.0)
AMBIENT_STRENGTH = 1.0
KEY_STRENGTH = 3.5
FILL_STRENGTH = 1.2
BLOOM_STRENGTH = 0.35


def reset_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def material_for(key: str, palette: Mapping[str, PaletteEntry] | None = None) -> bpy.types.Material:
    existing = bpy.data.materials.get(key)
    if existing is not None:
        return existing
    active_palette = palette if palette is not None else PALETTE
    entry = active_palette[key]
    color = (*hex_to_linear_rgb(entry.hex), 1.0)
    material = bpy.data.materials.new(key)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = 0.85
    shader.inputs["Metallic"].default_value = 0.0
    if entry.emission > 0:
        shader.inputs["Emission Color"].default_value = color
        shader.inputs["Emission Strength"].default_value = entry.emission
    return material


def _build_mesh_datablock(
    part: Part,
    voxel_size: float,
    palette: Mapping[str, PaletteEntry] | None = None,
    *,
    greedy: bool = False,
    model_space: bool = False,
) -> bpy.types.Mesh:
    data = build_mesh(part.grid, greedy=greedy)
    origin = (0.0, 0.0, 0.0) if model_space else part.pivot
    vertices = [
        tuple((corner[axis] - origin[axis]) * voxel_size for axis in range(3))
        for corner in data.vertices
    ]
    mesh = bpy.data.meshes.new(part.name)
    mesh.from_pydata(vertices, [], data.faces)
    keys = sorted(set(data.face_keys))
    for key in keys:
        mesh.materials.append(material_for(key, palette))
    slot = {key: index for index, key in enumerate(keys)}
    mesh.polygons.foreach_set("material_index", [slot[key] for key in data.face_keys])
    mesh.update()
    mesh.validate()
    return mesh


def _place(obj: bpy.types.Object, position: Vec3, parent: bpy.types.Object | None,
           parent_position: Vec3, voxel_size: float) -> None:
    obj.parent = parent
    obj.location = tuple((position[i] - parent_position[i]) * voxel_size for i in range(3))


def _topological_bones(bones: tuple[Bone, ...]) -> list[Bone]:
    """Order bones parent-first so every parent EditBone exists before its children."""
    by_name = {bone.name: bone for bone in bones}
    ordered: list[Bone] = []
    visited: set[str] = set()

    def visit(bone: Bone) -> None:
        if bone.name in visited:
            return
        if bone.parent is not None:
            visit(by_name[bone.parent])
        visited.add(bone.name)
        ordered.append(bone)

    for bone in bones:
        visit(bone)
    return ordered


def _build_armature(spec: ModelSpec, scene: bpy.types.Scene) -> bpy.types.Object:
    rig = spec.rig
    assert rig is not None
    arm_data = bpy.data.armatures.new(rig.name)
    arm_obj = bpy.data.objects.new(spec.name, arm_data)
    arm_obj.location = (0.0, 0.0, 0.0)
    scene.collection.objects.link(arm_obj)

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    edit_bones: dict[str, bpy.types.EditBone] = {}
    for bone in _topological_bones(rig.bones):
        eb = arm_data.edit_bones.new(bone.name)
        eb.head = Vector(bone.head) * spec.voxel_size
        eb.tail = Vector(bone.tail) * spec.voxel_size
        eb.use_connect = False
        if bone.parent is not None:
            eb.parent = edit_bones[bone.parent]
        eb.align_roll(Vector(bone.align_z))
        eb.use_deform = True
        edit_bones[bone.name] = eb

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
    return arm_obj


def _apply_animations(
    arm_obj: bpy.types.Object,
    clips: tuple[AnimationClip, ...],
    scene: bpy.types.Scene,
) -> None:
    """Create one fake-user Blender Action per clip on ``arm_obj`` and leave rest pose active."""
    if not clips:
        return
    scene.render.fps = clips[0].fps
    scene.frame_start = 0
    scene.frame_end = max(clip.frame_end for clip in clips)

    anim_data = arm_obj.animation_data_create()
    edit_prefs = bpy.context.preferences.edit
    prev_interp = edit_prefs.keyframe_new_interpolation_type
    edit_prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        for clip in clips:
            action = bpy.data.actions.new(name=clip.name)
            action.use_fake_user = True
            slot = action.slots.new(id_type="OBJECT", name=arm_obj.name)
            anim_data.action = action
            anim_data.action_slot = slot
            for bone_name, frames in clip.tracks.items():
                pb = arm_obj.pose.bones[bone_name]
                for frame_idx, kf in enumerate(frames):
                    if kf.location is not None:
                        pb.location = kf.location
                        pb.keyframe_insert(data_path="location", frame=frame_idx)
                    if kf.rotation_euler is not None:
                        pb.rotation_euler = kf.rotation_euler
                        pb.keyframe_insert(data_path="rotation_euler", frame=frame_idx)
            for pb in arm_obj.pose.bones:
                pb.location = (0.0, 0.0, 0.0)
                pb.rotation_euler = (0.0, 0.0, 0.0)
        anim_data.action = None
        scene.frame_set(0)
    finally:
        edit_prefs.keyframe_new_interpolation_type = prev_interp


def _bind_part_to_bone(
    obj: bpy.types.Object, arm_obj: bpy.types.Object, bone_name: str
) -> None:
    """Assign 100% rigid weight of all vertices to ``bone_name`` on ``arm_obj``."""
    vg = obj.vertex_groups.new(name=bone_name)
    vert_count = len(obj.data.vertices)
    if vert_count > 0:
        vg.add(list(range(vert_count)), 1.0, "REPLACE")
    mod = obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj


def _build_rigged_model(
    spec: ModelSpec, scene: bpy.types.Scene, palette: Mapping[str, PaletteEntry] | None
) -> list[bpy.types.Object]:
    rig = spec.rig
    assert rig is not None
    arm_obj = _build_armature(spec, scene)
    bindings = rig.binding_map()
    objects: list[bpy.types.Object] = []

    for part in spec.parts:
        mesh = _build_mesh_datablock(
            part,
            spec.voxel_size,
            palette,
            greedy=spec.greedy_mesh,
            model_space=True,
        )
        obj = bpy.data.objects.new(part.name, mesh)
        scene.collection.objects.link(obj)
        obj.parent = arm_obj
        obj.location = (0.0, 0.0, 0.0)
        _bind_part_to_bone(obj, arm_obj, bindings[part.name])
        objects.append(obj)

    if spec.markers:
        bpy.context.view_layer.update()
        root_bone_name = rig.bones[0].name
        for marker in spec.markers:
            empty = bpy.data.objects.new(marker.name, None)
            empty.empty_display_size = spec.voxel_size * 2
            scene.collection.objects.link(empty)
            bone_name = (
                bindings.get(marker.parent, marker.parent)
                if marker.parent is not None
                else root_bone_name
            )
            empty.parent = arm_obj
            empty.parent_type = "BONE"
            empty.parent_bone = bone_name
            bpy.context.view_layer.update()
            empty.matrix_world = Matrix.Translation(Vector(marker.position) * spec.voxel_size)
            objects.append(empty)

    if spec.animations:
        _apply_animations(arm_obj, spec.animations, scene)

    return [arm_obj, *objects]


def build_model(spec: ModelSpec, scene: bpy.types.Scene, palette: Mapping[str, PaletteEntry] | None = None) -> list[bpy.types.Object]:
    """Create the spec's objects in the scene. The first returned object is the root."""
    validate_spec(spec)
    if spec.rig is not None:
        return _build_rigged_model(spec, scene, palette)
    collection = scene.collection
    objects: dict[str, bpy.types.Object] = {}
    positions: dict[str, Vec3] = {}

    if len(spec.parts) == 1:
        root_name = spec.parts[0].name
    else:
        root_name = spec.name
        objects[root_name] = bpy.data.objects.new(root_name, None)
        positions[root_name] = (0.0, 0.0, 0.0)
        collection.objects.link(objects[root_name])

    for part in spec.parts:
        obj = bpy.data.objects.new(
            part.name,
            _build_mesh_datablock(part, spec.voxel_size, palette, greedy=spec.greedy_mesh),
        )
        collection.objects.link(obj)
        objects[part.name] = obj
        positions[part.name] = part.pivot

    for part in spec.parts:
        if part.name == root_name:
            continue
        parent_name = part.parent or root_name
        _place(objects[part.name], part.pivot, objects[parent_name],
               positions[parent_name], spec.voxel_size)

    for marker in spec.markers:
        empty = bpy.data.objects.new(marker.name, None)
        empty.empty_display_size = spec.voxel_size * 2
        collection.objects.link(empty)
        parent_name = marker.parent or root_name
        _place(empty, marker.position, objects[parent_name],
               positions[parent_name], spec.voxel_size)
        objects[marker.name] = empty

    root = objects.pop(root_name)
    return [root, *objects.values()]


def _select_only(objects: list[bpy.types.Object]) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def export_model(objects: list[bpy.types.Object], base_path: Path) -> list[Path]:
    """Export the objects in every configured format; returns the written files."""
    _select_only(objects)
    has_animations = any(obj.type == "ARMATURE" for obj in objects) and bool(bpy.data.actions)
    written: list[Path] = []
    for fmt in EXPORT_FORMATS:
        path = base_path.with_suffix(f".{fmt}")
        if fmt == "glb":
            bpy.ops.export_scene.gltf(
                filepath=str(path),
                export_format="GLB",
                use_selection=True,
                export_skins=True,
                export_def_bones=False,
                export_animations=has_animations,
                export_animation_mode="ACTIONS",
                export_nla_strips=False,
                export_rest_position_armature=True,
                export_optimize_animation_size=True,
                export_optimize_animation_keep_anim_armature=False,
                export_optimize_animation_keep_anim_object=False,
            )
        elif fmt == "fbx":
            bpy.ops.export_scene.fbx(
                filepath=str(path),
                use_selection=True,
                object_types={"ARMATURE", "MESH", "EMPTY"},
                apply_scale_options="FBX_SCALE_UNITS",
                mesh_smooth_type="FACE",
                add_leaf_bones=False,
                use_armature_deform_only=False,
                bake_anim=has_animations,
                bake_anim_use_all_actions=has_animations,
                bake_anim_use_nla_strips=False,
                bake_anim_simplify_factor=0.0,
            )
        else:
            raise ValueError(f"unsupported export format {fmt!r}")
        written.append(path)
    return written


def _world_bounds(spec: ModelSpec) -> tuple[Vector, Vector]:
    lows, highs = zip(*(part.grid.bounds() for part in spec.parts))
    # a single-part model has its pivot at the world origin
    offset = Vector(spec.parts[0].pivot if len(spec.parts) == 1 else (0.0, 0.0, 0.0))
    lo = (Vector([min(axis) for axis in zip(*lows)]) - offset) * spec.voxel_size
    hi = (Vector([max(axis) + 1 for axis in zip(*highs)]) - offset) * spec.voxel_size
    return lo, hi


def _add_sun(scene: bpy.types.Scene, name: str, toward_light: Vector, energy: float) -> None:
    data = bpy.data.lights.new(name, "SUN")
    data.energy = energy
    sun = bpy.data.objects.new(name, data)
    _aim(sun, -toward_light.normalized())
    scene.collection.objects.link(sun)


def _aim(obj: bpy.types.Object, direction: Vector) -> None:
    """Point the object's -Z axis (camera and light forward) along direction."""
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def _add_bloom(scene: bpy.types.Scene, bloom_strength: float = BLOOM_STRENGTH) -> None:
    tree = bpy.data.node_groups.new("PreviewBloom", "CompositorNodeTree")
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    output = tree.nodes.new("NodeGroupOutput")
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Threshold"].default_value = 1.0
    glare.inputs["Strength"].default_value = bloom_strength
    glare.inputs["Size"].default_value = 0.5
    tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], output.inputs["Image"])
    scene.compositing_node_group = tree


def setup_preview(scene: bpy.types.Scene, spec: ModelSpec, preset: RenderPreset | None = None) -> None:
    """Add camera, light and dark backdrop framing the whole model."""
    active_preset = preset or RenderPreset()
    lo, hi = _world_bounds(spec)
    centre = (lo + hi) / 2
    diagonal = (hi - lo).length
    toward_camera = Vector(spec.preview_dir).normalized()

    camera_data = bpy.data.cameras.new("PreviewCamera")
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = diagonal * 1.1
    camera_data.clip_end = diagonal * 20
    camera = bpy.data.objects.new("PreviewCamera", camera_data)
    camera.location = centre + toward_camera * diagonal * 5
    _aim(camera, -toward_camera)
    scene.collection.objects.link(camera)
    scene.camera = camera

    # key from the camera's upper left, weaker fill from its right
    up = Vector((0.0, 0.0, 1.0))
    right = (-toward_camera).cross(up).normalized()
    _add_sun(scene, "PreviewKey", toward_camera * 0.6 - right * 0.5 + up * 0.9, active_preset.key_strength)
    _add_sun(scene, "PreviewFill", toward_camera * 0.6 + right * 0.8 + up * 0.2, active_preset.fill_strength)

    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = active_preset.backdrop_color
    background.inputs["Strength"].default_value = active_preset.ambient_strength
    scene.world = world

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = active_preset.resolution_px
    scene.render.resolution_y = active_preset.resolution_px
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    _add_bloom(scene, active_preset.bloom_strength)


def render_preview(scene: bpy.types.Scene, path: Path) -> None:
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def build_and_export(
    spec: ModelSpec,
    out_dir: Path,
    palette: Mapping[str, PaletteEntry] | None = None,
    preset: RenderPreset | None = None,
) -> None:
    """Build one spec from scratch and write its .blend, exports and preview PNG."""
    scene = reset_scene()
    objects = build_model(spec, scene, palette)
    model_dir = out_dir / spec.category
    preview_dir = out_dir / "previews"
    model_dir.mkdir(parents=True, exist_ok=True)
    preview_dir.mkdir(parents=True, exist_ok=True)

    base_path = model_dir / spec.name
    export_model(objects, base_path)
    bpy.ops.wm.save_as_mainfile(filepath=str(base_path.with_suffix(".blend")))
    setup_preview(scene, spec, preset)
    render_preview(scene, preview_dir / f"{spec.name}.png")
