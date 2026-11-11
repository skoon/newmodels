"""Female club bouncer: cropped hair, shades, braid and chrome forearms."""

from models.people import bouncer
from models.people.base_body import FACE, FRONT, assemble, build_body
from models.people.female_body import crop, feminize, makeup
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    crop(g, "hair_black")
    # braid down the neck
    g.fill_box((-1, 3, 24), (0, 3, 28), "hair_black")
    g.recolor_box((-4, FACE, 27), (3, FACE, 27), "eye_dark")
    g.recolor_box((-4, FACE + 1, 27), (-4, FACE + 1, 27), "eye_dark")
    g.recolor_box((3, FACE + 1, 27), (3, FACE + 1, 27), "eye_dark")
    g.recolor_box((-1, FACE, 25), (0, FACE, 25), "skin_shadow")
    makeup(g, lips="seat_red")
    g.set((3, 0, 26), "led_green")
    g.set((3, 0, 25), "cable_black")


def build() -> list[ModelSpec]:
    grids = build_body(bouncer.OUTFIT)
    bouncer.detail_torso(grids["torso"])
    bouncer.detail_limbs(grids)
    detail_head(grids["head"])
    feminize(grids, bouncer.OUTFIT)
    # the chest light moves onto the bust step instead of being buried behind it
    grids["torso"].recolor_box((1, FRONT - 1, 19), (1, FRONT - 1, 20), "neon_magenta")
    return [assemble("bouncer_female", grids)]
