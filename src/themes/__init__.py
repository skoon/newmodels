"""Theme registry and discovery."""

from typing import Mapping

from hd_models import registry as cyberpunk_hd_registry
from models import registry as cyberpunk_registry
from voxelkit.palette import PALETTE as CYBERPUNK_PALETTE
from voxelkit.theme import RenderPreset, Theme

_THEMES: dict[str, Theme] = {}


def register_theme(theme: Theme) -> None:
    _THEMES[theme.name] = theme


def get_theme(name: str) -> Theme:
    if name not in _THEMES:
        # Lazy load built-in themes
        if name == "fantasy":
            from themes.fantasy.theme import FANTASY_THEME
            register_theme(FANTASY_THEME)
        elif name == "superhero":
            from themes.superhero.theme import SUPERHERO_THEME
            register_theme(SUPERHERO_THEME)
        elif name == "scifi":
            from themes.scifi.theme import SCIFI_THEME
            register_theme(SCIFI_THEME)
        elif name == "cyberpunk":
            register_theme(_cyberpunk_theme())
        else:
            # Dynamic import for custom themes
            try:
                import importlib
                mod = importlib.import_module(f"themes.{name}.theme")
                for attr in ("THEME", f"{name.upper()}_THEME", "theme"):
                    if hasattr(mod, attr):
                        register_theme(getattr(mod, attr))
                        break
            except (ImportError, AttributeError):
                pass

    if name not in _THEMES:
        available = ", ".join(sorted(list_themes()))
        raise KeyError(f"theme {name!r} not found. Available themes: {available}")
    return _THEMES[name]


def list_themes() -> list[str]:
    # Ensure standard themes are discovered
    for t in ("cyberpunk", "fantasy", "superhero", "scifi", "retro"):
        try:
            get_theme(t)
        except (ImportError, KeyError):
            pass
    return sorted(_THEMES.keys())


def all_themes() -> Mapping[str, Theme]:
    list_themes()
    return dict(_THEMES)


def _cyberpunk_theme() -> Theme:
    return Theme(
        name="cyberpunk",
        display_name="Cyberpunk Neon Noir",
        description="High-tech low-life neon noir aesthetic with dark bases and vibrant emissive accents.",
        palette=CYBERPUNK_PALETTE,
        render_preset=RenderPreset(
            backdrop_color=(0.012, 0.014, 0.03, 1.0),
            ambient_strength=1.0,
            key_strength=3.5,
            fill_strength=1.2,
            bloom_strength=0.35,
        ),
        people=cyberpunk_registry.PEOPLE,
        furniture=cyberpunk_registry.FURNITURE,
        weapons=cyberpunk_registry.WEAPONS,
        vehicles=getattr(cyberpunk_registry, "VEHICLES", ()),
        spec_provider=cyberpunk_registry.all_specs,
        hd_structures=cyberpunk_hd_registry.STRUCTURES,
        hd_props=cyberpunk_hd_registry.PROPS,
        hd_furniture=cyberpunk_hd_registry.FURNITURE,
        hd_vehicles=cyberpunk_hd_registry.VEHICLES,
        hd_people=cyberpunk_hd_registry.PEOPLE,
        hd_weapons=cyberpunk_hd_registry.WEAPONS,
        hd_spec_provider=cyberpunk_hd_registry.all_specs,
    )


register_theme(_cyberpunk_theme())
