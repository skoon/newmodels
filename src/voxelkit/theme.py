"""Theme specification and rendering presets."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from voxelkit.config import PREVIEW_RESOLUTION_PX
from voxelkit.model import ModelSpec
from voxelkit.palette import PaletteEntry


@dataclass(frozen=True)
class RenderPreset:
    """Settings for preview rendering and environment lighting."""

    backdrop_color: tuple[float, float, float, float] = (0.012, 0.014, 0.03, 1.0)
    ambient_strength: float = 1.0
    key_strength: float = 3.5
    fill_strength: float = 1.2
    bloom_strength: float = 0.35
    resolution_px: int = PREVIEW_RESOLUTION_PX


@dataclass(frozen=True)
class Theme:
    """A self-contained theme packet: palette, render style, wear rules, and models."""

    name: str
    display_name: str
    description: str
    palette: Mapping[str, PaletteEntry]
    render_preset: RenderPreset = field(default_factory=RenderPreset)
    people: tuple[Any, ...] = ()
    furniture: tuple[Any, ...] = ()
    weapons: tuple[Any, ...] = ()
    vehicles: tuple[Any, ...] = ()
    spec_provider: Callable[[], list[ModelSpec]] | None = None
    # Parallel high-detail / large-scale model tracks (reusing this theme's palette & render preset)
    hd_structures: tuple[Any, ...] = ()
    hd_props: tuple[Any, ...] = ()
    hd_furniture: tuple[Any, ...] = ()
    hd_vehicles: tuple[Any, ...] = ()
    hd_people: tuple[Any, ...] = ()
    hd_weapons: tuple[Any, ...] = ()
    hd_monsters: tuple[Any, ...] = ()
    hd_spec_provider: Callable[[], list[ModelSpec]] | None = None
    # when set, build_hd.py writes <name>.manifest.json next to each export
    manifest_provider: Callable[[ModelSpec], dict[str, Any]] | None = None

    def all_specs(self) -> list[ModelSpec]:
        if self.spec_provider is not None:
            return self.spec_provider()
        modules = (*self.people, *self.furniture, *self.weapons, *self.vehicles)
        return [spec for module in modules for spec in module.build()]

    def all_hd_specs(self) -> list[ModelSpec]:
        if self.hd_spec_provider is not None:
            return self.hd_spec_provider()
        modules = (
            *self.hd_structures,
            *self.hd_props,
            *self.hd_furniture,
            *self.hd_vehicles,
            *self.hd_people,
            *self.hd_weapons,
            *self.hd_monsters,
        )
        return [spec for module in modules for spec in module.build()]
