"""Mystic mask-crowned Goblin Shaman on the 44-voxel GOBLIN_SKELETON."""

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
        tunic_key="cloth_dark",
        belt_key="arcane_purple",
        eye_key="arcane_glow",
    )

    # --- Torso: tattered purple mantle, glowing chest sigil, belt potion vials ---
    torso = grids["torso"]
    fill_mirror_x(torso, (-6, -3, 24), (-2, 3, 28), "arcane_purple")
    torso.fill_box((-5, 3, 22), (4, 4, 28), "cloth_dark")
    # Bone totem charm and glowing arcane breast-sigil on front.
    torso.fill_box((-2, -4, 23), (1, -4, 26), "bone")
    torso.recolor_box((-1, -4, 24), (0, -4, 25), "arcane_glow")
    # Hanging healing & poison flasks on belt corners (stays within x=-6..5).
    torso.fill_box((-6, -5, 16), (-5, -4, 19), "potion_green")
    torso.fill_box((4, -5, 16), (5, -4, 19), "potion_red")
    torso.recolor_box((-6, -5, 19), (-5, -4, 19), "cloth_linen")
    torso.recolor_box((4, -5, 19), (5, -4, 19), "cloth_linen")

    # --- Head: towering horned fetish mask-crown with glowing arcane jewel ---
    head = grids["head"]
    head.fill_box((-5, -7, 39), (4, 2, 42), "leather_brown")
    head.fill_box((-4, -7, 40), (3, -7, 43), "bone")
    head.recolor_box((-1, -7, 40), (0, -7, 41), "arcane_glow")
    # Curving bone mask horns and crimson shaman feathers.
    fill_mirror_x(head, (-7, -5, 40), (-5, -3, 42), "bone_shadow")
    fill_mirror_x(head, (-8, -4, 42), (-7, -3, 43), "bone")
    fill_mirror_x(head, (-3, 0, 42), (-2, 2, 43), "hood_crimson")

    # --- Feathered purple shoulder wraps and glowing arcane forearm tattoos ---
    for side, sign in (("R", -1), ("L", 1)):
        lo_x = -10 if side == "R" else 6
        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((lo_x - (1 if sign < 0 else 0), -2, 27), (lo_x + 3 + (1 if sign > 0 else 0), 2, 30), "arcane_purple")
        ua.recolor_box((lo_x, -2, 28), (lo_x + 3, 2, 28), "hood_crimson")

        la = grids[f"lower_arm_{side}"]
        la.recolor_box((lo_x, -2, 17), (lo_x + 3, -2, 18), "arcane_glow")
        la.fill_box((lo_x, -2, 15), (lo_x + 3, 1, 16), "bone")

    # --- Purple leg wraps and bare clawed green feet resting on z=0 ---
    for side in ("R", "L"):
        lo_x = -6 if side == "R" else 2
        ul = grids[f"upper_leg_{side}"]
        ul.recolor_box((lo_x, -2, 10), (lo_x + 3, 1, 13), "arcane_purple")
        ll = grids[f"lower_leg_{side}"]
        ll.recolor_box((lo_x, -2, 3), (lo_x + 3, 1, 6), "cloth_dark")
        ll.recolor_box((lo_x, -5, 0), (lo_x + 3, 2, 2), "goblin_skin")
        ll.recolor_box((lo_x, -5, 0), (lo_x + 3, -4, 1), "bone_shadow")

    return [assemble_goblin("goblin_shaman", grids)]
