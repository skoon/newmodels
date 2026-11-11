# Driving the vehicle wheels in Unity and Godot

Every vehicle exports as a rig, not one mesh: the `body` node has one child per
tyre — `wheel_FL`, `wheel_FR`, `wheel_ML`, `wheel_MR`, `wheel_RL`, `wheel_RR`,
and `wheel_F` / `wheel_R` on the motorcycle. Each wheel node's origin sits on the
axle at the centre of the tyre, so rotating that node in place is all a spin needs.

In the file's local axes, whichever engine imported them: **local X is the axle**
(spin), **local Y is up** (steer), the nose points along **+Z**. Unity treats +Z
as forward; Godot treats −Z as forward and needs a 180° yaw on the vehicle root.

| Vehicle | Tyre radius | Wheel nodes |
|---|---|---|
| `car`, `van`, `limo` | 0.22 m | FL, FR, RL, RR |
| `truck` | 0.275 m | FL, FR, ML, MR, RL, RR |
| `motorcycle` | 0.275 m | F, R |

## Spin

Degrees per metre travelled is `360 / (2πr)`: **260.4 °/m** for the 0.22 m tyres,
**208.3 °/m** for the 0.275 m ones. A positive rotation about local X rolls the
wheel forward (the top of the tyre moves towards +Z), so `spin = +distance / r`;
negate it if your forward is −Z.

### Unity

```csharp
public Transform[] wheels;          // wheel_FL, wheel_FR, ...
public float radius = 0.22f;

void Update(float metresPerSecond) {
    float spin = metresPerSecond * Time.deltaTime / radius * Mathf.Rad2Deg;
    foreach (var wheel in wheels)
        wheel.localRotation = Quaternion.AngleAxis(spin, Vector3.right);
}
```

Steer the front pair by composing the two axes, so the spin stays about the
wheel's own axle:

```csharp
wheelFL.localRotation = Quaternion.AngleAxis(steerDegrees, Vector3.up)
                      * Quaternion.AngleAxis(spin, Vector3.right);
```

`Quaternion.Euler(spin, steer, 0)` lands in the same order (Unity applies Z, X, Y),
but composing explicitly is harder to get wrong.

### Godot

```gdscript
@export var wheels: Array[Node3D] = []
const RADIUS := 0.22

var spin_degrees := 0.0

func _physics_process(delta: float) -> void:
    spin_degrees += linear_velocity.length() * delta / RADIUS * 180.0 / PI
    for wheel in wheels:
        wheel.quaternion = Quaternion(Vector3.RIGHT, deg_to_rad(spin_degrees))
```

Because the vehicle root was yawed 180° to face Godot's −Z, local forward is now
−Z: negate the angle (`deg_to_rad(-spin_degrees)`). A steered wheel:

```gdscript
wheel_FL.quaternion = Quaternion(Vector3.UP, deg_to_rad(steer_degrees)) \
                    * Quaternion(Vector3.RIGHT, deg_to_rad(-spin_degrees))
```

±25–30° is a normal steering range; the arches are square, so past ~35° the tyre
starts to clip the bodywork.

## Facing

- **Unity** — a fresh import drives the right way, since +Z is its forward. Don't
  add the usual 180° yaw fix.
- **Godot** — yaw the vehicle root 180° about Y, or treat −Z as forward in your
  controller. Apply it to the *root* of the vehicle scene, never to `body`, so the
  wheel nodes keep the local axes above.

## Bounce (suspension)

The wheels are children of `body`, so translating `body` vertically carries the
tyres with it. That is the right look for a rigid arcade bounce; it is the wrong
look if you want the contact patches planted.

- **Rigid bounce** — animate the root's Y and let the tyres ride along.
- **Planted tyres** — reparent the wheel nodes to the vehicle root at load time,
  then bounce `body` alone. Their translations are already their axle positions,
  so moving the parent is all that is needed.

Keep the travel small: the wells are cut for exactly `2r` of clearance, so more
than about one voxel (5.5 cm) of body travel starts to show daylight under a tyre.

## Checking an import

`uv run python scripts/check_imports.py --unity auto` and `--godot auto` import
every export headlessly and report per-model failures, which catches a broken
pivot or a dropped child node far faster than eyeballing a scene.
