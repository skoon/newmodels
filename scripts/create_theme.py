"""Scaffold a new Theme Packet for the voxelkit pipeline.

Usage:
    uv run python scripts/create_theme.py <theme_id> [--display-name "Name"] [--description "Desc"]

Example:
    uv run python scripts/create_theme.py western --display-name "Wild West" --description "Cowboys, saloons, and revolvers"
"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = PROJECT_ROOT / "src" / "themes"


def scaffold_theme(name: str, display_name: str, description: str) -> Path:
    theme_dir = THEMES_DIR / name
    if theme_dir.exists():
        raise FileExistsError(f"Theme directory already exists: {theme_dir}")

    # Create directory structure
    for sub in ("templates", "models/people", "models/furniture", "models/weapons"):
        (theme_dir / sub).mkdir(parents=True, exist_ok=True)

    # 1. palette.py
    palette_code = f'''"""Palette for {display_name} theme."""

from collections.abc import Mapping
from voxelkit.palette import PaletteEntry, validate_palette

PALETTE: Mapping[str, PaletteEntry] = {{
    # Base tones
    "base_dark": PaletteEntry("#1c1d24"),
    "base_mid": PaletteEntry("#4a4d59"),
    "base_light": PaletteEntry("#a2a8b8"),
    "accent_primary": PaletteEntry("#2b6cb0"),
    # Skin & hair
    "skin_default": PaletteEntry("#d9b59e"),
    "hair_dark": PaletteEntry("#1c1b21"),
    "eye_dark": PaletteEntry("#0c0d12"),
    # Stains
    "stain_dirt": PaletteEntry("#2e261f"),
    "stain_rust": PaletteEntry("#66331a"),
    # Emissives (must declare non-emissive off_key twins)
    "glow_primary": PaletteEntry("#2b6cb0", emission=5.0, off_key="glow_primary_off"),
    "glow_primary_off": PaletteEntry("#0f243b"),
}}

validate_palette(PALETTE)
'''
    (theme_dir / "palette.py").write_text(palette_code, encoding="utf-8")

    # 2. wear.py
    wear_code = f'''"""Wear and variant generator for {display_name}."""

from collections.abc import Callable
from themes.{name}.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Part
from voxelkit.variants import WearRules, apply_wear, power_off

WEAR_SEED = 2026

DEFAULT_WEAR_RULES = WearRules(
    stain_map={{
        "base_light": ("stain_dirt", "stain_rust"),
        "base_mid": ("stain_dirt",),
        "accent_primary": ("stain_dirt",),
    }},
    stain_count=10,
    chip_chance=0.04,
    dead_chance=0.10,
    chip_keys=frozenset({{"base_light", "base_mid"}}),
)


def _spec(name: str, grid: VoxelGrid) -> ModelSpec:
    return ModelSpec(name=name, category="furniture", parts=(Part(name, grid),))


def _is_powered(grid: VoxelGrid) -> bool:
    return any(PALETTE[key].emission > 0 for key in grid.keys_used())


def furniture_variants(
    name: str,
    clean: VoxelGrid,
    rules: WearRules = DEFAULT_WEAR_RULES,
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
) -> list[ModelSpec]:
    worn = apply_wear(clean, rules, PALETTE, WEAR_SEED)
    if add_worn_detail is not None:
        add_worn_detail(worn)

    if not _is_powered(clean):
        return [_spec(f"{{name}}_clean", clean), _spec(f"{{name}}_worn", worn)]
    return [
        _spec(f"{{name}}_clean_on", clean),
        _spec(f"{{name}}_clean_off", power_off(clean, PALETTE)),
        _spec(f"{{name}}_worn_on", worn),
        _spec(f"{{name}}_worn_off", power_off(worn, PALETTE)),
    ]
'''
    (theme_dir / "wear.py").write_text(wear_code, encoding="utf-8")

    # 3. render_preset.py
    render_code = f'''"""Render lighting and backdrop preset for {display_name}."""

from voxelkit.theme import RenderPreset

RENDER_PRESET = RenderPreset(
    backdrop_color=(0.012, 0.014, 0.025, 1.0),
    ambient_strength=1.1,
    key_strength=3.8,
    fill_strength=1.2,
    bloom_strength=0.30,
    resolution_px=800,
)
'''
    (theme_dir / "render_preset.py").write_text(render_code, encoding="utf-8")

    # 4. templates/base_character.py
    base_char_code = '''"""Shared character skeleton adapter."""

from models.people.base_body import (
    ARM_X,
    BACK,
    FACE,
    FRONT,
    LEG_X,
    SKELETON,
    Outfit,
    assemble,
    build_body,
)
'''
    (theme_dir / "templates" / "base_character.py").write_text(base_char_code, encoding="utf-8")

    # 5. models/registry.py
    registry_code = '''"""Model registry for theme."""

from voxelkit.model import ModelSpec

PEOPLE: tuple = ()
FURNITURE: tuple = ()
WEAPONS: tuple = ()


def all_specs() -> list[ModelSpec]:
    return [spec for module in (*PEOPLE, *FURNITURE, *WEAPONS) for spec in module.build()]
'''
    (theme_dir / "models" / "registry.py").write_text(registry_code, encoding="utf-8")

    # 6. theme.py
    theme_code = f'''"""Theme definition for {display_name}."""

from themes.{name}.models import registry
from themes.{name}.palette import PALETTE
from themes.{name}.render_preset import RENDER_PRESET
from voxelkit.theme import Theme

THEME = Theme(
    name="{name}",
    display_name="{display_name}",
    description="{description}",
    palette=PALETTE,
    render_preset=RENDER_PRESET,
    people=registry.PEOPLE,
    furniture=registry.FURNITURE,
    weapons=registry.WEAPONS,
    spec_provider=registry.all_specs,
)
'''
    (theme_dir / "theme.py").write_text(theme_code, encoding="utf-8")

    print(f"Scaffolded theme packet at {theme_dir}")
    return theme_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a new theme packet.")
    parser.add_argument("name", help="Theme identifier (short lowercase, e.g. western)")
    parser.add_argument("--display-name", default=None, help="Human-readable title")
    parser.add_argument("--description", default="", help="Theme aesthetic description")
    args = parser.parse_args()

    display = args.display_name or args.name.capitalize()
    scaffold_theme(args.name.lower(), display, args.description)


if __name__ == "__main__":
    main()
