"""Phylactery-cored Lich Skeleton Mage on the 64-voxel humanoid SKELETON."""

from hd_models.people.base_body import ARM_X, LEG_X
from themes.fantasy.hd_models.monsters.rigs import (
    assemble_humanoid_monster,
    build_skeleton_body,
    fill_mirror_x,
)
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    grids = build_skeleton_body(
        bone_key="bone",
        shadow_key="bone_shadow",
        eye_key="arcane_glow",
    )

    # --- Head: horned brass lich crown & tattered purple cowl over bare skull ---
    head = grids["head"]
    # Tattered cowl framing back and temples while keeping face & eyes bare.
    head.fill_box((-7, -1, 52), (6, 4, 62), "arcane_purple")
    for cx in (-7, 6):
        for cy in (-1, 4):
            head.clear_box((cx, cy, 52), (cx, cy, 62))
    head.fill_box((-6, -5, 58), (5, 3, 62), "arcane_purple")
    head.fill_box((-5, -4, 62), (4, 2, 63), "cloth_dark")
    # Re-carve bare skull forehead/brow & glowing eyes clearly visible inside hood.
    head.fill_box((-4, -6, 56), (3, -5, 58), "bone")
    # Ornate aged brass circlet + glowing soul gem + swept horns.
    head.fill_box((-6, -6, 58), (5, 3, 59), "aged_brass")
    head.fill_box((-1, -7, 58), (0, -6, 60), "rune_glow_cyan")
    fill_mirror_x(head, (-7, -5, 60), (-5, -3, 63), "aged_brass")

    # --- Torso: necromancer shoulder stole, open ribcage housing cyan soul-core ---
    torso = grids["torso"]
    # Open sternum window so the glowing phylactery heart shines through the ribcage.
    torso.clear_box((-1, -4, 36), (0, -3, 39))
    torso.fill_box((-2, -2, 36), (1, 0, 39), "arcane_glow")
    torso.fill_box((-1, -3, 37), (0, -1, 38), "rune_glow_cyan")
    # Necromancer purple mantle draping upper shoulders and spine.
    fill_mirror_x(torso, (-8, -3, 41), (-3, 3, 46), "arcane_purple")
    torso.fill_box((-6, 2, 30), (5, 3, 45), "cloth_dark")
    torso.recolor_box((-5, 3, 33), (4, 3, 43), "arcane_purple")
    # Gold/brass clasp sash & crimson-trimmed tattered belt skirt.
    torso.fill_box((-7, -4, 24), (6, 3, 26), "arcane_purple")
    torso.fill_box((-2, -4, 24), (1, -4, 26), "aged_brass")
    torso.fill_box((-6, -4, 22), (-3, -4, 24), "cloth_dark")
    torso.fill_box((2, -4, 22), (5, -4, 24), "cloth_dark")
    torso.fill_box((-2, -4, 22), (1, -4, 24), "hood_crimson")

    # --- Draped arcane pauldrons & rune-glowing forearm bracers ---
    for side, sign in (("R", -1), ("L", 1)):
        x0 = ARM_X[side]
        outer = x0 - 1 if sign < 0 else x0 + 6
        inner = x0 + 5 if sign < 0 else x0
        lo_x, hi_x = min(outer, inner), max(outer, inner)

        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((lo_x, -3, 38), (hi_x, 2, 45), "arcane_purple")
        ua.recolor_box((lo_x, -3, 38), (hi_x, -3, 39), "aged_brass")
        ua.recolor_box((lo_x, 0, 42), (hi_x, 2, 44), "cloth_dark")

        la = grids[f"lower_arm_{side}"]
        cx = x0 + 2
        la.fill_box((cx - 1, -2, 26), (cx + 2, 1, 30), "cloth_dark")
        la.recolor_box((cx - 1, -2, 27), (cx + 2, -2, 28), "arcane_glow")
        la.recolor_box((cx - 1, -2, 29), (cx + 2, 1, 29), "aged_brass")

    # --- Tattered floating robe panels over thighs, leaving bony shins bare ---
    for side in ("R", "L"):
        lx0 = LEG_X[side]
        cx = lx0 + 2
        ul = grids[f"upper_leg_{side}"]
        ul.fill_box((cx - 2, -2, 13), (cx + 3, 2, 21), "cloth_dark")
        ul.recolor_box((cx - 1, -2, 14), (cx + 2, -2, 21), "arcane_purple")
        ul.recolor_box((cx - 1, -2, 13), (cx + 2, -2, 13), "aged_brass")

        ll = grids[f"lower_leg_{side}"]
        ll.recolor_box((cx - 1, -4, 0), (cx + 2, 1, 2), "cloth_dark")
        ll.recolor_box((cx - 1, -5, 0), (cx + 2, -4, 1), "bone")

    return [assemble_humanoid_monster("skeleton_mage", grids)]
