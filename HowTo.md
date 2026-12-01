# How-To: Creating Themes and Building Voxel Models

This guide provides step-by-step instructions for creating a new **Theme Packet** and authoring voxel models (characters, props/furniture, and weapons) within that theme.

---

## Overview

In `newmodels`, every 3D model is defined **purely as data** in Python using coordinate bounding boxes and sparse grids. Nothing is hand-sculpted in Blender. 

The pipeline works in two stages:
1. **Domain Layer (`src/voxelkit/` and `src/themes/`)**: Pure Python that builds grids, validates skeletons, applies procedural wear, and tests invariants in ~2 seconds with `pytest`.
2. **Blender Execution Layer (`src/voxelkit/blender_build.py` and `scripts/build_all.py`)**: Headless Blender 5.3 turns the Python data into geometry, assigns Principled BSDF materials, exports `.glb` and `.fbx`, saves `.blend`, and renders an 800×800 orthographic preview PNG.

---

## Step 1: Scaffold a New Theme Packet

Use the scaffolding script `scripts/create_theme.py` to generate a theme boilerplate with all required files and directory structure:

```bash
uv run python scripts/create_theme.py <theme_id> --display-name "<Display Name>" --description "<Description>"
```

### Example: Wild West Theme
```bash
uv run python scripts/create_theme.py western --display-name "Wild West" --description "Cowboys, saloons, six-shooters, and dusty frontier towns."
```

This creates `src/themes/western/`:
```
src/themes/western/
├── theme.py              # Theme definition (name, palette, render preset, registries)
├── palette.py            # Theme color palette & emissive entries
├── wear.py               # Procedural weathering & furniture variant generator
├── render_preset.py      # Studio lighting, backdrop color, and bloom preset
├── templates/
│   └── base_character.py # Skeleton helpers (outfits, hats, coats)
└── models/
    ├── registry.py       # Model registry exported by the theme
    ├── people/           # Character modules
    ├── furniture/        # Props and architectural furniture
    └── weapons/          # Guns, melee weapons, and tools
```

---

## Step 2: Define the Palette (`palette.py`)

Open `src/themes/<theme_id>/palette.py` to define your theme's color entries using hex codes.

```python
from collections.abc import Mapping
from voxelkit.palette import PaletteEntry, validate_palette

PALETTE: Mapping[str, PaletteEntry] = {
    # Base tones
    "leather_brown": PaletteEntry("#5c3a21"),
    "denim_blue": PaletteEntry("#2b3e5a"),
    "gunmetal": PaletteEntry("#383b42"),
    "desert_sand": PaletteEntry("#c9b085"),
    
    # Skin & hair
    "skin_fair": PaletteEntry("#d9b59e"),
    "hair_black": PaletteEntry("#1c1b21"),
    "eye_dark": PaletteEntry("#0c0d12"),
    
    # Weathering / stains
    "dust": PaletteEntry("#a89674"),
    "rust": PaletteEntry("#6e3618"),
    
    # Emissives (Lanterns, magic, energy)
    # CRITICAL INVARIANT: Every emissive must declare an off_key twin!
    "lantern_glow": PaletteEntry("#ff941a", emission=5.0, off_key="lantern_off"),
    "lantern_off": PaletteEntry("#3d1f05"),
}

# Always validate palette at the bottom of the file
validate_palette(PALETTE)
```

### Palette Invariants & Rules
* **The Emissive Rule**: Any entry with `emission > 0.0` **must** specify an `off_key` that points to a non-emissive entry (`emission == 0.0`). This is required for powered-off variants and burnt-out weathering.
* Hex codes must be exact `#rrggbb` format.

---

## Step 3: Configure Weathering & Wear (`wear.py`)

Procedural weathering runs deterministically via a fixed PRNG seed. It stains exposed surface voxels, chips corner voxels, and burns out emissive lights.

Open `src/themes/<theme_id>/wear.py` and customize `DEFAULT_WEAR_RULES`:

```python
DEFAULT_WEAR_RULES = WearRules(
    stain_map={
        # source_key: (stain_key_1, stain_key_2)
        "denim_blue": ("dust",),
        "leather_brown": ("dust",),
        "gunmetal": ("rust",),
        "desert_sand": ("dust",),
    },
    stain_count=12,      # Number of stain cluster seeds
    chip_chance=0.04,    # Probability of exposed 2+ face voxels chipping
    dead_chance=0.12,    # Probability of an emissive voxel burning out
    # IMPORTANT: Only list chunky parts in chip_keys (e.g. tabletops, metal bodies).
    # Never chip thin posts, chair legs, or wires, or chips will cut through them!
    chip_keys=frozenset({"gunmetal", "desert_sand"}),
)
```

`furniture_variants(name, clean_grid, rules)` automatically creates:
* Pieces **with emissives**: 4 variants (`_clean_on`, `_clean_off`, `_worn_on`, `_worn_off`).
* Pieces **without emissives**: 2 variants (`_clean`, `_worn`).

---

## Step 4: Configure Lighting & Backdrop (`render_preset.py`)

Customize how preview PNGs are rendered in `src/themes/<theme_id>/render_preset.py`:

```python
from voxelkit.theme import RenderPreset

RENDER_PRESET = RenderPreset(
    backdrop_color=(0.020, 0.016, 0.012, 1.0),  # Dark warm dust tone (RGBA 0.0-1.0)
    ambient_strength=1.1,                        # Ambient environment light
    key_strength=4.0,                            # Primary sunlight key
    fill_strength=1.2,                           # Secondary fill light
    bloom_strength=0.25,                         # EEVEE compositor bloom on emissives
    resolution_px=800,                           # 800x800 square preview
)
```

---

## Step 5: Author Models

Every model is a single Python file containing a `build() -> list[ModelSpec]` function.

### A. Characters (`models/people/<name>.py`)
All characters must share the standard **10-part skeleton** so they share animations.

```python
"""Sheriff character."""
from themes.western.templates.base_character import (
    BACK, FACE, FRONT, Outfit, assemble, build_body
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_fair",
    head_top="leather_brown",
    collar="leather_brown",
    torso="desert_sand",
    belt="leather_brown",
    legs="denim_blue",
    boots="leather_brown",
    upper_arm_R="desert_sand",
    lower_arm_R="desert_sand",
    hand_R="skin_fair",
    upper_arm_L="desert_sand",
    lower_arm_L="desert_sand",
    hand_L="skin_fair",
)

def _detail_head(g: VoxelGrid) -> None:
    # Eyes
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")
    # Wide cowboy hat brim around z=30 (Must stay z <= 31!)
    g.fill_box((-6, FACE - 2, 30), (5, BACK + 2, 30), "leather_brown")

def _detail_torso(g: VoxelGrid) -> None:
    # Gold sheriff star badge
    g.recolor_box((-2, FRONT, 19), (-1, FRONT, 20), "desert_sand")

def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    return [assemble("sheriff", grids)]
```

#### Character Contracts:
1. **Parts**: Exactly the 10 skeleton parts (`torso`, `head`, `upper/lower_arm_L/R`, `upper/lower_leg_L/R`).
2. **Height**: Height must equal `PERSON_HEIGHT_VOXELS` (32 voxels). Feet rest on $z=0$, highest voxel at $z=31$.
3. **Centering**: Centered along X ($|lo_x + hi_x| \le 1$).
4. **No Overlaps**: Parts must not share any coordinate $(x, y, z)$.
5. **Glow Limit**: Emissive voxels must stay **$< 5\%$** of the character's total voxel count.

---

### B. Furniture & Props (`models/furniture/<name>.py`)
Furniture snaps to whole grid cells ($1\text{ cell} = 16\text{ voxels} = 0.88\text{ m}$).

```python
"""Saloon table prop."""
from themes.western.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

# Footprint size in (X, Y) cells (e.g. (1, 1) or (2, 1))
FOOTPRINT_CELLS = (1, 1)

def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # 4 legs (z=0..6)
    for x in (-6, 5):
        for y in (-5, 4):
            g.fill_box((x, y, 0), (x + 1, y + 1, 6), "leather_brown")
            
    # Tabletop (z=7..8)
    g.fill_box((-7, -6, 7), (6, 5, 8), "desert_sand")
    
    return furniture_variants("saloon_table", g, DEFAULT_WEAR_RULES)
```

#### Furniture Contracts:
1. **Footprint**: Must fit inside `FOOTPRINT_CELLS * 16 // 2` per axis (e.g., $1\times 1$ requires $-8 \le x \le 7$ and $-8 \le y \le 7$).
2. **Floor Level**: Lowest voxel must sit on the floor ($lo_z == 0$).
3. **Wall Pieces**: Items hung on a wall (signs, torches, bulkheads) must back against the cell's $+Y$ edge ($hi_y == 7$) and touch the floor via a bracket, plinth, or conduit ($lo_z == 0$).

---

### C. Weapons (`models/weapons/<name>.py`)
Each weapon must provide two models:
* `held`: Chunky character-scale mesh ($5.5\text{ cm}$ voxels).
* `detail`: High-resolution mesh ($6\times$ subdivided voxels, $48-64$ voxels long), with the **same physical length**.

```python
"""Revolver sidearm."""
from models.weapons.common import box, weapon_specs
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

def _character_grid() -> VoxelGrid:
    # 8 voxels long along Y (y=0..7)
    g = VoxelGrid()
    g.fill_box((0, 0, 2), (1, 7, 3), "gunmetal")      # Barrel & frame
    g.fill_box((0, 5, 0), (1, 6, 1), "leather_brown") # Grip
    return g

def _detail_grid() -> VoxelGrid:
    # Exactly 8 * 6 = 48 voxels long along Y (y=0..47)
    g = VoxelGrid()
    box(g, (0, 30), (10, 14), (-1, 1), "gunmetal")       # Octagonal barrel
    box(g, (24, 36), (8, 16), (-2, 2), "gunmetal")        # Cylinder
    box(g, (32, 47), (0, 10), (-2, 2), "leather_brown")   # Wooden grip
    return g

def build() -> list[ModelSpec]:
    return weapon_specs(
        "revolver",
        held=(_character_grid(), (0.5, 6.0, 0.5), (0.5, 0.0, 2.5)),
        detail=(_detail_grid(), (0.0, 38.0, 5.0), (0.0, 0.0, 12.0)),
    )
```

#### Weapon Contracts:
1. **Length Invariant**: Detail length along Y must equal $\text{held\_length} \times 6$ (between 48 and 64 voxels).
2. **Alignment**: Barrel extends along Y, with muzzle at $y=0$ pointing $-Y$.
3. **Muzzle Marker**: Declared at $y=0$ on the barrel tip.
4. **Grip Pivot**: Placed in the lower-rear ($pivot_y > mid_y$ and $pivot_z < mid_z$).
5. **Connectivity**: Entire mesh must be a single connected contiguous component.

---

## Step 6: Register Models in `models/registry.py`

Expose all model modules in `src/themes/<theme_id>/models/registry.py`:

```python
"""Model registry for Western theme."""
from themes.western.models.people import sheriff
from themes.western.models.furniture import saloon_table
from themes.western.models.weapons import revolver
from voxelkit.model import ModelSpec

PEOPLE = (sheriff,)
FURNITURE = (saloon_table,)
WEAPONS = (revolver,)

def all_specs() -> list[ModelSpec]:
    return [spec for module in (*PEOPLE, *FURNITURE, *WEAPONS) for spec in module.build()]
```

---

## Step 7: Run Unit Tests

Test your new theme with `pytest`:

```powershell
uv run pytest tests/test_themes.py -k <theme_id>
```

The parameterized test suite will automatically verify:
* [x] Palette validity (colors and emissive twins)
* [x] Bounding boxes and heights
* [x] Skeleton joint pivots and part parenting
* [x] Footprint boundaries and floor alignment ($lo_z == 0$)
* [x] Weapon scale equivalence and mesh connectivity
* [x] Emissive percentage limits ($< 5\%$)

---

## Step 8: Build and Render with Blender

Run headless Blender 5.3 to export meshes and render previews:

```powershell
# Build all models in the theme:
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" `
  --background --python-exit-code 1 --python scripts/build_all.py -- --theme <theme_id>

# Or build only specific models matching a prefix:
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" `
  --background --python-exit-code 1 --python scripts/build_all.py -- --theme <theme_id> sheriff revolver
```

Outputs are saved under `out/<theme_id>/`:
* `out/<theme_id>/people/<name>.glb`, `.fbx`, `.blend`
* `out/<theme_id>/furniture/<name>.glb`, `.fbx`, `.blend`
* `out/<theme_id>/weapons/<name>.glb`, `.fbx`, `.blend`
* `out/<theme_id>/previews/<name>.png` (800×800 rendered preview)

---

## AI Agent Recipe: Autonomous Theme Generation

When prompted to create a theme and models from scratch, an AI agent should follow this deterministic sequence:

1. **Scaffold**: Execute `uv run python scripts/create_theme.py <theme_id> --display-name "..."`.
2. **Palette**: Populate `palette.py` with 15–25 evocative colors. Ensure every emissive has an `off_key`.
3. **Wear**: Fill `stain_map` in `wear.py` with logical decay paths (e.g. stone $\rightarrow$ moss, metal $\rightarrow$ rust).
4. **Models**: Write at least 1 person, 1 piece of furniture, and 1 weapon.
5. **Register**: Add the modules to `src/themes/<theme_id>/models/registry.py`.
6. **Fast Verification**: Run `uv run pytest tests/test_themes.py -k <theme_id>`. Fix any coordinate errors or unmapped palette keys.
7. **Render & Export**: Run `scripts/build_all.py -- --theme <theme_id>` with Blender to generate assets and preview PNGs.

---

## Retro Theme (HD pipeline, iso crawler)

The `retro` theme is the station tileset and cast for the isometric crawler. It builds with the HD pipeline (`hd_variants`), not `build_all.py`. The models live under `src/themes/retro/models/<category>/`.

### Commands

```powershell
# Build every retro model (or pass prefixes after the theme to build a subset):
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" `
  --background --python-exit-code 1 --python scripts/build_hd.py -- --theme retro
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" `
  --background --python-exit-code 1 --python scripts/build_hd.py -- --theme retro wall_ door_

# Fast checks (no Blender):
uv run pytest tests/test_retro_theme.py -q

# Contact sheet of the previews next to the reference images:
uv run python scripts/contact_sheet.py --theme retro

# GLB structure check, plus a headless Unity import of every FBX:
uv run python scripts/check_imports.py --hd --theme retro --unity "D:/source/Unity/6000.6.6f1/Editor/Unity.exe"

# Copy into the Unity project (always dry-run first):
uv run python scripts/sync_to_unity.py --theme retro --dest D:/source/isomodels/Assets/Art/Voxel --dry-run
```

Outputs go to `out/hd/retro/<category>/<id>.{fbx,glb,blend,manifest.json}`, with previews in `out/hd/retro/previews/`.

### Conventions

* **Scale**: one level cell is 64 voxels (cell centre at x, y = 0; edges at ±32). Walls are 96 voxels tall. Floors sit at z −4..−1, and props stand on z ≥ 0. −Y is the front (the camera side).
* **Variants**: every model has `clean` (newer, less-used areas; only the two middle shades of each ramp) and `worn` (stains, chips, dead lights). Powered models also get `_on`/`_off`. Characters, enemies, weapons and items use `CHARACTER_WEAR`, so their lights never die.
* **Tiles**: walls connect on ±X/±Y through a 32-voxel core (y −16..15). The pieces are `wall_post`, `wall_end`, `wall_straight`, `wall_corner`, `wall_t` and `wall_cross`. Panel seams sit on a global 16-voxel grid so they line up across joins. Put a floor tile under every wall cell.
* **Wall-mounted props** (`mount="wall"`) have their back flush at y = 31; the level builder shifts them 16 voxels toward the wall.
* **Rigs**: humanoids share the 11-part skeleton in `templates/hd_body.py` (`build_body`, `Outfit`, `humanoid_variants`). Other rigs are `multileg` (spider_drone), `turret` and `door`. Child pivots must sit inside their parent part.
* **Pipe straights running along Y** are the X straight rotated (x, y) → (y, −x−1), which is the rotation that meets `pipe_run_corner`.

### Manifest

Each exported variant has a `<id>.manifest.json` that Unity reads. Its fields:

* `id`, `base_id`, `variant`, `theme`, `act`, `category`
* `rig`, `footprint_cells`, `connects`, `mount`
* `forward_axis` (−Y), `up_axis` (Z), `voxel_size_m`
* `bounds_m`
* `parts`: name, parent and pivot
* `markers`: hands, muzzles, light anchors
* `lights`: marker, colour, intensity, range
* `emissive_keys`, `files` (the FBX and GLB names)

Positions are in metres relative to the exported origin, which is the single part's pivot, or 0 for multi-part models.

### Unity sync

`sync_to_unity.py` copies each FBX and manifest to `<dest>/<act>/<category>/` and records what it wrote in `<dest>/.voxel_sync.json`. If a destination file was not written by sync, or was edited after sync wrote it, the run stops and lists every such file. It never overwrites them.
