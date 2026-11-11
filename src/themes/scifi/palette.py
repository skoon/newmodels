"""Sci-Fi theme palette: sterile ceramic white, space hull alloy, hazard stripes, and plasma glows."""

from collections.abc import Mapping
from voxelkit.palette import PaletteEntry, validate_palette

PALETTE: Mapping[str, PaletteEntry] = {
    # Skin & Hair
    "skin_space": PaletteEntry("#d9b59e"),
    "skin_shadow": PaletteEntry("#b08c77"),
    "hair_pilot": PaletteEntry("#22242e"),
    "eye_dark": PaletteEntry("#0c0d12"),
    # Space Suit & Hull Materials
    "hull_white": PaletteEntry("#e6ebf0"),
    "hull_grey": PaletteEntry("#8a94a6"),
    "hull_dark": PaletteEntry("#242833"),
    "carbon_black": PaletteEntry("#13151c"),
    "hazard_orange": PaletteEntry("#e65c00"),
    "hazard_yellow": PaletteEntry("#f0b800"),
    "suit_navy": PaletteEntry("#172238"),
    "suit_trim": PaletteEntry("#3a4f78"),
    "seal_rubber": PaletteEntry("#111317"),
    "visor_gold": PaletteEntry("#d4a82c"),
    "interior_floor": PaletteEntry("#2a2e3b"),
    "glass_cyan": PaletteEntry("#162b33"),
    # Stains & Thermal Wear
    "scuff_black": PaletteEntry("#14161f"),
    "burn_mark": PaletteEntry("#33241d"),
    "radiation_stain": PaletteEntry("#525945"),
    "heat_tint": PaletteEntry("#5e4869"),
    # Emissives (Plasma Coils, Energy Shields, Holo Displays)
    "warp_plasma_cyan": PaletteEntry("#00e5ff", emission=6.0, off_key="warp_plasma_off"),
    "warp_plasma_off": PaletteEntry("#00333d"),
    "shield_energy_blue": PaletteEntry("#3385ff", emission=5.0, off_key="shield_energy_off"),
    "shield_energy_off": PaletteEntry("#0a204d"),
    "alert_strobe_red": PaletteEntry("#ff2233", emission=5.0, off_key="alert_strobe_off"),
    "alert_strobe_off": PaletteEntry("#40080f"),
    "terminal_green": PaletteEntry("#00e676", emission=4.0, off_key="terminal_green_off"),
    "terminal_green_off": PaletteEntry("#003819"),
}

validate_palette(PALETTE)
