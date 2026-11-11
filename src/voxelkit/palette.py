"""Shared limited palette: flat colors plus emissive entries with powered-off twins."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class PaletteEntry:
    hex: str
    emission: float = 0.0
    off_key: str | None = None


PALETTE: Mapping[str, PaletteEntry] = {
    # people
    "skin_tan": PaletteEntry("#c68e6a"),
    "skin_shadow": PaletteEntry("#9a6a4e"),
    "hair_black": PaletteEntry("#1c1a26"),
    "eye_dark": PaletteEntry("#0c0c12"),
    "jacket_dark": PaletteEntry("#2b2c3a"),
    "jacket_trim": PaletteEntry("#45475a"),
    "armor_grey": PaletteEntry("#5a6072"),
    "pants_dark": PaletteEntry("#222533"),
    "boot_black": PaletteEntry("#14141b"),
    "belt_brown": PaletteEntry("#4a3429"),
    "glove_black": PaletteEntry("#17171e"),
    "chrome": PaletteEntry("#98a2b3"),
    "chrome_dark": PaletteEntry("#4f5768"),
    "skin_pale": PaletteEntry("#d9b79c"),
    "skin_pale_shadow": PaletteEntry("#b08d74"),
    "skin_brown": PaletteEntry("#8a5a3c"),
    "skin_brown_shadow": PaletteEntry("#6b432b"),
    "hoodie_teal": PaletteEntry("#27484f"),
    "hoodie_dark": PaletteEntry("#182d33"),
    "pants_olive": PaletteEntry("#3a3f30"),
    "shoe_white": PaletteEntry("#b9bcc6"),
    "deck_grey": PaletteEntry("#454c5c"),
    "cable_black": PaletteEntry("#0e0e12"),
    "corp_navy": PaletteEntry("#1e2948"),
    "corp_plate": PaletteEntry("#3d4865"),
    "corp_white": PaletteEntry("#c9ced8"),
    "helmet_black": PaletteEntry("#15171f"),
    "shirt_orange": PaletteEntry("#c8622a"),
    "apron_cream": PaletteEntry("#c9b79a"),
    "apron_stain": PaletteEntry("#8f7a5c"),
    "cap_red": PaletteEntry("#a32c2c"),
    "pants_blue": PaletteEntry("#2e3d5a"),
    "shoe_brown": PaletteEntry("#3e2c23"),
    # furniture
    "wood_dark": PaletteEntry("#3d2a20"),
    "wood_top": PaletteEntry("#5e402e"),
    "steel": PaletteEntry("#6b7280"),
    "steel_dark": PaletteEntry("#3b414c"),
    "seat_red": PaletteEntry("#7a2430"),
    "rack_black": PaletteEntry("#181a22"),
    "rack_panel": PaletteEntry("#2a2f3b"),
    "bezel": PaletteEntry("#1a1c24"),
    "desk_top": PaletteEntry("#323744"),
    "key_grey": PaletteEntry("#525868"),
    "post_grey": PaletteEntry("#3a4350"),
    "tape_grey": PaletteEntry("#8a8f86"),
    "scrap_brown": PaletteEntry("#4d3a2e"),
    "pipe_steel": PaletteEntry("#5d6266"),
    "tech_white": PaletteEntry("#c4cad6"),
    "tech_grey": PaletteEntry("#565d6e"),
    "vend_body": PaletteEntry("#263544"),
    "vend_panel": PaletteEntry("#34475a"),
    "vend_base": PaletteEntry("#141920"),
    "vend_glass": PaletteEntry("#0b1218"),
    "vend_shelf": PaletteEntry("#414c5a"),
    "rust": PaletteEntry("#74401f"),
    "grime": PaletteEntry("#1c1f18"),
    "graffiti_pink": PaletteEntry("#c2418f"),
    # weapons
    "gun_slide": PaletteEntry("#343844"),
    "gun_frame": PaletteEntry("#1e2028"),
    "gun_grip": PaletteEntry("#2b2623"),
    "gun_dark": PaletteEntry("#111218"),
    "gun_metal": PaletteEntry("#687080"),
    "gun_bore": PaletteEntry("#050507"),
    # emissives
    "neon_cyan": PaletteEntry("#19e6ff", emission=6.0, off_key="neon_cyan_off"),
    "neon_cyan_off": PaletteEntry("#0c3a42"),
    "neon_magenta": PaletteEntry("#ff2bd0", emission=6.0, off_key="neon_magenta_off"),
    "neon_magenta_off": PaletteEntry("#451040"),
    "neon_yellow": PaletteEntry("#ffd21f", emission=4.0, off_key="neon_yellow_off"),
    "neon_yellow_off": PaletteEntry("#463a0c"),
    "led_green": PaletteEntry("#3dff7a", emission=4.0, off_key="led_green_off"),
    "led_green_off": PaletteEntry("#0f3a1e"),
    "led_amber": PaletteEntry("#ffa01f", emission=4.0, off_key="led_amber_off"),
    "led_amber_off": PaletteEntry("#3f2a0a"),
    "laser_red": PaletteEntry("#ff2030", emission=5.0, off_key="laser_red_off"),
    "laser_red_off": PaletteEntry("#40080c"),
}


def srgb_to_linear(channel: float) -> float:
    if channel <= 0.04045:
        return channel / 12.92
    return ((channel + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgb(hex_color: str) -> tuple[float, float, float]:
    if len(hex_color) != 7 or not hex_color.startswith("#"):
        raise ValueError(f"expected '#rrggbb', got {hex_color!r}")
    r, g, b = (int(hex_color[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b))


def validate_palette(palette: Mapping[str, PaletteEntry]) -> None:
    """Every emissive entry needs a non-emissive powered-off twin."""
    for key, entry in palette.items():
        hex_to_linear_rgb(entry.hex)
        if entry.emission <= 0:
            continue
        if entry.off_key is None or entry.off_key not in palette:
            raise ValueError(f"emissive entry {key!r} has no valid off_key")
        if palette[entry.off_key].emission > 0:
            raise ValueError(f"off_key of {key!r} must not be emissive")
