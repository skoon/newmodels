# Cyberpunk Humanoid Animation Skeleton Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a shared 11-bone rigid-skinned Blender `Armature` (`root` + 10 body-part bones) to all 24 cyberpunk humanoids (12 standard + 12 HD) with clean `.blend`, `.glb`, and `.fbx` exports verified in Blender, Unity, and Godot.

**Architecture:** Define `Bone` and `RigSpec` as `bpy`-free dataclasses in `src/voxelkit/rig.py` attached optionally to `ModelSpec.rig`. When `spec.rig` is set, `src/voxelkit/blender_build.py` constructs a single `Armature` root (`rotation_mode='XYZ'`, explicit bone roll, `use_deform=True`), places the 10 rigid part meshes at `(0, 0, 0)` in model space with `1.0` single-bone vertex weights, and exports `ARMATURE` + `skins` to `.glb` and `.fbx`. `src/voxelkit/glb.py` and `scripts/check_imports.py` validate the exported skins and engine skeletons.

**Tech Stack:** Python 3.13, `uv` / `pytest`, Blender 5.2.3 LTS (`bpy`), glTF 2.0 (`.glb`), FBX (`.fbx`), Unity 6 headless import, Godot 4.7.2 headless import.

**Spec:** `docs/superpowers/specs/2026-12-12-cyberpunk-humanoid-rigging-design.md`

## Global Constraints
- `bpy` may ONLY be imported in `src/voxelkit/blender_build.py` and standalone Blender scripts (`scripts/`).
- Never edit `out/` or `.blend` files by hand; regenerate via Blender build scripts.
- Scope for this phase is strictly the **24 cyberpunk humanoids** (12 standard in `src/models/people/`, 12 HD in `src/hd_models/people/`). Weapons, props, furniture, vehicles, and Fantasy/Sci-Fi themes must keep `spec.rig is None` and build unchanged.
- Do not modify `APPROVED_DIGESTS` or existing voxel grids.
- Standard (`VOXEL_SIZE_M = 0.055`, 32 vox) and HD (`HD_VOXEL_SIZE_M = 0.0275`, 64 vox) rigs must have identical bone positions in meters.
- Blender is not on `PATH`; invoke `& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'` (sandboxed first).

## Review Focus
1. **`root` bone stripped on export (zero vertex weights):** Blender exporters can drop unweighted bones unless `use_deform=True`, `export_def_bones=False` (glTF), and `use_armature_deform_only=False` (FBX) are set. Pinned in Task 5 & Task 6 export tests asserting all 11 joints including `"root"`.
2. **Double-transform offset on skinned meshes in Unity/Godot:** Skinned meshes must sit at local `(0, 0, 0)` with model-space vertices rather than offset to `part.pivot`. Pinned in Task 4, Task 5 (`verify_rig_pose.py`), and Task 6 rest-pose extent/preview checks.
3. **Inconsistent bone roll between upward (`root`/`torso`/`head`) and downward (`arm`/`leg`) bones:** Implicit Blender roll flips local X/Z axes on hanging limbs. Pinned by explicit `Bone.align_z` + `align_roll` in Task 4 and verified by exact posed world-space vertex displacements in Task 5 (`scripts/verify_rig_pose.py`).
4. **Accidental rig leak into Fantasy/Sci-Fi HD themes:** `themes/{fantasy,scifi}/hd_models/common.py` re-export `hd_models.people.base_body.assemble`. Pinned by Task 2 overriding `rig=None` in both theme `common.py` files and asserting `spec.rig is None` for non-cyberpunk themes in `tests/test_rig.py`.
5. **Unity `ImportCheck` failing on skinned FBX (`MeshFilter` count == 0):** Skinned Unity models use `SkinnedMeshRenderer` instead of `MeshFilter`/`MeshRenderer`. Pinned by updating `scripts/check_imports.py` in Task 5 and running `--unity auto` and `--godot auto` in Task 6.

---

## File Structure

| Action | Path | Responsibility |
|---|---|---|
| Create | `docs/superpowers/specs/2026-12-12-cyberpunk-humanoid-rigging-design.md` | Persisted approved design spec |
| Create | `docs/superpowers/plans/2026-12-12-cyberpunk-humanoid-rigging.md` | Persisted implementation plan |
| Create | `src/voxelkit/rig.py` | `Bone`, `RigSpec`, `validate_rig`, `humanoid_rig(scale)` |
| Modify | `src/voxelkit/model.py` | Optional `ModelSpec.rig` + validation hook in `validate_spec` |
| Modify | `src/hd_models/common.py` | Forward `rig` keyword argument in `hd_spec(...)` |
| Modify | `src/models/people/base_body.py` | Attach `HUMANOID_RIG` in `assemble(...)` |
| Modify | `src/hd_models/people/base_body.py` | Attach `HD_HUMANOID_RIG` in `assemble(...)` |
| Modify | `src/themes/fantasy/hd_models/common.py`, `src/themes/scifi/hd_models/common.py` | Keep `rig=None` wrapper on theme `assemble(...)` |
| Modify | `src/voxelkit/glb.py` | Parse & validate glTF `skins`, `inverseBindMatrices`, `JOINTS_0`/`WEIGHTS_0` |
| Modify | `src/voxelkit/blender_build.py` | Build `Armature`, rigid `1.0` skinning, bone-parented markers, GLB/FBX armature export |
| Modify | `scripts/check_imports.py` | Support `SkinnedMeshRenderer` (Unity) and `Skeleton3D` (Godot) reporting |
| Create | `scripts/verify_rig_pose.py` | Headless Blender pose-rotation smoke check for rigid movement & axis sign convention |
| Create | `tests/test_rig.py` | Unit tests for `voxelkit.rig`, cyberpunk rig wiring, theme isolation, and GLB skin validation |
| Modify | `tests/test_exported_models.py`, `tests/test_hd_models.py` | Verify exported rigged GLBs have 11-joint skins including `"root"` |
| Create | `docs/animation-rig.md` | AI animator reference: bone tree, Euler XYZ sign table, copy-paste `bpy` example |

---

### Task 1: Pure-Python Rig Data Model (`src/voxelkit/rig.py` & `src/voxelkit/model.py`)
- [x] Write failing unit tests in `tests/test_rig.py`
- [x] Run `uv run pytest tests/test_rig.py -v` (confirm FAIL)
- [x] Implement `src/voxelkit/rig.py` and `ModelSpec.rig` in `src/voxelkit/model.py`
- [x] Run `uv run pytest tests/test_rig.py tests/test_models.py -k "not export" -v` (confirm PASS)

### Task 2: Wire Cyberpunk Standard & HD Humanoids (Isolate Fantasy & Sci-Fi)
- [x] Add scope & parity tests to `tests/test_rig.py`
- [x] Run `uv run pytest tests/test_rig.py -v` (confirm FAIL)
- [x] Update `src/hd_models/common.py`, `src/models/people/base_body.py`, `src/hd_models/people/base_body.py`, and theme `common.py` files
- [x] Run pure-Python test suite (confirm PASS)

### Task 3: glTF Skin Parsing & Validation (`src/voxelkit/glb.py`)
- [x] Add synthetic GLB skin validation tests to `tests/test_rig.py`
- [x] Run `uv run pytest tests/test_rig.py -k skin -v` (confirm FAIL)
- [x] Implement `Glb.skins`, `Glb.skin_joint_names`, and validation rules in `src/voxelkit/glb.py`
- [x] Run `uv run pytest tests/test_rig.py tests/test_glb.py -v` (confirm PASS)

### Task 4: Blender Armature Builder, Rigid Skinning & Export (`src/voxelkit/blender_build.py`)
- [x] Implement rigged `Armature`, rigid vertex groups, bone-parented markers, and GLB/FBX export flags
- [x] Smoke-build `street_merc` (standard + HD) in headless Blender 5.2
- [x] Inspect both `street_merc` GLBs with `voxelkit.glb`

### Task 5: Pose Verification Script, Engine Import Checks & Export Tests
- [x] Create `scripts/verify_rig_pose.py` and run on `street_merc` standard + HD `.blend` files
- [x] Update `scripts/check_imports.py` for Unity `SkinnedMeshRenderer` and Godot `Skeleton3D`
- [x] Add GLB skin & joint assertions to `tests/test_exported_models.py` and `tests/test_hd_models.py`

### Task 6: Rebuild All 24 Cyberpunk Humanoids & Verify Across Blender, Unity & Godot
- [x] Rebuild all 12 standard cyberpunk people
- [x] Rebuild all 12 HD cyberpunk people
- [x] Run `scripts/verify_rig_pose.py` across representative male & female standard + HD rigs
- [x] Visually inspect representative rebuilt previews (`street_merc`, `hooker`, HD `street_merc`, HD `corp_exec`)
- [x] Run GLB, Godot (`--godot auto`), and Unity (`--unity auto`) import checks

### Task 7: AI Animation Guide (`docs/animation-rig.md`) & Full Test Suite
- [x] Create `docs/animation-rig.md`
- [x] Mark plan checkboxes complete
- [x] Run full `uv run pytest` (confirm 0 failed, 0 skipped)
