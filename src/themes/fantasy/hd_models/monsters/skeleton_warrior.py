"""Rusted iron-armored Skeleton Warrior on the 64-voxel humanoid SKELETON."""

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
        eye_key="eye_dark",
    )

    # --- Head: battered spiked iron nasal helm leaving hollow face & teeth bare ---
    head = grids["head"]
    head.fill_box((-6, -5, 58), (5, 4, 62), "forged_iron")
    for cx in (-6, 5):
        for cy in (-5, 4):
            head.clear_box((cx, cy, 58), (cx, cy, 62))
    head.fill_box((-5, -4, 62), (4, 3, 63), "aged_iron")
    head.recolor_box((-5, -5, 58), (4, -5, 58), "aged_brass")  # Brow band
    head.fill_box((-1, -7, 54), (0, -6, 58), "forged_iron")     # Nasal guard bar
    head.recolor_box((2, -5, 59), (4, 2, 61), "rust")
    # Iron cheek guards framing jaw without hiding teeth.
    fill_mirror_x(head, (-7, -3, 52), (-6, 2, 58), "aged_iron")

    # --- Torso: leather baldric, spiked belt, tattered crimson war-tabard ---
    torso = grids["torso"]
    # Diagonal battered strap leaving ribs & spine prominently exposed.
    for step in range(9):
        bx = -5 + step
        bz = 42 - step
        torso.fill_box((bx, -4, bz), (bx + 1, -4, bz + 1), "leather_brown")
    torso.recolor_box((-2, -4, 38), (1, -4, 39), "aged_brass")
    # Rusted iron girdle belt over pelvic bones + torn crimson loin tabard.
    torso.fill_box((-7, -4, 24), (6, 3, 26), "aged_iron")
    torso.recolor_box((-2, -4, 24), (1, -4, 26), "aged_brass")
    torso.recolor_box((3, -4, 25), (5, -4, 26), "rust")
    torso.fill_box((-4, -4, 22), (3, -4, 24), "hood_crimson")
    torso.recolor_box((-3, 2, 22), (2, 3, 25), "hood_crimson")

    # --- Battered pauldrons & forearm vambraces over narrow skeletal arms ---
    for side, sign in (("R", -1), ("L", 1)):
        x0 = ARM_X[side]
        outer = x0 - 1 if sign < 0 else x0 + 6
        inner = x0 + 5 if sign < 0 else x0
        lo_x, hi_x = min(outer, inner), max(outer, inner)

        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((lo_x, -3, 41), (hi_x, 2, 45), "forged_iron" if side == "R" else "aged_iron")
        ua.recolor_box((lo_x, -3, 41), (hi_x, -3, 42), "aged_brass")
        ua.recolor_box((lo_x + 1, 0, 44), (hi_x - 1, 2, 45), "rust")
        spike_x = lo_x if sign < 0 else hi_x
        ua.fill_box((spike_x, -1, 45), (spike_x, 0, 47), "steel_blade")

        la = grids[f"lower_arm_{side}"]
        cx = x0 + 2
        la.fill_box((cx - 1, -2, 27), (cx + 2, 1, 32), "aged_iron")
        la.recolor_box((cx - 1, -2, 29), (cx + 2, -2, 30), "rust")

    # --- Heavy iron shin greaves & sabatons over slender bone femurs ---
    for side in ("R", "L"):
        lx0 = LEG_X[side]
        cx = lx0 + 2
        ll = grids[f"lower_leg_{side}"]
        ll.fill_box((cx - 1, -2, 3), (cx + 2, 1, 8), "forged_iron")
        ll.recolor_box((cx - 1, -2, 7), (cx + 2, -2, 8), "aged_brass")
        ll.recolor_box((cx - 1, -5, 0), (cx + 2, -2, 2), "leather_dark")
        ll.recolor_box((cx - 1, -5, 1), (cx + 2, -4, 1), "aged_iron")

    return [assemble_humanoid_monster("skeleton_warrior", grids)]
