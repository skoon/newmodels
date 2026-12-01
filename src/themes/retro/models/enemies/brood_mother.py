"""Brood Mother (derelict act boss): a tall alien matriarch, 112 voxels high, with four glowing yellow cheek sacs.

She stands on backward-bending legs with two small bone scythes on her chest. The sacs are the light source; the
muzzle marker is where her spit leaves.
"""

from themes.retro.palette import PALETTE
from themes.retro.templates.alien_body import alien_variants, build_alien
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "brood_mother",
    "derelict",
    "enemies",
    footprint_cells=(2, 2),
    rig="alien",
    lights=(LightSpec("light_sacs", PALETTE["sac_yellow"].hex, 1.5, 2.5),),
)

HEIGHT = 112
SCYTHE_LENGTH = 30


def build() -> list[ModelSpec]:
    return alien_variants(INFO, build_alien(HEIGHT, scythe_length=SCYTHE_LENGTH), height=HEIGHT)
