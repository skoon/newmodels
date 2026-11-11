"""Club bouncer: bald, bearded, dark shades and earpiece, chrome forearms under a black tee."""

from models.people.base_body import BACK, FACE, FRONT, Outfit, assemble, build_body
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_tan",
    head_top="skin_tan",
    collar="helmet_black",
    torso="helmet_black",
    belt="belt_brown",
    legs="pants_dark",
    boots="boot_black",
    upper_arm_R="skin_tan",
    lower_arm_R="chrome",
    hand_R="chrome_dark",
    upper_arm_L="skin_tan",
    lower_arm_L="chrome",
    hand_L="chrome_dark",
)


def _detail_head(g: VoxelGrid) -> None:
    # wraparound shades
    g.recolor_box((-4, FACE, 27), (3, FACE, 27), "eye_dark")
    g.recolor_box((-4, FACE + 1, 27), (-4, FACE + 1, 27), "eye_dark")
    g.recolor_box((3, FACE + 1, 27), (3, FACE + 1, 27), "eye_dark")
    # beard frames the jaw and leaves the mouth clear so the face still reads
    g.recolor_box((-4, FACE, 24), (3, FACE, 24), "hair_black")
    for x in (-4, -3, 2, 3):
        g.recolor_box((x, FACE, 25), (x, FACE, 25), "hair_black")
    g.recolor_box((-4, FACE + 1, 24), (-4, FACE + 1, 25), "hair_black")
    g.recolor_box((3, FACE + 1, 24), (3, FACE + 1, 25), "hair_black")
    g.recolor_box((-1, FACE, 25), (0, FACE, 25), "skin_shadow")
    # earpiece on the character's left
    g.set((3, 0, 26), "led_green")
    g.set((3, 0, 25), "cable_black")


def _detail_torso(g: VoxelGrid) -> None:
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "chrome")
    g.recolor_box((1, FRONT, 20), (2, FRONT, 20), "neon_magenta")
    # "security" bar across the back
    g.recolor_box((-3, BACK, 19), (2, BACK, 20), "corp_white")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    for side, x0, outer in (("R", -7, -7), ("L", 4, 6)):
        grids[f"upper_arm_{side}"].recolor_box((x0, FRONT, 21), (x0 + 2, BACK, 22), "helmet_black")
        lower = grids[f"lower_arm_{side}"]
        lower.recolor_box((x0, FRONT, 16), (x0 + 2, BACK, 16), "chrome_dark")
        lower.recolor_box((outer, -1, 13), (outer, 0, 15), "neon_cyan")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("bouncer", grids)]
