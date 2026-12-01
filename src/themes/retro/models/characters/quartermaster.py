"""Quartermaster (the station vendor): stocky, a leather apron of pouches, green CRT goggles."""

from themes.retro.templates.hd_body import CHARACTER_WEAR, Outfit, build_body, humanoid_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("quartermaster", "station", "characters", rig="humanoid")
OUTFIT = Outfit("hull_dark", "rust_dark", "rubber", "hull_dark", "crt_green", skin="skin_light", hair="hair_dark")

_APRON_Y = -9  # one voxel in front of the stocky torso (front face at y = -8)


def _apron(torso: VoxelGrid, pelvis: VoxelGrid) -> None:
    """A rust leather apron from chest to thighs, with a hull_dark neck strap."""
    torso.fill_box((-7, _APRON_Y, 34), (6, _APRON_Y, 47), "rust")
    torso.fill_box((-6, _APRON_Y, 48), (-5, _APRON_Y, 51), "hull_dark")
    torso.fill_box((4, _APRON_Y, 48), (5, _APRON_Y, 51), "hull_dark")
    pelvis.fill_box((-7, _APRON_Y + 1, 26), (6, _APRON_Y + 1, 33), "rust")


def _pouches(torso: VoxelGrid) -> None:
    """Two rows of rust_dark pouches with hull_dark flaps on the apron front."""
    for x0 in (-6, -1, 4):
        for z0 in (36, 42):
            torso.fill_box((x0, _APRON_Y - 1, z0), (x0 + 2, _APRON_Y - 1, z0 + 3), "rust_dark")
            torso.fill_box((x0, _APRON_Y - 1, z0 + 3), (x0 + 2, _APRON_Y - 1, z0 + 3), "hull_dark")


def _crt_goggles(head: VoxelGrid) -> None:
    """Chunky goggles over the eyes: a hull_dark frame with two glowing green lenses, strapped round the head."""
    head.fill_box((-5, -6, 56), (4, -6, 60), "hull_dark")
    head.fill_box((-4, -7, 57), (-2, -7, 59), "crt_green")
    head.fill_box((1, -7, 57), (3, -7, 59), "crt_green")
    head.fill_box((-6, -5, 57), (-6, 4, 58), "hull_dark")
    head.fill_box((5, -5, 57), (5, 4, 58), "hull_dark")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT, stocky=True)
    _apron(body["torso"], body["pelvis"])
    _pouches(body["torso"])
    _crt_goggles(body["head"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR)
