# Task checklist

## Phase 1 — style test
- [x] voxelkit core (config, palette, grid, mesher, variants, model spec)
- [x] Model definitions: street merc, vending machine, kinetic pistol
- [x] Unit tests passing
- [x] Blender headless build: .blend / .glb / .fbx + preview PNGs
- [x] Previews reviewed, .glb round-trip verified in Blender
- [x] Held pistol enlarged to 8 × 5 × 2 voxels (detail factor 6)

## Phase 2 — small batch (4 / 6 / 4)
- [x] Shared helpers: people/base_body.py, furniture/wear.py, weapons/common.py
- [x] Phase 1 models unchanged after refactor (digest test)
- [x] People: netrunner, corp_guard, noodle_vendor
- [x] Furniture: street_terminal, bar_counter, bar_stool, server_rack, hacker_desk
- [x] Weapons: scrap_pistol, pulse_pistol, kinetic_smg (held + detail)
- [x] Unit tests passing (`uv run pytest`) — 145 passed
- [x] Blender build of all 34 models, previews reviewed, .glb spot check
- [ ] Not verified: import into Unity and Godot; .fbx re-import
