# Implementation Plan — Cyberpunk Voxel Models (Style Test)

## Agreed style

**Shared**
- Flavor: neon noir — dark desaturated bases, magenta/cyan emissive accents.
- Scale: person ≈ 32 voxels tall, 1 voxel = 5.5 cm (person ≈ 1.76 m).
- Materials: one flat color per voxel from a shared limited palette, plus emissive palette entries for neon, screens and cyberware.
- Targets: Unity and Godot/web. Export `.glb` (both engines) and `.fbx` (Unity), keep `.blend` sources.
- Build: Blender 5.2 Python, run headless, fully regenerated from voxel definitions.

**People**
- Stylized blocky, roughly 4–5 heads tall.
- Archetypes (eventually): street mercs, hackers, corpos/security, civilians/vendors.
- Separate rigid parts (head, torso, upper/lower arms, upper/lower legs) parented at joint pivots; no skinning.
- Moderate cyberware: one or two glowing augmentations each, simple 2-voxel eyes.

**Furniture**
- Settings (eventually): dive bar/club, hacker den, street and market.
- Grid-snapped: footprints in multiples of 16 voxels (0.88 m), origin at floor center.
- Clean and worn variant of every piece; on/off variants only for pieces with screens or neon.
- Static single mesh per variant.

**Weapons**
- Types (eventually): pistols and SMGs, in mixed tech tiers (scrap, military kinetic, high-tech glow).
- Two scales each: character scale (fits the 32-voxel people) and high detail (~48–64 voxels long) for pickups/icons/first-person.
- Single mesh, origin at grip point, `muzzle` empty for effects.

## Style-test batch (this pass)

One model per category, chosen to exercise every rule above. These three are my picks — say so if you want different ones.

1. **Person — street merc**: armored jacket, glowing cyber-eye and one cyber arm.
2. **Furniture — vending machine** (street): 16×16 footprint, 4 variants (clean/worn × on/off).
3. **Weapon — kinetic pistol** (military tier): character scale + high-detail scale.

## Project layout

```
newmodels/
  pyproject.toml            uv project; pytest for tests
  src/voxelkit/
    palette.py              named palette entries (color, emissive strength)
    grid.py                 VoxelGrid: sparse dict of (x,y,z) -> palette key; box/fill/mirror helpers
    mesher.py               grid -> faces with hidden-face culling (pure Python, no bpy)
    variants.py             wear pass (deterministic seeded dents/stains), power on/off palette swap
    blender_build.py        bpy only: mesh + materials from mesher output, parenting, empties, export
  src/models/
    people/street_merc.py
    furniture/vending_machine.py
    weapons/kinetic_pistol.py
  scripts/build_all.py      entry point run by Blender headless
  tests/                    unit tests for grid, mesher, variants, and each model definition
  out/                      generated .blend / .glb / .fbx and preview renders
```

Key design points:
- Voxel logic (`grid`, `mesher`, `variants`, model definitions) is pure Python with type hints and no `bpy` import, so it is unit-testable with plain pytest. Only `blender_build.py` touches Blender.
- Mesher culls faces between adjacent voxels so exports stay light. No greedy meshing in this pass (simplest thing that works; can add later if tri counts matter).
- Color is carried as one material per palette entry used (flat base color, emission where the entry is emissive). This survives glTF and FBX export to both engines without textures.
- Wear is a deterministic seeded pass, so re-runs produce identical output.
- Voxel size, grid cell size and export formats live in one config module rather than being hard-coded.

## Verification

- `uv run pytest` — grid ops, face culling counts, variant determinism, model dimensions (person 32 tall, furniture footprint multiple of 16, weapon origin/muzzle present).
- Headless Blender build of all three models, then a preview PNG render of each (and each variant) into `out/previews/` for you to judge the look.
- Re-import one exported `.glb` in Blender to confirm scale, part hierarchy and emissive materials round-trip. I cannot verify inside Unity or Godot themselves from here.

## Out of scope for this pass

- Remaining archetypes, furniture sets and weapons (after the look is approved).
- Animations, armatures, greedy meshing, texture atlases.
- Git: no repo exists here; I won't create one or commit unless you ask.

## Open questions

1. Are the three style-test picks (street merc, vending machine, kinetic pistol) the ones you want?
2. Preview renders: neutral dark studio backdrop with a little bloom so emissives read — OK?

---

# Phase 2 — Small batch (4 people / 6 furniture / 4 weapons)

Style test approved (with the held pistol enlarged to 8 × 5 × 2 voxels, detail factor 6). This phase fills out the "small" batch using the same rules. Models already done are marked ✔.

## People (one per archetype)

| Model | Archetype | Look |
|---|---|---|
| ✔ `street_merc` | Street merc | Armored jacket, cyber eye, chrome left arm |
| `netrunner` | Hacker | Hood up, glowing cyan visor band, neck cable to a deck on the back, fingerless gloves |
| `corp_guard` | Corpo / security | Full helmet with magenta visor slit, plated vest with corp chevron, clean dark-navy uniform |
| `noodle_vendor` | Civilian / vendor | Cap, stained apron over a bright shirt, rolled sleeves, one small glowing wrist implant |

All use the merc's skeleton: same ten parts, pivots and 32-voxel height, so one set of animations fits all four.

## Furniture (two per setting; clean + worn each, on/off only where powered)

| Model | Setting | Footprint | Powered |
|---|---|---|---|
| ✔ `vending_machine` | Street | 1 × 1 | yes |
| `street_terminal` | Street | 1 × 1 | yes — angled screen on a post, keypad |
| `bar_counter` | Dive bar | 2 × 1 | yes — neon under-glow strip along the front |
| `bar_stool` | Dive bar | 1 × 1 | no |
| `server_rack` | Hacker den | 1 × 1 | yes — rows of blinking LEDs, cable bundle |
| `hacker_desk` | Hacker den | 2 × 1 | yes — three monitors, keyboard, tower |

That is 5 new pieces and 18 new variants (4 powered × 4, 1 unpowered × 2).

## Weapons (pistols and SMGs across tiers; held + detail scale each)

| Model | Tier | Look |
|---|---|---|
| ✔ `kinetic_pistol` | Military | Gunmetal, laser, tritium sights |
| `scrap_pistol` | Street | Pipe barrel, taped grip, mismatched plates, rust, no glow except one salvaged LED |
| `pulse_pistol` | High-tech | Sleek casing, glowing cyan coils and energy cell |
| `kinetic_smg` | Military | Boxy receiver, long magazine ahead of the grip, folding stock stub, amber indicator |

## Code changes

- `models/people/base_body.py`: the merc's part layout, pivots and limb boxes extracted into a shared builder that takes an outfit (palette keys per body region). `street_merc.py` is rewritten on top of it and must produce an identical grid (guarded by a test); each new archetype adds only its own details.
- `models/furniture/wear.py`: shared wear-rule helper and the clean/worn × on/off variant expansion, moved out of `vending_machine.py` so every piece uses the same logic.
- Palette: new entries for the new outfits and surfaces (hoodie, corp navy, apron, shirt, wood, steel, monitor bezel, tape, etc.). Emissive set stays the same.
- Tests: per-model tests following the existing pattern (height/skeleton for people, footprint/variants for furniture, scale match/muzzle/pivot/connectivity for weapons).
- `build_all.py` unchanged apart from the registry growing.

## Verification

Same as phase 1: `uv run pytest`, full headless build, preview review of every model, `.glb` re-import spot check. Unity/Godot import still cannot be verified from here.

## Defaults I chose

- Batch size "small" rather than "full" (8 / 12 / 6), since you had not picked one beyond the style test.
- The specific models in the tables above.
