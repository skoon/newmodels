# Animating Cyberpunk Humanoids in Blender

Every cyberpunk humanoid—all **12 standard** (`out/people/*.blend`) and **12 HD** (`out/hd/people/*.blend`) archetypes—exports with an identical 11-bone `Armature` (named after the character, datablock `"humanoid"`). Because standard (`0.055` m/voxel, 32 tall) and HD (`0.0275` m/voxel, 64 tall) share exact **meter-space bone positions and local axes**, a single Blender `Action` drives all 24 characters interchangeably without retargeting.

---

## Bone Hierarchy & Rest Coordinates

Characters rest standing on `z = 0`, facing **`-Y`** (forward), with right side on `-X`, left side on `+X`, and `+Z` up (height **1.76 m**). Each of the 10 mesh parts (`head`, `torso`, `upper_arm_R/L`, `lower_arm_R/L`, `upper_leg_R/L`, `lower_leg_R/L`) is rigidly bound (`1.0` weight) to its single matching bone so limbs rotate crisply with zero voxel stretching.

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

---

## Pose Bone Rotation Conventions (`rotation_mode = 'XYZ'`)

Every `PoseBone` defaults to **Euler `'XYZ'`** with local `+X` aligned to **world `+X`** (the left–right pitch hinge).

| Bone Group | Axis | Positive (`+`) | Negative (`-`) | Notes |
|---|---|---|---|---|
| `root`, `torso`, `head` *(point `+Z` up)* | `X` | Pitch **forward** (`-Y`) | Pitch **backward** (`+Y`) | Bow / head nod |
| `root`, `torso`, `head` | `Y` | Yaw **left** (`+X`) | Yaw **right** (`-X`) | Look / turn |
| `root`, `torso`, `head` | `Z` | Lean **right** (`-X`) | Lean **left** (`+X`) | Side tilt |
| `upper_arm_*`, `lower_arm_*`, `upper_leg_*`, `lower_leg_*` *(hang `-Z` down)* | `X` | Swing **backward** (`+Y`) | Swing **forward** (`-Y`) | Forward walk/reach = **negative X** |
| `upper_arm_*`, `lower_arm_*`, `upper_leg_*`, `lower_leg_*` | `Y` | Twist along limb axis | Twist opposite | Arm/leg twist |
| `upper_arm_*`, `lower_arm_*`, `upper_leg_*`, `lower_leg_*` | `Z` | Tip swings **right** (`-X`) | Tip swings **left** (`+X`) | Raise R arm out = `+Z`; L arm out = `-Z` |

- **Root motion:** Key `root.location` (e.g. `+Z` jump arc, `-Y` forward stride, or slight `+Z` bob) rather than translating `torso` off origin unless doing an in-place crouch (`torso.location.z < 0`).
- **Blocky bends:** For natural elbow/knee bends, keep forearm/shin rotations around `rotation_euler.x <= 0` (swinging forward relative to upper segment) rather than hyper-extending backward.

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
