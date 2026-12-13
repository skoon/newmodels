# Animating Voxel Characters & Monsters in Blender

**84 rigged models** across all 5 themes export with a rigid-skinned Blender `Armature` (named after the character) and crisp `1.0`-weight single-bone vertex groups so limbs rotate cleanly with zero voxel stretching. Standard (`0.055` m/voxel) and 2x HD (`0.0275` m/voxel) variants share identical meter-space bone positions and local axes where they use the same archetype rig, so a single Blender `Action` drives them without retargeting.

---

## Coverage Across All 5 Themes (84 Models)

| Theme | Rigged Models | Rig Type(s) |
|---|---|---|
| `cyberpunk` | **36** (12 SD + 24 HD people) | `humanoid_rig` (11 bones, 1.76 m) |
| `fantasy` | **14** (3 SD people + 3 HD people + 8 HD monsters) | `humanoid_rig` (10), `goblin_rig` (2), `spider_rig` (2) |
| `scifi` | **6** (3 SD + 3 HD people) | `humanoid_rig` (11 bones, 1.76 m) |
| `superhero` | **6** (3 SD + 3 HD people) | `humanoid_rig` (11 bones, 1.76 m) |
| `retro` | **22** HD (9 characters × 2 + `security_bot` × 2 + `rust_walker` × 2) | `retro_humanoid_rig` (12 bones) |

All non-character categories (`furniture`, `props`, `structures`, `vehicles`, `weapons`), as well as Retro's 10 non-humanoid enemies (`spider_drone`, `wall_turret`, `grappler`, `mini_drone`, `robot_vacuum`, `brood_*`, `cube_sentinel`, `spark_mites`), remain unrigged (`spec.rig is None`).

Every `PoseBone` defaults to **Euler `'XYZ'`**.

---

## 1. Standard & HD Humanoid (`humanoid_rig`, 11 bones, 1.76 m)

Used by **58 models**: all Cyberpunk, Sci-Fi, and Superhero people (SD + HD), Fantasy SD & HD people (`knight`, `wizard`, `rogue`), and Fantasy HD bipedal monsters (`orc_warrior`, `orc_shaman`, `skeleton_warrior`, `skeleton_mage`).

Characters rest standing on `z = 0`, facing **`-Y`** (forward), with right side on `-X`, left side on `+X`, and `+Z` up. Each of the 10 mesh parts (`torso`, `head`, `upper_arm_R/L`, `lower_arm_R/L`, `upper_leg_R/L`, `lower_leg_R/L`) is rigidly bound (`1.0` weight) to its single matching bone.

| Bone | Parent | Bound Mesh | Std Voxel Head → Tail | HD Voxel Head → Tail | Meter Head → Tail |
|---|---|---|---|---|---|
| `root` | — | *(unweighted root)* | `(0, 0, 0) → (0, 0, 4)` | `(0, 0, 0) → (0, 0, 8)` | `(0, 0, 0) → (0, 0, 0.22)` |
| `torso` | `root` | `torso` | `(0, 0, 11) → (0, 0, 24)` | `(0, 0, 22) → (0, 0, 48)` | `(0, 0, 0.605) → (0, 0, 1.32)` |
| `head` | `torso` | `head` | `(0, 0, 24) → (0, 0, 32)` | `(0, 0, 48) → (0, 0, 64)` | `(0, 0, 1.32) → (0, 0, 1.76)` |
| `upper_arm_R` | `torso` | `upper_arm_R` | `(-5.5, 0, 22) → (-5.5, 0, 17)` | `(-11, 0, 44) → (-11, 0, 34)` | `(-0.3025, 0, 1.21) → (-0.3025, 0, 0.935)` |
| `lower_arm_R` | `upper_arm_R` | `lower_arm_R` | `(-5.5, 0, 17) → (-5.5, 0, 11)` | `(-11, 0, 34) → (-11, 0, 22)` | `(-0.3025, 0, 0.935) → (-0.3025, 0, 0.605)` |
| `upper_arm_L` | `torso` | `upper_arm_L` | `(5.5, 0, 22) → (5.5, 0, 17)` | `(11, 0, 44) → (11, 0, 34)` | `(0.3025, 0, 1.21) → (0.3025, 0, 0.935)` |
| `lower_arm_L` | `upper_arm_L` | `lower_arm_L` | `(5.5, 0, 17) → (5.5, 0, 11)` | `(11, 0, 34) → (11, 0, 22)` | `(0.3025, 0, 0.935) → (0.3025, 0, 0.605)` |
| `upper_leg_R` | `torso` | `upper_leg_R` | `(-2.5, 0, 11) → (-2.5, 0, 5)` | `(-5, 0, 22) → (-5, 0, 10)` | `(-0.1375, 0, 0.605) → (-0.1375, 0, 0.275)` |
| `lower_leg_R` | `upper_leg_R` | `lower_leg_R` | `(-2.5, 0, 5) → (-2.5, 0, 0)` | `(-5, 0, 10) → (-5, 0, 0)` | `(-0.1375, 0, 0.275) → (-0.1375, 0, 0)` |
| `upper_leg_L` | `torso` | `upper_leg_L` | `(2.5, 0, 11) → (2.5, 0, 5)` | `(5, 0, 22) → (5, 0, 10)` | `(0.1375, 0, 0.605) → (0.1375, 0, 0.275)` |
| `lower_leg_L` | `upper_leg_L` | `lower_leg_L` | `(2.5, 0, 5) → (2.5, 0, 0)` | `(5, 0, 10) → (5, 0, 0)` | `(0.1375, 0, 0.275) → (0.1375, 0, 0)` |

### Euler `'XYZ'` Rotation Conventions (`humanoid_rig`, `goblin_rig`, `retro_humanoid_rig`)

Every upright/limb `PoseBone` aligns local `+X` with world `+X` (the left–right pitch hinge):

| Bone Group | Axis | Positive (`+`) | Negative (`-`) | Notes |
|---|---|---|---|---|
| `root`, `pelvis`, `torso`, `head` *(point `+Z` up)* | `X` | Pitch **forward** (`-Y`) | Pitch **backward** (`+Y`) | Bow / head nod |
| `root`, `pelvis`, `torso`, `head` | `Y` | Yaw **left** (`+X`) | Yaw **right** (`-X`) | Look / turn |
| `root`, `pelvis`, `torso`, `head` | `Z` | Lean **right** (`-X`) | Lean **left** (`+X`) | Side tilt |
| Limb bones (`upper_*`/`lower_*`, `arm_*`/`forearm_*`, `leg_*`/`shin_*`) *(hang `-Z` down)* | `X` | Swing **backward** (`+Y`) | Swing **forward** (`-Y`) | Forward walk/reach = **negative X** |
| Limb bones | `Y` | Twist along limb axis | Twist opposite | Arm/leg twist |
| Limb bones | `Z` | Tip swings **right** (`-X`) | Tip swings **left** (`+X`) | Raise R arm out = `+Z`; L arm out = `-Z` |

- **Root motion:** Key `root.location` (e.g. `+Z` jump arc, `-Y` forward stride, or slight `+Z` bob) rather than translating `torso`/`pelvis` off origin unless doing an in-place crouch (`z < 0`).
- **Blocky bends:** For natural elbow/knee bends, keep forearm/shin/lower-limb rotations around `rotation_euler.x <= 0` (swinging forward relative to upper segment) rather than hyper-extending backward.

---

## 2. Goblin (`goblin_rig`, 11 bones, 1.21 m)

Used by **2 models**: Fantasy HD `goblin_raider` and `goblin_shaman` (44 HD voxels tall at `0.0275` m/voxel = **1.21 m**).

Uses the exact same 11 bone names, hierarchy, part bindings, and Euler `'XYZ'` conventions as `humanoid_rig`, scaled to goblin proportions:

| Bone | Parent | HD Voxel Head → Tail | Meter Head → Tail |
|---|---|---|---|
| `root` | — | `(0, 0, 0) → (0, 0, 6)` | `(0, 0, 0) → (0, 0, 0.165)` |
| `torso` | `root` | `(0, 0, 14) → (0, 0, 31)` | `(0, 0, 0.385) → (0, 0, 0.8525)` |
| `head` | `torso` | `(0, 0, 31) → (0, 0, 44)` | `(0, 0, 0.8525) → (0, 0, 1.21)` |
| `upper_arm_R` | `torso` | `(-8, 0, 29) → (-8, 0, 21)` | `(-0.22, 0, 0.7975) → (-0.22, 0, 0.5775)` |
| `lower_arm_R` | `upper_arm_R` | `(-8, 0, 21) → (-8, 0, 13)` | `(-0.22, 0, 0.5775) → (-0.22, 0, 0.3575)` |
| `upper_arm_L` | `torso` | `(8, 0, 29) → (8, 0, 21)` | `(0.22, 0, 0.7975) → (0.22, 0, 0.5775)` |
| `lower_arm_L` | `upper_arm_L` | `(8, 0, 21) → (8, 0, 13)` | `(0.22, 0, 0.5775) → (0.22, 0, 0.3575)` |
| `upper_leg_R` | `torso` | `(-4, 0, 14) → (-4, 0, 7)` | `(-0.11, 0, 0.385) → (-0.11, 0, 0.1925)` |
| `lower_leg_R` | `upper_leg_R` | `(-4, 0, 7) → (-4, 0, 0)` | `(-0.11, 0, 0.1925) → (-0.11, 0, 0)` |
| `upper_leg_L` | `torso` | `(4, 0, 14) → (4, 0, 7)` | `(0.11, 0, 0.385) → (0.11, 0, 0.1925)` |
| `lower_leg_L` | `upper_leg_L` | `(4, 0, 7) → (4, 0, 0)` | `(0.11, 0, 0.1925) → (0.11, 0, 0)` |

---

## 3. Spider (`spider_rig`, 11 bones)

Used by **2 models**: Fantasy HD `giant_spider` and `venom_spider` (2x HD, `0.0275` m/voxel).

| Bone | Parent | Bound Mesh | HD Voxel Head → Tail | `align_z` |
|---|---|---|---|---|
| `root` | — | *(unweighted root)* | `(0, 0, 0) → (0, 0, 6)` | `(0, -1, 0)` |
| `cephalothorax` | `root` | `cephalothorax` | `(0, -4, 8) → (0, -12, 8)` | `(0, 0, 1)` |
| `abdomen` | `cephalothorax` | `abdomen` | `(0, 3, 9) → (0, 21, 12)` | `(0, 0, 1)` |
| `leg_R1`..`leg_R4` | `cephalothorax` | `leg_R1`..`leg_R4` | `(-8, y_hip, 8.5) → (-18, y_hip, 8.5)` | `(0, 0, 1)` |
| `leg_L1`..`leg_L4` | `cephalothorax` | `leg_L1`..`leg_L4` | `(8, y_hip, 8.5) → (18, y_hip, 8.5)` | `(0, 0, 1)` |

Hip `y_hip` offsets for pairs `1..4` are `(-9.0, -6.0, -3.0, 0.0)`.

Because both `leg_R*` (tail `-X`) and `leg_L*` (tail `+X`) align local `+Z` to `(0, 0, 1)`:

- **`+X` rotation lifts both right and left legs upward (`+Z`)** (step raise).
- **`Z` rotation sweeps legs horizontally forward/backward** (`-Y` / `+Y`).

---

## 4. Retro Humanoid & Rust Walker (`retro_humanoid_rig`, 12 bones)

Used by **22 Retro HD models** (`0.0275` m/voxel, `clean` and `worn` variants):
- **9 characters + `security_bot`** (20 models, 64 HD voxels / **1.76 m** tall, armature `"retro_humanoid"`).
- **`rust_walker`** (2 models, 80 HD voxels / **2.20 m** tall, armature `"rust_walker"`).

Each binds all **11 mesh parts** under `root` → `pelvis`:

- `root` *(unweighted root, `(0, 0, 0) → (0, 0, 8)`)*
  - `pelvis`
    - `torso` → `head`, `arm_r` → `forearm_r`, `arm_l` → `forearm_l`
    - `leg_r` → `shin_r`, `leg_l` → `shin_l`

Euler `'XYZ'` conventions match `humanoid_rig` (`pelvis`/`torso`/`head` point `+Z` up; limbs hang `-Z` down). Attachment markers are **bone-parented (`parent_type = "BONE"`)** so empties follow posed limbs automatically:
- `hand_r` → `forearm_r`, `hand_l` → `forearm_l`
- `light_dome` → `head` (characters with helmet domes)
- `light_lamp` → `arm_r` (`security_bot`)

---

## Example Blender `bpy` Animation Script

```python
import bpy

bpy.ops.wm.open_mainfile(filepath="out/hd/people/street_merc.blend")
arm = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
arm.animation_data_create()
action = bpy.data.actions.new(name="walk_cycle")
arm.animation_data.action = action

def key_rot(bone_name: str, frame: int, xyz: tuple[float, float, float]) -> None:
    pb = arm.pose.bones[bone_name]
    pb.rotation_euler = xyz
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)

# Simple 24-frame looping walk stride at 24 fps
poses = {
    1:  (-0.55,  0.55, 0.35, -0.35, -0.25),  # L leg fwd, R arm fwd
    13: ( 0.55, -0.55, -0.35, 0.35, -0.25),  # R leg fwd, L arm fwd
    25: (-0.55,  0.55, 0.35, -0.35, -0.25),
}
for frame, (leg_l, leg_r, arm_l, arm_r, knee) in poses.items():
    key_rot("upper_leg_L", frame, (leg_l, 0.0, 0.0))
    key_rot("upper_leg_R", frame, (leg_r, 0.0, 0.0))
    key_rot("lower_leg_L", frame, (max(0.0, -leg_l) * 0.6 + 0.1, 0.0, 0.0))
    key_rot("lower_leg_R", frame, (max(0.0, -leg_r) * 0.6 + 0.1, 0.0, 0.0))
    key_rot("upper_arm_L", frame, (arm_l, 0.0, 0.0))
    key_rot("upper_arm_R", frame, (arm_r, 0.0, 0.0))
    key_rot("lower_arm_L", frame, (knee, 0.0, 0.0))
    key_rot("lower_arm_R", frame, (knee, 0.0, 0.0))

# Export animated character to GLB and FBX
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
for child in arm.children:
    child.select_set(True)
bpy.context.view_layer.objects.active = arm

bpy.ops.export_scene.gltf(
    filepath="street_merc_walk.glb",
    export_format="GLB",
    use_selection=True,
    export_skins=True,
    export_def_bones=False,
    export_animations=True,
)
bpy.ops.export_scene.fbx(
    filepath="street_merc_walk.fbx",
    use_selection=True,
    object_types={"ARMATURE", "MESH", "EMPTY"},
    apply_scale_options="FBX_SCALE_UNITS",
    mesh_smooth_type="FACE",
    add_leaf_bones=False,
    use_armature_deform_only=False,
    bake_anim=True,
)
```
