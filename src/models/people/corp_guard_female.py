"""Female corp guard: sealed helmet and plated vest, ponytail out the back."""

from models.people import corp_guard
from models.people.base_body import FRONT, assemble, build_body
from models.people.female_body import feminize, ponytail
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    grids = build_body(corp_guard.OUTFIT)
    corp_guard.detail_head(grids["head"])
    corp_guard.detail_torso(grids["torso"])
    corp_guard.detail_limbs(grids)
    feminize(grids, corp_guard.OUTFIT)

    ponytail(grids["head"], "hair_black", hem_z=23)
    # helmet clamp holding the tail
    grids["head"].recolor_box((-1, 3, 28), (1, 3, 29), "corp_plate")
    grids["torso"].recolor_box((-2, FRONT - 1, 19), (1, FRONT - 1, 20), "corp_plate")
    # chevron and buckle follow the new bust and hip steps
    for x, z in ((0, 19), (1, 20), (1, 19)):
        grids["torso"].set((x, FRONT - 1, z), "corp_white")
    grids["torso"].recolor_box((-1, FRONT - 1, 12), (0, FRONT - 1, 12), "chrome")
    return [assemble("corp_guard_female", grids)]
