"""Brood spitter (derelict): the mid-size alien, 64 voxels high, with glowing cheek sacs and a spit muzzle."""

from themes.retro.palette import PALETTE
from themes.retro.templates.alien_body import alien_variants, build_alien
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "brood_medium",
    "derelict",
    "enemies",
    footprint_cells=(1, 1),
    rig="alien",
    lights=(LightSpec("light_sacs", PALETTE["sac_yellow"].hex, 0.8, 2.5),),
)

HEIGHT = 64
SCYTHE_LENGTH = 10


def build() -> list[ModelSpec]:
    return alien_variants(INFO, build_alien(HEIGHT, scythe_length=SCYTHE_LENGTH), height=HEIGHT)
