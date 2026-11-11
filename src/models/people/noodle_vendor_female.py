"""Female noodle vendor: cap, stained apron, rolled sleeves, wrist implant."""

from models.people import noodle_vendor
from models.people.base_body import FRONT, assemble, build_body
from models.people.female_body import feminize, makeup, ponytail
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    grids = build_body(noodle_vendor.OUTFIT)
    noodle_vendor.detail_head(grids["head"])
    noodle_vendor.detail_torso(grids["torso"])
    noodle_vendor.detail_limbs(grids)
    feminize(grids, noodle_vendor.OUTFIT)

    ponytail(grids["head"], "hair_black", hem_z=20)
    makeup(grids["head"], lips="skin_brown_shadow")
    # apron continues over the bust step and the hem sits at the waist
    grids["torso"].recolor_box((-2, FRONT - 1, 19), (1, FRONT - 1, 20), "apron_cream")
    return [assemble("noodle_vendor_female", grids)]
