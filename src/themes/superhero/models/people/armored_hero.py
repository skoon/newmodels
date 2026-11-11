"""Armored hero: powered red and gold titanium chassis with glowing chest arc reactor and visor."""

from themes.superhero.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="armor_gold",
    head_top="spandex_red",
    collar="spandex_red",
    torso="spandex_red",
    belt="armor_gold",
    legs="spandex_red",
    boots="spandex_red",
    upper_arm_R="spandex_red",
    lower_arm_R="armor_gold",
    hand_R="armor_gold",
    upper_arm_L="spandex_red",
    lower_arm_L="armor_gold",
    hand_L="armor_gold",
)


def _detail_head(g: VoxelGrid) -> None:
    # Gold faceplate on red helmet
    g.recolor_box((-4, FACE, 24), (3, 2, 30), "spandex_red")
    g.recolor_box((-3, FACE, 25), (2, FACE, 29), "armor_gold")
    # Glowing cyan eye slit lenses
    g.recolor_box((-2, FACE, 27), (-1, FACE, 27), "visor_glow_cyan")
    g.recolor_box((0, FACE, 27), (1, FACE, 27), "visor_glow_cyan")


def _detail_torso(g: VoxelGrid) -> None:
    # Gold pectoral plating
    g.recolor_box((-3, FRONT, 17), (-1, FRONT, 21), "armor_gold")
    g.recolor_box((0, FRONT, 17), (2, FRONT, 21), "armor_gold")
    # Glowing central arc reactor core
    g.recolor_box((-1, FRONT, 18), (0, FRONT, 19), "reactor_glow_blue")
    # Gold ab plating
    g.recolor_box((-2, FRONT, 13), (1, FRONT, 15), "armor_gold")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Red shoulder bells
    grids["upper_arm_R"].recolor_box((-7, FRONT, 20), (-5, BACK, 22), "armor_gold")
    grids["upper_arm_L"].recolor_box((4, FRONT, 20), (6, BACK, 22), "armor_gold")
    # Gold thigh armor and knee plates
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 6), (x0 + 2, FRONT, 9), "armor_gold")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 3), (x0 + 2, FRONT, 5), "armor_gold")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("armored_hero", grids)]
