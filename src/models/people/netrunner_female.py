"""Female netrunner: hood down, visor band, cyberdeck still cabled into the neck."""

from models.people import netrunner
from models.people.base_body import FACE, FRONT, assemble, build_body
from models.people.female_body import earrings, feminize, ponytail
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    ponytail(g, "hair_black", hem_z=22, tie="neon_cyan")
    g.recolor_box((-3, FACE, 29), (2, FACE, 29), "hoodie_dark")
    g.recolor_box((-3, FACE, 27), (2, FACE, 27), "neon_cyan")
    g.recolor_box((-1, FACE, 25), (0, FACE, 25), "skin_pale_shadow")
    earrings(g, "led_green")


def build() -> list[ModelSpec]:
    grids = build_body(netrunner.OUTFIT)
    netrunner.detail_torso(grids["torso"])
    netrunner.detail_limbs(grids)
    feminize(grids, netrunner.OUTFIT)
    detail_head(grids["head"])
    # chest strip sits on the bust step so it still has faces to show
    grids["torso"].recolor_box((1, FRONT - 1, 19), (1, FRONT - 1, 20), "neon_magenta")
    return [assemble("netrunner_female", grids)]
