"""Dock worker: grey coveralls with hazard-striped bands, a tool belt, and a welding visor flipped down."""

from themes.retro.details import hazard_stripes
from themes.retro.templates.hd_body import CHARACTER_WEAR, Outfit, build_body, humanoid_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("dock_worker", "station", "characters", rig="humanoid")
OUTFIT = Outfit("hull", "hull_dark", "rubber", "hull_dark", "glass_dark", skin="skin_mid", hair="hair_dark")


def _hazard_bands(body: dict[str, VoxelGrid]) -> None:
    """Yellow/black striped bands across the chest and round both shins."""
    hazard_stripes(body["torso"], (-10, -6, 44), (9, 5, 47), period=4)
    hazard_stripes(body["shin_r"], (-8, -4, 8), (-2, 3, 10), period=4)
    hazard_stripes(body["shin_l"], (1, -4, 8), (7, 3, 10), period=4)


def _tool_belt(pelvis: VoxelGrid) -> None:
    pelvis.recolor_box((-8, -5, 30), (7, 4, 31), "rust_dark")
    for x0 in (-7, 2):
        pelvis.fill_box((x0, -7, 26), (x0 + 4, -6, 31), "rust_dark")
        pelvis.fill_box((x0, -7, 30), (x0 + 4, -7, 31), "hull_dark")


def _welding_visor(head: VoxelGrid) -> None:
    """A dark glass visor across the face in a hull_dark frame, hinged at the temples."""
    head.fill_box((-5, -6, 55), (4, -6, 61), "hull_dark")
    head.fill_box((-4, -7, 56), (3, -7, 60), "glass_dark")
    head.fill_box((-6, -5, 58), (-6, -3, 60), "hull_dark")
    head.fill_box((5, -5, 58), (5, -3, 60), "hull_dark")


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _hazard_bands(body)
    _tool_belt(body["pelvis"])
    _welding_visor(body["head"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR)
