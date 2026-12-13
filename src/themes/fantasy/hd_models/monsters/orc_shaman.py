"""Mystic bone-draped Orc Shaman on the 64-voxel humanoid skeleton."""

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
        collar="bone",
        torso="orc_skin",
        belt="leather_dark",
        legs="cloth_dark",
        boots="leather_dark",
        upper_arm_R="orc_skin",
        lower_arm_R="orc_skin",
        hand_R="orc_skin_shadow",
        upper_arm_L="orc_skin",
        lower_arm_L="orc_skin",
        hand_L="orc_skin_shadow",
    )
    grids = build_orc_body(outfit)

    # --- Torso: bone fetish necklace, spirit stone amulet, glowing cyan chest runes ---
    torso = grids["torso"]
    # Tattered shaman chest mantle & bone tooth necklace.
    fill_mirror_x(torso, (-7, FRONT - 1, 41), (-4, FRONT - 1, 44), "leather_dark")
    fill_mirror_x(torso, (-6, BACK + 1, 40), (-3, BACK + 2, 44), "leather_dark")
    for tx in (-5, -3, 2, 4):
        torso.fill_box((tx, FRONT - 2, 40), (tx, FRONT - 2, 42), "bone")
    # Glowing emerald spirit amulet in center of chest.
    torso.fill_box((-2, FRONT - 2, 36), (1, FRONT - 2, 40), "aged_brass")
    torso.recolor_box((-1, FRONT - 2, 37), (0, FRONT - 2, 39), "potion_green")
    # Glowing shaman rune lines painted on chest sides & belly.
    recolor_mirror_x(torso, (-7, FRONT - 1, 33), (-6, FRONT - 1, 36), "rune_glow_cyan")
    torso.recolor_box((-3, FRONT - 1, 29), (2, FRONT - 1, 30), "rune_glow_cyan")
    # Purple & crimson shaman sash hanging from belt.
    torso.fill_box((-5, FRONT - 1, 22), (4, FRONT - 1, 25), "arcane_purple")
    torso.recolor_box((-2, FRONT - 1, 22), (1, FRONT - 1, 24), "hood_crimson")
    torso.fill_box((-2, FRONT - 2, 24), (1, FRONT - 2, 25), "bone")

    # --- Head: horned skull headdress crown, crimson feathers, glowing shaman eyes ---
    head = grids["head"]
    # Replace dark eyes with glowing spirit green eyes.
    recolor_mirror_x(head, (-3, FACE, 55), (-3, FACE, 55), "potion_green")
    # White bone warpaint stripes across cheeks and forehead rune.
    recolor_mirror_x(head, (-6, FACE, 52), (-4, FACE, 53), "bone")
    head.recolor_box((-1, FACE, 59), (0, FACE, 60), "rune_glow_cyan")
    # Ceremonial beast skull crown & tall swept bone horns (z = 60..63).
    head.fill_box((-8, -6, 61), (7, 5, 62), "leather_dark")
    head.clear_box((-8, -6, 63), (7, 5, 63))
    head.fill_box((-4, -2, 63), (3, 3, 63), "hair_black")
    head.fill_box((-3, -7, 61), (2, -6, 63), "bone")
    head.recolor_box((-1, -7, 62), (0, -7, 63), "rune_glow_cyan")
    fill_mirror_x(head, (-9, -3, 60), (-7, 0, 62), "bone")
    fill_mirror_x(head, (-11, -1, 61), (-9, 0, 63), "bone_shadow")
    # Trailing crimson feathers behind the headdress.
    fill_mirror_x(head, (-6, 5, 57), (-5, 6, 61), "hood_crimson")

    # --- Horned bone shoulder fetishes & glowing tattooed forearms ---
    for side, sign in (("R", -1), ("L", 1)):
        x0 = ARM_X[side]
        outer = x0 - 2 if sign < 0 else x0 + 7
        inner = x0 + 5 if sign < 0 else x0
        lo_x, hi_x = min(outer, inner), max(outer, inner)

        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((lo_x, FRONT - 1, 41), (hi_x, BACK + 1, 45), "leather_dark")
        # Curved upward shaman horn & red feather tuft on each shoulder (max z=47 < head z=48).
        horn_x = outer if sign < 0 else outer - 1
        ua.fill_box((horn_x, -1, 45), (horn_x + 1, 0, 47), "bone")
        ua.fill_box((lo_x + 2, 2, 43), (hi_x - 2, 3, 46), "hood_crimson")

        la = grids[f"lower_arm_{side}"]
        la_outer = x0 - 1 if sign < 0 else x0 + 6
        la_lo, la_hi = min(la_outer, inner), max(la_outer, inner)
        rune_lo, rune_hi = (la_lo, la_lo + 1) if sign < 0 else (la_hi - 1, la_hi)
        la.recolor_box((rune_lo, FRONT, 29), (rune_hi, FRONT, 32), "rune_glow_cyan")
        la.fill_box((la_lo, FRONT - 1, 26), (la_hi, BACK + 1, 28), "leather_brown")
        la.recolor_box((la_lo, FRONT - 1, 27), (la_hi, FRONT - 1, 27), "bone")

    # --- Wrapped cloth kilt legs, bone charms, and fur-cuffed boots ---
    for side in ("R", "L"):
        lx0 = LEG_X[side]
        ul = grids[f"upper_leg_{side}"]
        ul.recolor_box((lx0, FRONT - 1, 18), (lx0 + 5, FRONT - 1, 21), "arcane_purple")
        ll = grids[f"lower_leg_{side}"]
        ll.recolor_box((lx0, FRONT, 6), (lx0 + 5, BACK, 9), "cloth_linen")
        ll.recolor_box((lx0 + 1, FRONT, 7), (lx0 + 4, FRONT, 8), "leather_brown")

    return [assemble_humanoid_monster("orc_shaman", grids)]
