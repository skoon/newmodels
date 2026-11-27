"""Voxel Retro-Futuristic theme packet (HD track only)."""

from typing import Any

from themes.retro.models import registry
from themes.retro.palette import PALETTE
from themes.retro.render_preset import RETRO_RENDER_PRESET
from voxelkit.manifest import build_manifest
from voxelkit.model import ModelSpec
from voxelkit.theme import Theme


def _manifest(spec: ModelSpec) -> dict[str, Any]:
    return build_manifest(spec, registry.info_for(spec.name), PALETTE, theme="retro")


RETRO_THEME = Theme(
    name="retro",
    display_name="Voxel Retro-Futuristic",
    description=(
        "Lived-in 70s/80s space hardware: weathered warm hull plating, rust, hazard stripes, "
        "chunky CRTs and blinking LEDs."
    ),
    palette=PALETTE,
    render_preset=RETRO_RENDER_PRESET,
    hd_structures=registry.TILES,
    hd_props=(*registry.PROPS, *registry.WEAPONS, *registry.ITEMS),
    hd_people=(*registry.CHARACTERS, *registry.ENEMIES),
    manifest_provider=_manifest,
)
