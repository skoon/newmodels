# AGENTS.md — building cyberpunk voxel models

This repo builds voxel models **as data**, then lets Blender render and export them.
Nothing is hand-modeled: every `.blend`, `.glb`, `.fbx` and preview PNG under `out/`
is regenerated from Python. Never edit `out/` or a `.blend` by hand — change the
model definition and rebuild.

## Architecture

| Path | Role |
|---|---|
| `src/voxelkit/config.py` | units and export settings (single source of truth) |
| `src/voxelkit/palette.py` | named colors; emissive entries carry an `off_key` twin |
| `src/voxelkit/grid.py` | `VoxelGrid`: sparse `(x,y,z) -> palette key` |
| `src/voxelkit/mesher.py` | grid → quads, hidden faces culled |
| `src/voxelkit/variants.py` | seeded wear pass, `power_off` |
| `src/voxelkit/model.py` | `Part` / `Marker` / `ModelSpec` + `validate_spec` |
| `src/voxelkit/blender_build.py` | **only** module that imports `bpy` |
| `src/voxelkit/glb.py` | dependency-free GLB reader/validator behind the export checks |
| `src/models/people/` | `base_body.py` shared skeleton + archetypes |
| `src/models/furniture/` | `wear.py` variant expansion + pieces |
| `src/models/vehicles/` | `common.py` wheels/shells + `wear.py` + one module per vehicle |
| `src/models/weapons/` | `common.py` scales/pivots + guns |
| `src/models/registry.py` | the list `build_all.py` iterates |
| `tests/` | pure-Python tests; no Blender needed |

Everything outside `blender_build.py` is `bpy`-free, so model design is testable in
about two seconds. Only the export/render pass needs Blender.

## Commands

```bashuv run pytest                       # 750 tests, ~23s

"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
  --background --python-exit-code 1 --python scripts/build_all.py

uv run python scripts/check_imports.py                # validate every GLB export
uv run python scripts/check_imports.py --unity auto   # headless Unity FBX import
uv run python scripts/check_imports.py --godot auto   # headless Godot GLB import
```

Blender is **not on PATH** on this machine; use the full path above (5.2.3 LTS).

Godot 4.7.2 is installed but also **not on PATH**; its full path is
`C:\Users\skoon\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe`
(that directory is the executable itself, hence the doubled name).
A full build is ~10 models/minute and is deterministic, so re-running it changes
nothing. To iterate on one piece, build only its module instead of the whole registry.

## Units and axes

- `VOXEL_SIZE_M = 0.055` → 1 voxel = 5.5 cm; `GRID_CELL_VOXELS = 16` → 0.88 m cell.
- `+X` right, `-Y` **front** (characters and furniture face −Y), `+Z` up.
- Every box is `(x0,y0,z0) (x1,y1,z1)` and **inclusive** on all six sides.
- One flat material per palette key; emissives get Emission Color/Strength.

## Category contracts

**People** — never build a body from scratch. Use
`base_body.build_body(Outfit(...))`, recolor details per part, then
`assemble(name, grids)`. All archetypes share the same 10 parts, pivots and
parenting so one animation set fits all. Landmarks: torso z 13–22 (belt 12,
collar 23), head z 24–30 skin + 31 `head_top`, face plane `y = FACE` (−3),
arms x −7..−5 (R) / 4..6 (L), legs x −4..−2 / 1..3, feet on z 0, centered on x 0.
Glow must stay under 5 % of voxels.

Female archetypes (`*_female`, plus `corp_exec` and `hooker`) build the same
body and then call `female_body.feminize(grids, outfit)`: waist corners bevelled,
bust and hip steps added one voxel in front (`y = FRONT - 1`), limbs trimmed in
depth, thigh tops flared out one column for hips, the skull narrowed to six
columns, boots carved into a heel with an open arch, and hair added behind the
skull. Do the archetype's own details *before*
feminizing, and repaint any front-plane detail that the bust or hip step would
bury — a material with no exposed face is dropped from the GLB export.

**Furniture** — grid-snapped to whole cells, origin at floor center, body sitting
on `z = 0`. `FOOTPRINT_CELLS` is `(1, 1)` or `(2, 1)`; bounds must satisfy
`-half <= lo` and `hi < half` per axis. Wall pieces sit against the cell's `+Y`
edge (`hi_y = 7`), two-cell pieces run flush `x = -16..15` so they chain. A piece
with **any** emissive voxel automatically gets 4 variants (`_clean_on`,
`_clean_off`, `_worn_on`, `_worn_off`); otherwise 2 (`_clean`, `_worn`).

**Vehicles** — the largest category. `FOOTPRINT_CELLS` is `(width, length)` in
cells and one cell is 0.88 m, so a `(2, 5)` car is 1.76 x 4.40 m; the model is
centred on that footprint with the **nose at −Y**, and `lo_z == 0` means the
tyres touch the floor. Build the body as a **shell** (fill the box, then
`clear_box` the interior) or the voxel count explodes; use
`common.build_wheels(body, x_ranges, axles, radius)` for the tyre discs and the
wheel wells it carves, and declare `WHEEL_COUNT` so the tests can count separate
contact patches. A vehicle is **not** one rigid grid: the shell is the `body`
part and every tyre is its own part parented to `body`, pivoted at the centre of
its bounds — the axle — so an engine can spin it. Wear runs on the merged
vehicle and is split back per part, so stains still land where they belong.
`docs/engine-setup.md` covers spinning, steering and bouncing those wheels in
Unity and Godot. Lights
are emissive, so every vehicle expands to the same 4 clean/worn x on/off
variants as furniture (`vehicles.wear.vehicle_variants`).

**Weapons** — barrel along Y with the **muzzle at `y = 0` pointing −Y**; pivot at
the grip (rear-lower) so it attaches to a hand; a `muzzle` marker for FX. Each
weapon is a `_held_grid()` (chunky, 5.5 cm voxels) plus a `_detail_grid()`
(48–64 voxels long at 1/6 size, same real length), returned via
`weapon_specs(...)`. The detail mesh must be one connected body.

## Adding a model

1. Create `src/models/<category>/<name>.py` with a `build() -> list[ModelSpec]`.
2. Compose the grid: `fill_box` for mass, `recolor_box` for detail (it never
   creates voxels), `clear_box` to carve. Use existing palette keys.
3. Furniture: declare `FOOTPRINT_CELLS` and `WEAR_RULES` (map your own keys to
   `grime`/`rust`, add `chip_keys` only for thick body panels — never thin posts
   or legs), then `furniture_variants(name, grid, rules, add_worn_detail)`.
4. Register the module in `src/models/registry.py` (import + tuple).
5. Bump the count in `tests/test_models.py::test_batch_has_expected_model_counts`.
   Only touch `APPROVED_DIGESTS` when a change to a pinned model is intended.
6. `uv run pytest`, then build and look at `out/previews/<name>.png`.

## Invariants the tests enforce (don't fight them)

- Specs are valid, unique-named, and use only palette keys.
- People: exact skeleton part set, pivots/parents unchanged, 32 tall, on the
  floor, centered, parts never overlap, some glow but <5 %.
- Furniture: inside footprint, `lo_z == 0`, `_off` variants have zero emissives,
  `_on` variants have some, worn differs from clean, rebuild is byte-identical.
- Weapons: held/detail have equal real length, detail 48–64 long, single
  connected mesh, muzzle at `y = 0`, grip pivot rear-lower.
- `APPROVED_DIGESTS` pins the phase-1 style models; a refactor that changes one
  is a regression unless intentional.
- Exports: every registered spec has a `out/<category>/<name>.glb` and no extras,
  each file parses and validates as binary glTF, its node/mesh/material set
  matches the spec's parts and palette keys, and each mesh's extents match the
  voxel bounds it was built from. These read `out/`, so they skip before a build.

## Pitfalls

- Emissive palette entries **must** have a non-emissive `off_key` twin or
  `validate_palette` fails the build.
- Don't hand-author `_off` grids — `power_off()` derives them.
- `apply_wear` raises `wear rules match no exposed voxels` when `stain_map` keys
  are misspelled.
- A detail that doesn't appear usually means the parent `fill_box` doesn't cover
  that cell (`recolor_box` skips empty cells).
- `add_worn_detail` recolors should stay recolors; adding voxels can break
  `len(worn) < len(clean)`.
- Preview camera comes from `spec.preview_dir` (default three-quarter front;
  weapons override to a side view). `.blend1` files are Blender backups.
- Export files are covered by `scripts/check_imports.py`: a structural GLB pass
  (always), a headless Unity batch import of the `.fbx` exports (`--unity auto`,
  ~2 min, needs Unity 6 with an activated licence) and a headless Godot editor
  import of the `.glb` exports (`--godot auto`, ~40 s). Both engines currently
  import all 77 models; each temp project under `build/` is deleted afterwards
  unless `--keep`.
