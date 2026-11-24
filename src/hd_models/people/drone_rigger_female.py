"""HD Hacker — Drone Rigger (Female): hardware hacker & tactical drone controller."""

from hd_models.people.base_body import (
    FACE,
    FRONT,
    assemble,
    build_body,
    paint_eyes,
)
from hd_models.people.drone_rigger import OUTFIT, detail_limbs, detail_torso
from hd_models.people.female_body import asymmetric_bob, earrings, feminize, makeup
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    # Use asymmetric bob (z >= 48) so hair never collides with the backpack antennas
    asymmetric_bob(g, "hair_black", accent_key="led_green")
    paint_eyes(g, "eye_dark")
    makeup(g, lips="seat_red")
    earrings(g, "led_green")
    # AR targeting monocle over left eye (+X), sized to slimmed female skull
    g.fill_box((1, FACE - 1, 53), (5, FACE, 57), "led_green")
    g.recolor_box((1, FACE - 1, 57), (5, FACE, 57), "chrome_dark")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    # Repaint tactical chest harness & status LEDs across the bust step
    torso = grids["torso"]
    torso.recolor_box((-5, FRONT - 2, 37), (4, FRONT - 1, 41), "armor_grey")
    torso.recolor_box((-2, FRONT - 2, 38), (1, FRONT - 2, 40), "bezel")
    torso.set((-1, FRONT - 2, 39), "led_green")
    torso.set((0, FRONT - 2, 39), "led_amber")
    return [assemble("drone_rigger_female", grids)]
