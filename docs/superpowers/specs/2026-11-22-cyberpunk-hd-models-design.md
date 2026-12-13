# Design: Cyberpunk HD Models (Phase 1 — Style Test & Foundations)

## Intent & Goals
- Create bespoke **2× HD** (`2.75 cm/voxel`, `32` voxels per `0.88 m` world cell, greedy-meshed) versions of Cyberpunk's existing asset types (**people**, **props/furniture**, **vehicles**, and **weapons**) under `src/hd_models/` and `out/hd/`.
- Preserve **drop-in engine compatibility** with the standard `out/` catalog: identical real-world dimensions, world-space pivots, parent hierarchies, part names, marker names, and palette material names so Unity/Godot animations and scripts work without changes.
- Establish shared 2× builders and test invariants on **one flagship model per type** first (**11 new HD specs**, bringing `out/hd/` to 15 alongside `cyber_kiosk`) so the rendered 1024×1024 previews can be reviewed before scaling to the remaining 39 cyberpunk modules.

### Non-Goals & Anti-Goals
- Do **not** alter any standard 5.5 cm models under `src/models/` or `APPROVED_DIGESTS`.
- Do **not** mechanically double standard voxels 2×2×2 — every Phase 1 HD model must add genuine 2× geometry (chamfers, slopes, cylindrical limbs/cans/wheels, arched wheel wells, recessed panels, layered armor/trim).
- Do **not** invent new palette keys unless truly needed; reuse `voxelkit.palette.PALETTE` so material sets stay consistent.

## Approach Chosen
**Approach 1 (Phased bespoke 2× HD with 1-per-type style test)** — chosen over a mechanical 2× upscaler (blockier results) and an all-43 single-shot sweep (high rework risk before seeing renders).

## Architecture & Naming Calls
- **Output layout & naming:** Keep clean base spec names (`street_merc`, `vending_machine_clean_on`, `car_clean_on`, `kinetic_pistol`) under `out/hd/<category>/` rather than adding an `_hd` suffix, matching `cyber_kiosk` and making HD files drop-in replacements for standard `out/` files.
- **Furniture category:** Place HD furniture under `src/hd_models/props/` with `category = "props"` to match the existing `Theme.hd_props` and `hd_models.registry.PROPS` fields.
- **Weapons slot:** Add `hd_weapons: tuple[Any, ...] = ()` to `src/voxelkit/theme.py`, wire `WEAPONS` in `src/hd_models/registry.py` and `src/themes/__init__.py`, and export to `out/hd/weapons/`.

## Phase 1 Foundations & Flagship Models

| Type | Shared Helper | Phase 1 Model | Output Specs (11 new) | Real Size / Key Upgrade |
|---|---|---|---|---|
| **People** | `hd_models/people/base_body.py` | `street_merc` | `street_merc` (1) | 64 voxels tall (`1.76 m`), identical 10-part skeleton & meter pivots; rounded cranium/jaw, nose/ears/brow, neck & open collar, tapered armored torso, 3D belt/buckle/pouches, bevelled limbs, sculpted cyber arm & glowing vents, knee pads, treaded boots. |
| **Props** | `hd_models/common.py` | `vending_machine` | `vending_machine_{clean,worn}_{on,off}` (4) | `1×1` cell (`32×32`, `68` tall = `1.87 m`), flush against `+Y` wall (`hi_y = 15`), hollowed (`wall_thickness=2`); deep recessed showcase window with cylindrical cans & snack boxes on 4 rails, marquee glyphs, recessed touchscreen + 3×4 chrome keypad, angled dispense chute, rooftop fan condenser. |
| **Vehicles** | `hd_models/vehicles/common.py` | `car` | `car_{clean,worn}_{on,off}` (4) | `2×5` cells (`64×160` = `1.76×4.40 m`), `body` + 4 spinning `wheel_*` parts at axle pivots; chamfered treaded tyres with recessed 5-spoke chrome hubs, arched wheel wells & fender flares, sloped hood/windshield/fastback (`fill_ramp`), recessed grille & quad headlights, side mirrors, full-width tail-light bar, twin exhausts. |
| **Weapons** | `hd_models/weapons/common.py` | `kinetic_pistol` | `kinetic_pistol`, `kinetic_pistol_detail` (2) | Both `0.44 m` long, greedy-meshed, grip pivot lower-rear, `muzzle` at `y = 0`; new 2× held scale (`16` voxels at `2.75 cm`) matching HD character hands with open trigger guard/sights/laser, plus refined greedy-meshed 6× `_detail` (`48` voxels). |

## Verification & Invariants (`tests/test_hd_models.py`)
- **All HD specs:** valid spec, `greedy_mesh is True`, palette-only keys, unique names, deterministic digest, greedy quad reduction (`< 50%` of naive quads for structures/props/vehicles; verified reduction on people/weapons).
- **HD People:** exact 10-part skeleton matching standard world-space pivots in meters, `lo_z == 0`, height `== 64`, X-centered (`lo_x + hi_x + 1 == 0`), zero part overlap, pivots inside/on bounds, emissives `0 < glow < 5%`.
- **HD Props:** grounded (`lo_z == 0`), inside `FOOTPRINT_CELLS`, wall-edge check (`hi_y == 15` for wall pieces), power states & worn staining/chipping (`len(worn) < len(clean)`).
- **HD Vehicles:** `WHEEL_COUNT == 4`, wheels parented to `body` at exact axle centers, `lo_z == 0`, separate tyre contact patches, zero body/tyre overlap, 4 powered variants.
- **HD Weapons:** held (`16` × `0.0275 m`) and detail (`48` × `0.00917 m`) equal real length, single connected mesh, `muzzle` at `y = 0`, grip pivot lower-rear.
- **Build & Visual Check:** Run `scripts/build_hd.py`, validate `15/15` GLBs with `scripts/check_imports.py --hd`, pass full `uv run pytest`, and inspect all new 1024×1024 previews.

## Roadmap After Phase 1 Approval
Once Phase 1 renders are approved, scale out the remaining 39 cyberpunk modules in waves:
- **Wave 2:** Remaining vehicles (`truck`, `van`, `limo`, `motorcycle`) + weapons (`scrap_pistol`, `pulse_pistol`, `kinetic_smg`).
- **Wave 3:** `hd_models/people/female_body.py` + remaining 11 cyberpunk people.
- **Wave 4–5:** Remaining 21 cyberpunk furniture/props in two batches.
