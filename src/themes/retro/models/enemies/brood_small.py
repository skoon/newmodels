"""Brood child (derelict): the smallest alien, 28 voxels high, with scythe nubs and no spit."""

from themes.retro.templates.alien_body import alien_variants, build_alien
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("brood_small", "derelict", "enemies", footprint_cells=(1, 1), rig="alien")

HEIGHT = 28
SCYTHE_LENGTH = 2  # nubs: the rig needs the same parts on every size


def build() -> list[ModelSpec]:
    return alien_variants(INFO, build_alien(HEIGHT, scythe_length=SCYTHE_LENGTH), height=HEIGHT, marker_names=())
