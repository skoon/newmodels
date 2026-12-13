# Design: Cyberpunk Humanoid Animation Skeleton (Approach A)

## 1. Intent & Why
Add a real Blender `Armature` with rigid skinning to every cyberpunk humanoid (standard and 2× HD) so an AI can author reusable Blender `Action`s (walk, idle, run, attack, etc.) once and apply them across all 24 characters, with clean exports for **both** Blender rendering and Unity (`.fbx`) / Godot (`.glb`).

## 2. Scope, Non-Goals & Anti-Goals
- **In scope:**
  - All **12 standard cyberpunk people** (`src/models/registry.py`) and **12 HD cyberpunk people** (`src/hd_models/registry.py`) — 24 models total.
  - Pure-Python rig data structures in `voxelkit`, Blender `Armature` construction & rigid `1.0` per-part skinning, GLB/FBX armature export, GLB skin validation, Unity/Godot import checks, unit/export tests, and an AI animator guide (`docs/animation-rig.md`).
- **Non-goals (for this phase):**
  - Weapons, props, furniture, vehicles, and Fantasy/Sci-Fi themes (the `RigSpec` API is generic so turning them on later is a one-line wiring change per rig).
  - Bundling finished animation clips inside the exported models (models export in clean Rest Pose so AI animation scripts start from a blank slate).
- **Anti-goals:**
  - Any mesh stretching, bending, or voxel shearing when joints rotate.
  - Breaking existing `APPROVED_DIGESTS`, per-part mesh names/extents, or visual rest-pose renders.
  - Exporting unusable/broken skeletons into Unity (`SkinnedMeshRenderer`) or Godot (`Skeleton3D`).

## 3. Approaches Considered
- **Approach A — 11-Bone Rigid-Skinned Per-Part Rig *(Picked)*:** One `Armature` (`root` + 10 part bones) driving the 10 existing separate meshes, each weighted `1.0` rigidly to its single bone. Keeps existing per-part tests & node names intact while exporting real `Skeleton3D` / `SkinnedMeshRenderer` rigs.
- **Approach B — 11-Bone Single Merged Skinned Mesh:** Same skeleton, merged into 1 mesh for fewer draw calls, but breaks existing per-part mesh test contracts and per-part toggling. Easy to add later as an optional export mode if crowd draw calls ever matter.
- **Approach C — 15-Bone Standard Humanoid Rig:** Splits hands, feet, and hips/chest for Unity Humanoid/Mixamo retargeting, but requires sculpting voxel seams and redesigning the core 10-part archetype contract.
- *(Ruled out)* **Bone-parented meshes without skin weights:** Blender's glTF exporter omits glTF `skins` for bone-parented meshes, so Godot will not create a `Skeleton3D`.

## 4. Technical Design

### 4.1 Pure-Python Rig Data (`src/voxelkit/rig.py` & `src/voxelkit/model.py`)
- Immutable `bpy`-free dataclasses:
  - `Bone(name: str, head: Vec3, tail: Vec3, parent: str | None = None, align_z: Vec3 = (0.0, -1.0, 0.0))` — coordinates in model voxel space (scaled by `spec.voxel_size`, matching `Part.pivot`).
  - `RigSpec(name: str, bones: tuple[Bone, ...], part_bindings: tuple[tuple[str, str], ...])` — explicit `part_name -> bone_name` binding map.
- Optional `rig: RigSpec | None = None` on `ModelSpec` (defaults to `None`, so untouched models build byte-for-byte identically and `APPROVED_DIGESTS` stays untouched).
- `validate_spec(spec)` checks unique bone names, non-zero bone lengths, valid acyclic parent tree, and valid complete `part_bindings`.

### 4.2 Shared 11-Bone Humanoid Rig (Standard & HD)
Standard (32-vox at 0.055 m) and HD (64-vox at 0.0275 m) share **identical meter-space bone positions**:

```text
root          (0, 0, 0)     -> (0, 0, 4)      [parent: None]
└── torso     (0, 0, 11)    -> (0, 0, 24)     [parent: root]
    ├── head          (0, 0, 24)    -> (0, 0, 32)
    ├── upper_arm_R   (-5.5, 0, 22) -> (-5.5, 0, 17)
    │   └── lower_arm_R (-5.5, 0, 17) -> (-5.5, 0, 11)
    ├── upper_arm_L   (5.5, 0, 22)  -> (5.5, 0, 17)
    │   └── lower_arm_L (5.5, 0, 17)  -> (5.5, 0, 11)
    ├── upper_leg_R   (-2.5, 0, 11) -> (-2.5, 0, 5)
    │   └── lower_leg_R (-2.5, 0, 5)  -> (-2.5, 0, 0)
    └── upper_leg_L   (2.5, 0, 11)  -> (2.5, 0, 5)
        └── lower_leg_L (2.5, 0, 5)   -> (2.5, 0, 0)
```
*(HD coordinates are exact 2× values; every limb's `head` sits on its parent's `tail` and matches its `Part.pivot`.)*

- **AI-friendly Pose Mode defaults:**
  - Every `PoseBone` uses `rotation_mode = 'XYZ'` (Euler XYZ).
  - Explicit bone roll (`align_z`): upward bones (`root`, `torso`, `head`) align local `+Z` to `-Y` (forward); downward limb bones align local `+Z` to `+Y` (back). Result: **every bone's local `+X` is world `+X` (the left-right pitch hinge)** and local `+Y` runs along the bone.

### 4.3 Blender Build & Export (`src/voxelkit/blender_build.py`)
When `spec.rig is not None`:
1. Create an `Armature` object named `spec.name` at `(0, 0, 0)` (replacing the empty root), build EditBones in `spec.voxel_size` meters, apply `align_roll`, set `use_deform = True` on all 11 bones (including `root`), and set `rotation_mode = 'XYZ'` on all PoseBones.
2. Build each `Part` mesh at `location = (0, 0, 0)` with model-space vertices (`corner * voxel_size`).
3. Parent each mesh object to the `Armature`, add an `ARMATURE` modifier, and assign all vertices to a single vertex group (`bone_name`) with weight `1.0`.
4. Parent any `Marker`s via `parent_type = 'BONE'` to their target bone.
5. Export GLB (`export_skins=True, export_def_bones=False`) and FBX (`object_types={"ARMATURE", "MESH", "EMPTY"}, add_leaf_bones=False, use_armature_deform_only=False`).

### 4.4 Validation & Engine Checks
- `src/voxelkit/glb.py`: validate glTF `skins` (`joints`, `inverseBindMatrices` `MAT4`, `JOINTS_0`/`WEIGHTS_0`).
- `scripts/check_imports.py`: Unity counts both `MeshFilter`/`MeshRenderer` and `SkinnedMeshRenderer`; Godot reports `Skeleton3D` and bone counts.
- Tests & checks: pure-Python rig unit tests, GLB skin assertions, headless Blender pose-rotation smoke check (`scripts/verify_rig_pose.py`), `--unity auto` and `--godot auto` checks, and full `pytest`.

## 5. Technical Calls
1. Include a floor-level `root` bone at `(0, 0, 0)` above `torso` for root-motion walks/jumps/turns.
2. Default every `PoseBone` to Euler `'XYZ'` with unified local `+X` pitch axes.
3. Wire both standard (12) and HD (12) cyberpunk humanoids in one pass.
4. Export models in clean Rest Pose with no baked placeholder animations.
