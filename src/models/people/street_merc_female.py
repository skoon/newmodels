"""Female street merc: the same armored jacket, cyber eye and chrome left arm."""

from models.people import street_merc
from models.people.base_body import FRONT, assemble, build_body
from models.people.female_body import earrings, feminize, ponytail
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    grids = build_body(street_merc.OUTFIT)
    street_merc.detail_head(grids["head"])
    street_merc.detail_torso(grids["torso"])
    street_merc.detail_limbs(grids)
    feminize(grids, street_merc.OUTFIT)

    ponytail(grids["head"], "hair_black", hem_z=22)
    earrings(grids["head"])
    # chest plate follows the new bust step, plus a strap on the left thigh
    grids["torso"].recolor_box((-2, FRONT - 1, 19), (1, FRONT - 1, 20), "armor_grey")
    grids["upper_leg_L"].recolor_box((1, FRONT, 8), (3, 1, 8), "armor_grey")
    return [assemble("street_merc_female", grids)]
