# Category Contracts & Code Patterns

All category invariants are enforced by `tests/test_models.py` and `tests/test_themes.py`.

## People (`models/people/<name>.py`)

- **Shared Skeleton:** Build via `base_body.build_body(Outfit(...))`, add part details, then `assemble(name, grids)`. Never alter the 10 skeleton part names, pivots, or parenting.
- **Landmarks:** Height = 32 voxels (`z = 0..31`), centered on `x = 0` (`|lo_x + hi_x| <= 1`), feet on `z = 0`. Torso `z = 13..22` (belt `12`, collar `23`), head `z = 24..30` skin + `31` `head_top`, face plane `y = FACE` (`-3`), arms `x = -7..-5` (R) / `4..6` (L), legs `x = -4..-2` / `1..3`.
- **No Overlaps & Glow Limit:** Parts must not share any `(x, y, z)` coordinate. Emissive voxels must stay `< 5%` of total voxels.
- **Female Archetypes:** Apply archetype details *before* calling `female_body.feminize(grids, outfit)`, then repaint any front-plane detail buried by the bust/hip step (`y = FRONT - 1`) so materials remain exposed.

## Furniture (`models/furniture/<name>.py`)

- **Footprint & Snapping:** Declare `FOOTPRINT_CELLS` (e.g. `(1, 1)` or `(2, 1)`). Bounds must satisfy `-half <= lo` and `hi < half` per axis (`half = cells * 16 // 2`). Lowest voxel must sit on `z = 0`.
- **Wall & Chaining Pieces:** Wall pieces sit flush against `+Y` (`hi_y == 7`) and touch `z = 0`. Chaining 2-cell pieces run flush `x = -16..15`.
- **Variants & Wear:** Return `furniture_variants(name, grid, rules, add_worn_detail)`. Pieces with any emissive voxel expand to 4 variants (`_clean_on`, `_clean_off`, `_worn_on`, `_worn_off`); non-emissive pieces expand to 2 (`_clean`, `_worn`). Only list thick panels in `chip_keys`—never thin legs, posts, or wires.

## Vehicles (`models/vehicles/<name>.py`)

- **Footprint & Orientation:** Declare `FOOTPRINT_CELLS = (width_cells, length_cells)` and `WHEEL_COUNT`. Centered on footprint with nose at `-Y`, tyres touching `z = 0`.
- **Shell + Wheels:** Build the `body` as a hollow shell (`fill_box` then `clear_box` interior). Use `common.build_wheels(body, x_ranges, axles, radius)` to carve wheel wells and generate separate tyre parts pivoted at their axle centers.
- **Variants:** Return `vehicles.wear.vehicle_variants(...)` (4 clean/worn x on/off variants). Wear runs on the merged vehicle and splits back per part.

## Weapons (`models/weapons/<name>.py`)

- **Dual Scale:** Return `weapon_specs(name, held=(held_grid, grip_pivot, muzzle), detail=(detail_grid, grip_pivot, muzzle))`.
  - `held`: chunky character scale (5.5 cm voxels, ~8 long for pistols, ~10 for SMGs).
  - `detail`: 6x finer (`WEAPON_DETAIL_FACTOR`), same physical length (`detail_len == held_len * 6`, 48–64 voxels long).
- **Alignment & Connectivity:** Barrel runs along `Y` with muzzle at `y = 0` pointing `-Y`. Grip pivot sits in the lower-rear (`pivot_y > mid_y`, `pivot_z < mid_z`). Each mesh must be a single connected component with one `muzzle` marker.
