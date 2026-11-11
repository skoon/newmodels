"""Caped crusader: dark cowl, gold utility belt, chest bat-emblem, and dark flowing cape."""

from themes.superhero.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    add_cape,
    add_cowl_ears,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_hero",
    head_top="cape_dark",
    collar="cape_dark",
    torso="spandex_grey",
    belt="belt_utility",
    legs="spandex_grey",
    boots="spandex_black",
    upper_arm_R="spandex_grey",
    lower_arm_R="spandex_black",
    hand_R="spandex_black",
    upper_arm_L="spandex_grey",
    lower_arm_L="spandex_black",
    hand_L="spandex_black",
)


def _detail_head(g: VoxelGrid) -> None:
    # Full black cowl with jaw exposed
    g.recolor_box((-4, FACE, 26), (3, 2, 30), "cape_dark")
    g.recolor_box((-4, 0, 24), (-4, 2, 30), "cape_dark")
    g.recolor_box((3, 0, 24), (3, 2, 30), "cape_dark")
    g.recolor_box((-4, 1, 24), (3, 2, 30), "cape_dark")
    # White cowl eye slits
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "spandex_white")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "spandex_white")
    add_cowl_ears(g, "cape_dark")


def _detail_torso(g: VoxelGrid) -> None:
    # Black bat emblem on chest
    g.recolor_box((-3, FRONT, 19), (2, FRONT, 20), "spandex_black")
    g.recolor_box((-2, FRONT, 18), (1, FRONT, 21), "spandex_black")
    # Yellow utility belt pouches
    g.recolor_box((-4, FRONT, 12), (-3, FRONT, 12), "belt_pouches")
    g.recolor_box((2, FRONT, 12), (3, FRONT, 12), "belt_pouches")
    # Gold belt buckle
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "armor_gold")
    # Add flowing cape on back
    add_cape(g, "cape_dark")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Gauntlet fins on forearms
    grids["lower_arm_R"].recolor_box((-7, FRONT, 14), (-7, FRONT, 16), "armor_dark")
    grids["lower_arm_L"].recolor_box((6, FRONT, 14), (6, FRONT, 16), "armor_dark")
    # Knee pads
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, FRONT, 5), "armor_dark")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, FRONT, 4), "armor_dark")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("caped_crusader", grids)]
