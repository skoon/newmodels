---
name: voxel-models
description: Use when creating, modifying, testing, or exporting procedural voxel models (people, furniture, vehicles, weapons) or theme packets in this repository, or when running headless Blender builds and Unity/Godot import checks.
---

# Voxel Models & Themes Workflow

Every 3D asset in `newmodels` is defined **purely as Python data** (sparse `(x, y, z) -> palette_key` grids) and compiled headless in Blender 5.2 into `.blend`, `.glb`, `.fbx`, and 800x800 preview PNGs under `out/`. Never edit `out/` or `.blend` files by hand.

## Quick Reference: Commands & Paths

- **Blender (not on PATH):** `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"` (or `5.2` if installed)
- **Godot 4.7.2 (not on PATH):** `C:\Users\skoon\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe`

| Task | Command |
|---|---|
| Run all pure-Python tests | `uv run pytest` |
| Run theme tests only | `uv run pytest tests/test_themes.py -k <theme_id>` |
| Run parallel HD model tests | `uv run pytest tests/test_hd_models.py` |
| Build one/few models (cyberpunk) | `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python-exit-code 1 --python scripts/build_all.py -- <prefix>` |
| Build a theme (or prefix in theme) | `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python-exit-code 1 --python scripts/build_all.py -- --theme <theme_id> <prefix>` |
| Build parallel HD models (greedy-meshed) | `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python-exit-code 1 --python scripts/build_hd.py -- [--theme <theme_id>] [--res <px>] [prefix...]` |
| Scaffold a new theme packet | `uv run python scripts/create_theme.py <theme_id> --display-name "<Name>" --description "<Desc>"` |
| Validate all GLB exports (standard / HD) | `uv run python scripts/check_imports.py` / `uv run python scripts/check_imports.py --hd` |
| Validate Unity FBX / Godot GLB imports | `uv run python scripts/check_imports.py --unity auto` / `--godot auto` (add `--hd` for HD exports) |
| Inspect a single GLB hierarchy | `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python-exit-code 1 --python scripts/verify_glb.py -- out/<cat>/<name>.glb` |

## Coordinate System & Palette Rules

- **Scale:** `VOXEL_SIZE_M = 0.055` (5.5 cm/voxel); `GRID_CELL_VOXELS = 16` (0.88 m cell).
- **Axes:** `+X` right, `-Y` front (characters, furniture, vehicles, and weapon muzzles face `-Y`), `+Z` up.
- **Boxes:** `fill_box((x0,y0,z0), (x1,y1,z1), key)` is **inclusive** on all six sides.
- **Emissives:** Every palette entry with `emission > 0` **must** declare a non-emissive `off_key` twin, or `validate_palette()` fails. Never hand-author `_off` grids (`power_off()` derives them).

## Workflow: Adding or Editing a Model

1. **Inspect the closest existing model** in `src/models/<category>/` (or `src/themes/<theme_id>/models/<category>/`) to match proportions, palette keys, and helpers.
2. **Author the module** with `build() -> list[ModelSpec]`:
   - Use `fill_box` for mass, `recolor_box` for surface detail (skips empty cells), `clear_box` to carve.
   - Follow the category contract in [references/category-contracts.md](./references/category-contracts.md) (people, furniture, vehicles, weapons).
3. **Register the module**:
   - Default `cyberpunk` theme: add import + tuple entry in [src/models/registry.py](file:///c:/Users/skoon/Source/newmodels/src/models/registry.py) and update the expected count in `tests/test_models.py::test_batch_has_expected_model_counts`.
   - Custom theme: add to `src/themes/<theme_id>/models/registry.py`.
4. **Verify pure-Python invariants first**:
   - Run `uv run pytest -q` (or `uv run pytest tests/test_models.py -k <name>` while iterating, then full `uv run pytest`).
   - Do not modify `APPROVED_DIGESTS` in `tests/` unless an intentional change to a pinned model was requested.
5. **Build only the target model(s) in Blender**:
   - Full builds run ~10 models/minute; pass name prefixes after `--` to iterate fast.
6. **Inspect the rendered preview PNG**:
   - Open `out/previews/<name>.png` (or `out/<theme_id>/previews/<name>.png`) with `read_file` to check silhouette, glow balance, and wear/off variants.
   - Note: default preview is front-quarter; change `spec.preview_dir` if another angle needs inspection.
7. **Spot-check exports**:
   - Run `uv run python scripts/check_imports.py` (structural GLB check) and optionally `verify_glb.py` or `--unity auto` / `--godot auto` when adding parts, markers, or new emissives.

## Workflow: Adding an HD / Large-Scale Model (Parallel Track)

For larger structures or higher-detail assets without disturbing the standard 5.5 cm pipeline:

1. **Scale:** Default HD scale is `HD_VOXEL_SIZE_M = 0.0275` m (2× detail, `HD_CELL_VOXELS = 32` voxels per 0.88 m world cell) so HD assets align to the same world grid as standard models. Individual specs can override `voxel_size`.
2. **Sculpting Primitives:** Use `voxelkit.shapes` (`fill_cylinder`, `fill_sphere`, `fill_ramp`, `fill_arch`, `hollow_grid`, `mirror_x`, `stamp`) alongside `VoxelGrid` boxes. Call `hollow_grid(g, wall_thickness=2)` on large structures to keep voxel counts low without letting wear chips punch holes through walls.
3. **Author & Register:** Create a module under `src/hd_models/<category>/<name>.py` using `hd_models.common` (`hd_spec`, `hd_wear_rules`, `hd_variants` — which enables `greedy_mesh=True` by default and accepts any `Theme`'s palette). Register it in `src/hd_models/registry.py` (for cyberpunk) or on the target `Theme`'s `hd_structures`/`hd_props`/`hd_vehicles`/`hd_people` fields.
4. **Test, Build & Validate:**
   - `uv run pytest tests/test_hd_models.py`
   - Build via `scripts/build_hd.py -- [--theme <theme>] <prefix>` (outputs to `out/hd/` or `out/hd/<theme>/` with greedy quad-reduction stats).
   - Validate exports via `uv run python scripts/check_imports.py --hd` (plus `--unity auto` / `--godot auto`).

## Workflow: Creating a New Theme Packet

1. **Scaffold:** `uv run python scripts/create_theme.py <theme_id> --display-name "<Display Name>" --description "<Description>"`.
2. **Palette (`src/themes/<theme_id>/palette.py`):** Define theme colors and emissive/`off_key` pairs; keep `validate_palette(PALETTE)` at the bottom.
3. **Wear (`src/themes/<theme_id>/wear.py`):** Map `stain_map` keys to theme stain colors and set `chip_keys` only for thick body panels.
4. **Render preset (`src/themes/<theme_id>/render_preset.py`):** Tune `backdrop_color`, lighting strengths, and `bloom_strength`.
5. **Models & Registry:** Add people/furniture/weapons under `src/themes/<theme_id>/models/` and register them in `models/registry.py`.
6. **Test & Build:** Run `uv run pytest tests/test_themes.py -k <theme_id>`, then build with `scripts/build_all.py -- --theme <theme_id>`.

## Common Pitfalls

- **`recolor_box` produces nothing:** Target coordinates aren't covered by an earlier `fill_box`.
- **`apply_wear` raises `wear rules match no exposed voxels`:** A key in `stain_map` is misspelled or absent on exposed faces.
- **`add_worn_detail` breaks `len(worn) < len(clean)`:** Keep worn-only details as `recolor_box` edits, not `fill_box` additions.
- **Material missing in GLB:** A material with zero exposed faces (e.g., buried under `feminize()` bust/hip steps) is culled from export—repaint front-plane details *after* `feminize()`.
- **`.blend1` files:** Blender backup files created during builds; leave them alone unless asked to clean up.
