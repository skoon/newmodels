"""Fantasy theme palette: rustic woods, forged metals, earthy leathers, and magical emissives."""

from collections.abc import Mapping
from voxelkit.palette import PaletteEntry, validate_palette

PALETTE: Mapping[str, PaletteEntry] = {
    # Skin & Hair
    "skin_fair": PaletteEntry("#d9b29c"),
    "skin_fair_shadow": PaletteEntry("#b28a76"),
    "skin_ruddy": PaletteEntry("#b87958"),
    "skin_elf": PaletteEntry("#e8d6c8"),
    "hair_grey": PaletteEntry("#7d7f87"),
    "hair_brown": PaletteEntry("#3b261a"),
    "hair_blonde": PaletteEntry("#b89947"),
    "hair_black": PaletteEntry("#1c1b21"),
    "eye_dark": PaletteEntry("#0e0d12"),
    # Woods & Timber
    "oak_brown": PaletteEntry("#4a3319"),
    "wood_dark": PaletteEntry("#2e1d13"),
    "timber_light": PaletteEntry("#755234"),
    "parchment": PaletteEntry("#d1c29b"),
    # Metals
    "forged_iron": PaletteEntry("#3d4043"),
    "aged_iron": PaletteEntry("#26282b"),
    "steel_blade": PaletteEntry("#868e96"),
    "aged_brass": PaletteEntry("#b58e38"),
    "gold_coin": PaletteEntry("#d4af37"),
    "silver": PaletteEntry("#c8cfd6"),
    # Leather & Cloth
    "leather_brown": PaletteEntry("#5c3a21"),
    "leather_dark": PaletteEntry("#332014"),
    "cloth_linen": PaletteEntry("#c7bda9"),
    "cloth_dark": PaletteEntry("#22232b"),
    "royal_blue": PaletteEntry("#1c3d73"),
    "arcane_purple": PaletteEntry("#4b245c"),
    "forest_green": PaletteEntry("#244a2b"),
    "hood_crimson": PaletteEntry("#6b1e24"),
    # Stone & Terrain
    "dungeon_stone": PaletteEntry("#525254"),
    "stone_dark": PaletteEntry("#333336"),
    "moss": PaletteEntry("#3b522b"),
    # Wear & Stains
    "rust": PaletteEntry("#74401f"),
    "blood_dried": PaletteEntry("#3d0f0f"),
    "dirt": PaletteEntry("#2b2016"),
    "moss_stain": PaletteEntry("#3d5926"),
    # Emissives (Torches & Magical Runes)
    "torch_fire": PaletteEntry("#ff8819", emission=5.0, off_key="torch_charred"),
    "torch_charred": PaletteEntry("#261912"),
    "potion_green": PaletteEntry("#28e050", emission=4.0, off_key="potion_green_off"),
    "potion_green_off": PaletteEntry("#0b3d17"),
    "potion_red": PaletteEntry("#e62e2e", emission=4.0, off_key="potion_red_off"),
    "potion_red_off": PaletteEntry("#3d0b0b"),
    "rune_glow_cyan": PaletteEntry("#2ee6d0", emission=5.0, off_key="rune_cyan_off"),
    "rune_cyan_off": PaletteEntry("#0a3631"),
    "arcane_glow": PaletteEntry("#c438ff", emission=5.0, off_key="arcane_off"),
    "arcane_off": PaletteEntry("#2e0d3d"),
    # Monster Skins, Bone & Chitin
    "orc_skin": PaletteEntry("#4d6e35"),
    "orc_skin_shadow": PaletteEntry("#354f24"),
    "goblin_skin": PaletteEntry("#658c38"),
    "bone": PaletteEntry("#dfd5be"),
    "bone_shadow": PaletteEntry("#aba088"),
    "chitin_dark": PaletteEntry("#191722"),
}

validate_palette(PALETTE)
