"""Hulking spiked-iron Orc Warrior on the 64-voxel humanoid skeleton."""

from hd_models.people.base_body import ARM_X, BACK, FACE, FRONT, LEG_X, Outfit
from themes.fantasy.hd_models.monsters.rigs import (
    assemble_humanoid_monster,
    build_orc_body,
    fill_mirror_x,
    recolor_mirror_x,
)
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    outfit = Outfit(
        skin="orc_skin",
        head_top="hair_black",
        collar="leather_dark",
        torso="orc_skin",
        belt="leather_dark",
        legs="leather_brown",
        boots="leather_dark",
        upper_arm_R="orc_skin",
        lower_arm_R="orc_skin",
        hand_R="orc_skin_shadow",
        upper_arm_L="orc_skin",
        lower_arm_L="orc_skin",
        hand_L="orc_skin_shadow",
    )
    grids = build_orc_body(outfit)

    # --- Torso: studded leather bandolier, heavy iron belt buckle, war-paint ---
    torso = grids["torso"]
    # Diagonal leather baldric across broad emerald chest & back.
    for step in range(9):
        bx = -6 + step
        bz = 38 - step
        torso.fill_box((bx, FRONT - 1, bz), (bx + 2, FRONT - 1, bz + 2), "leather_brown")
        torso.fill_box((bx, BACK + 1, bz), (bx + 2, BACK + 1, bz + 2), "leather_brown")
    torso.recolor_box((-1, FRONT - 1, 32), (0, FRONT - 1, 33), "aged_iron")
    # Heavy belt plate + brass clasp & crimson war loincloth tabard.
    torso.fill_box((-3, FRONT - 2, 23), (2, FRONT - 1, 26), "aged_iron")
    torso.recolor_box((-2, FRONT - 2, 24), (1, FRONT - 2, 25), "aged_brass")
    torso.fill_box((-4, FRONT - 1, 22), (3, FRONT - 1, 23), "hood_crimson")
    torso.recolor_box((-3, BACK, 22), (2, BACK, 24), "hood_crimson")
    # Crimson warpaint slashing across left shoulder & chest.
    torso.recolor_box((2, FRONT - 1, 39), (5, FRONT - 1, 41), "hood_crimson")

    # --- Head: jagged black mohawk ridge, ponytail braid, and face warpaint ---
    head = grids["head"]
    head.recolor_box((-8, -6, 62), (-3, 5, 62), "orc_skin")
    head.recolor_box((2, -6, 62), (7, 5, 62), "orc_skin")
    head.clear_box((-8, -6, 63), (-3, 5, 63))
    head.clear_box((2, -6, 63), (7, 5, 63))
    head.fill_box((-2, -5, 63), (1, 4, 63), "hair_black")
    head.fill_box((-2, 5, 52), (1, 6, 62), "hair_black")
    head.recolor_box((-2, 5, 58), (1, 6, 59), "aged_brass")
    # War-paint bar across cheek/brow ridge & eye scar.
    head.recolor_box((-6, FACE - 1, 56), (-4, FACE - 1, 57), "hood_crimson")
    head.recolor_box((-6, FACE, 52), (-4, FACE, 53), "blood_dried")

    # --- Massive spiked iron pauldrons and iron-studded vambraces ---
    for side, sign in (("R", -1), ("L", 1)):
        x0 = ARM_X[side]
        outer = x0 - 2 if sign < 0 else x0 + 7
        inner = x0 + 5 if sign < 0 else x0
        lo_x, hi_x = min(outer, inner), max(outer, inner)

        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((lo_x, FRONT - 1, 40), (hi_x, BACK + 1, 45), "forged_iron")
        ua.recolor_box((lo_x, FRONT - 1, 40), (hi_x, BACK + 1, 40), "aged_brass")
        ua.recolor_box((lo_x, FRONT - 1, 42), (hi_x, BACK + 1, 42), "aged_iron")
        spike_x = outer - 1 if sign < 0 else outer + 1
        ua.fill_box((spike_x, -1, 43), (spike_x, 0, 45), "steel_blade")
        ua.fill_box((lo_x + 2, -1, 46), (hi_x - 2, 0, 47), "steel_blade")

        la = grids[f"lower_arm_{side}"]
        la_outer = x0 - 1 if sign < 0 else x0 + 6
        la_lo, la_hi = min(la_outer, inner), max(la_outer, inner)
        la.fill_box((la_lo, FRONT - 1, 27), (la_hi, BACK + 1, 32), "forged_iron")
        la.recolor_box((la_lo, FRONT - 1, 27), (la_hi, BACK + 1, 27), "leather_dark")
        stud_x = la_lo if sign < 0 else la_hi
        la.recolor_box((stud_x, -1, 29), (stud_x, 0, 30), "steel_blade")

    # --- Heavy iron-plated shin greaves and reinforced war boots ---
    for side in ("R", "L"):
        lx0 = LEG_X[side]
        ll = grids[f"lower_leg_{side}"]
        ll.fill_box((lx0, FRONT - 1, 4), (lx0 + 5, FRONT, 9), "forged_iron")
        ll.recolor_box((lx0 + 1, FRONT - 1, 8), (lx0 + 4, FRONT - 1, 9), "aged_brass")
        ll.recolor_box((lx0, -6, 1), (lx0 + 5, -5, 3), "aged_iron")

    fill_mirror_x(grids["torso"], (-7, FRONT - 1, 24), (-7, FRONT - 1, 25), "aged_brass")

    return [assemble_humanoid_monster("orc_warrior", grids)]
