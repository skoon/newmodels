"""Superhero theme palette: bold primaries, glossy spandex, high-tech metals, and power emissives."""

from collections.abc import Mapping
from voxelkit.palette import PaletteEntry, validate_palette

PALETTE: Mapping[str, PaletteEntry] = {
    # Skin & Hair
    "skin_hero": PaletteEntry("#e5b89a"),
    "skin_shadow": PaletteEntry("#bf9175"),
    "hair_dark": PaletteEntry("#1a1a21"),
    "hair_gold": PaletteEntry("#c7a442"),
    "eye_dark": PaletteEntry("#0a0a0f"),
    # Spandex & Suit Fabrics
    "spandex_blue": PaletteEntry("#1a48c4"),
    "spandex_red": PaletteEntry("#c42323"),
    "spandex_black": PaletteEntry("#14151a"),
    "spandex_grey": PaletteEntry("#2f323d"),
    "spandex_white": PaletteEntry("#e8ebf0"),
    "cape_crimson": PaletteEntry("#9c171e"),
    "cape_dark": PaletteEntry("#1c1c24"),
    "belt_utility": PaletteEntry("#e0b328"),
    "belt_pouches": PaletteEntry("#b88f1d"),
    # Armor & Metal
    "armor_silver": PaletteEntry("#a8b2c2"),
    "armor_dark": PaletteEntry("#3a3d47"),
    "armor_gold": PaletteEntry("#d9a421"),
    "carbon_fiber": PaletteEntry("#22232b"),
    # Tech / Interior
    "console_housing": PaletteEntry("#181921"),
    "console_panel": PaletteEntry("#2a2c38"),
    "glass_dark": PaletteEntry("#101218"),
    # Stains & Battle Wear
    "scuff_black": PaletteEntry("#1e1e24"),
    "scuff_grey": PaletteEntry("#5e6270"),
    "burn_mark": PaletteEntry("#2b2420"),
    "dirt": PaletteEntry("#3b3126"),
    # Emissives (Reactors, Visors, and Tactical Displays)
    "chest_emblem_glow": PaletteEntry("#ffe600", emission=5.0, off_key="chest_emblem_off"),
    "chest_emblem_off": PaletteEntry("#423a05"),
    "visor_glow_cyan": PaletteEntry("#00f0ff", emission=5.0, off_key="visor_glow_off"),
    "visor_glow_off": PaletteEntry("#003940"),
    "reactor_glow_blue": PaletteEntry("#2979ff", emission=6.0, off_key="reactor_glow_off"),
    "reactor_glow_off": PaletteEntry("#0a204d"),
    "console_screen_amber": PaletteEntry("#ffab00", emission=4.0, off_key="console_amber_off"),
    "console_amber_off": PaletteEntry("#3d2600"),
}

validate_palette(PALETTE)
