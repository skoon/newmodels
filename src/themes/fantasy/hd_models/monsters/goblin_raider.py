"""Scrappy scrap-armored Goblin Raider on the 44-voxel GOBLIN_SKELETON."""

from themes.fantasy.hd_models.monsters.rigs import (
    assemble_goblin,
    build_goblin_body,
    fill_mirror_x,
    recolor_mirror_x,
)
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    grids = build_goblin_body(
        skin_key="goblin_skin",
        shadow_key="orc_skin_shadow",
        tunic_key="leather_brown",
        belt_key="leather_dark",
        eye_key="gold_coin",
    )

    # --- Torso: scavenged iron breastplate, rust speckles, crimson neck rag ---
    torso = grids["torso"]
    torso.fill_box((-5, -4, 21), (4, -4, 27), "forged_iron")
    torso.recolor_box((-5, -4, 25), (4, -4, 27), "aged_iron")
    torso.recolor_box((-4, -4, 22), (-3, -4, 24), "rust")
    torso.recolor_box((2, -4, 23), (3, -4, 25), "rust")
    torso.recolor_box((-4, -4, 26), (-4, -4, 26), "aged_brass")
    torso.recolor_box((3, -4, 26), (3, -4, 26), "aged_brass")
    # Crimson raider bandana collar around neck.
    torso.fill_box((-4, -3, 28), (3, 2, 29), "hood_crimson")
    # Twin front leather pouches on belt.
    fill_mirror_x(torso, (-5, -5, 17), (-3, -5, 19), "leather_brown")

    # --- Head: jagged iron skullcap helm leaving long green ears exposed ---
    head = grids["head"]
    head.fill_box((-5, -6, 39), (4, 3, 42), "aged_iron")
    head.fill_box((-4, -5, 42), (3, 2, 43), "forged_iron")
    head.recolor_box((-5, -6, 39), (4, -6, 39), "forged_iron")
    head.recolor_box((-1, -6, 38), (0, -6, 40), "aged_iron")  # Short iron nasal guard
    head.recolor_box((1, -6, 41), (3, -6, 42), "rust")
    # Top iron spike ridge.
    head.fill_box((-1, -2, 43), (0, 0, 43), "steel_blade")
    # Gold earring hoop on left ear lobe (outer x untouched, centering preserved).
    head.set((10, -1, 35), "gold_coin")

    # --- Scavenged asymmetric-textured shoulder guards & cloth forearm wraps ---
    ua_r = grids["upper_arm_R"]
    ua_r.fill_box((-11, -3, 27), (-7, 2, 30), "forged_iron")
    ua_r.recolor_box((-11, -3, 29), (-9, 1, 30), "rust")
    ua_r.fill_box((-11, -1, 30), (-11, 0, 30), "steel_blade")

    ua_l = grids["upper_arm_L"]
    ua_l.fill_box((6, -3, 27), (10, 2, 30), "leather_dark")
    ua_l.recolor_box((8, -3, 28), (10, 1, 29), "aged_brass")

    for side in ("R", "L"):
        lo_x = -10 if side == "R" else 6
        la = grids[f"lower_arm_{side}"]
        la.recolor_box((lo_x, -2, 16), (lo_x + 3, 1, 19), "cloth_linen")
        la.recolor_box((lo_x, -2, 17), (lo_x + 3, 1, 17), "leather_dark")

    # --- Scrap iron shin guards and metal-toed boots ---
    for side in ("R", "L"):
        lo_x = -6 if side == "R" else 2
        ll = grids[f"lower_leg_{side}"]
        ll.fill_box((lo_x, -3, 3), (lo_x + 3, -2, 6), "aged_iron")
        ll.recolor_box((lo_x, -5, 1), (lo_x + 3, -4, 2), "forged_iron")

    recolor_mirror_x(head, (-4, -6, 37), (-3, -6, 38), "gold_coin")

    return [assemble_goblin("goblin_raider", grids)]
