"""Voxel Retro-Futuristic palette: warm painted hulls, rust, hazard paint and green CRT glow.

Ramped keys are authored as a base key and mottled into ``<base>_0..n`` (dark to light)
by the shade-noise pass; the base entry is the mid shade so unshaded previews still read.
Ramps stay within ~22 levels per channel so mottling reads as paint variation, not grime.
"""

from collections.abc import Mapping

from voxelkit.palette import PaletteEntry

_RAMPS: dict[str, tuple[str, ...]] = {
    # walls: warm light grey with a tan cast (ref_library.jpg wall top #89867d, faces #635144..#806b5c)
    "hull": ("#6c6459", "#736b60", "#7a7267", "#81796e"),
    # floor plates: olive grey, a touch darker than the walls (ref_library.jpg #7e817a, ref_scene.jpg #484940)
    "deck": ("#5e5d55", "#65645b", "#6c6b62", "#737268"),
    "hull_dark": ("#363431", "#3e3b37", "#45413c", "#4c4842"),
    "rust": ("#763f24", "#7e4428", "#85482a", "#8c4e2e"),
    "rust_dark": ("#452618", "#4c2a1b", "#542f1d", "#5b3420"),
    "grate": ("#2f2924", "#362e28", "#3e332b", "#45392f"),
    "crate_wood": ("#825430", "#8a5a34", "#916039", "#98663d"),
    "suit_orange": ("#b45221", "#bd5624", "#c45c26", "#ca612a"),
    "suit_yellow": ("#c29825", "#cba029", "#d2a72d", "#d8ae34"),
    "suit_white": ("#b4b1a8", "#bcb9b0", "#c4c1b8", "#cac7be"),
    "hazard_yellow": ("#c99a1e", "#dcae2a"),
    # Space Corporation Office palette (70s/80s retro-futuristic corporate interior)
    "corp_cream": ("#dad3c3", "#e0d9ca", "#e6e0d2", "#ece6d9"),
    "corp_teal": ("#20565e", "#255d66", "#2b646d", "#306b74"),
    "corp_orange": ("#c65023", "#cd5628", "#d45c2d", "#db6232"),
    "corp_mustard": ("#c09020", "#c79625", "#ce9c2a", "#d5a22f"),
    "corp_avocado": ("#4e7839", "#55803f", "#5b8745", "#628e4b"),
    "corp_walnut": ("#5a3925", "#613f29", "#69452e", "#704b33"),
    "foliage_green": ("#306132", "#356837", "#3b6f3d", "#407642"),
    # Derelict act: rust-brown hull and decking (derelict_ship.jpg), overgrowth and the alien infestation
    "dhull": ("#5e4434", "#654938", "#6c4e3c", "#735340"),
    "ddeck": ("#56331f", "#5d3822", "#643d26", "#6b4229"),
    "growth": ("#3b5b2c", "#416231", "#476936", "#4d703b"),
    "alien_green": ("#2f6b4a", "#357352", "#3b7a58", "#418160"),
    "alien_bone": ("#8a6a3c", "#917040", "#987644", "#9f7c48"),
    "hazard_faded": ("#9a7a2a", "#a98a35"),
}

_FLAT: dict[str, str] = {
    "hazard_black": "#1d1b19",
    "rubber": "#1a1918",
    "cable_black": "#121212",
    "cable_red": "#8a1f1a",
    "cable_yellow": "#b89422",
    "suit_dark": "#2a2a2c",
    "suit_teal": "#2f5c5a",
    "glass_dark": "#141c1a",
    "bezel": "#24231f",
    "subfloor": "#0c0c0d",
    "medical_red": "#b0221c",
    "skin_light": "#d2a383",
    "skin_mid": "#a8724f",
    "skin_dark": "#6e4830",
    "hair_dark": "#231d19",
    "steel": "#8c8f91",
    "steel_dark": "#4c4f52",
    "corp_chrome": "#bcc2c7",
    "alien_dark": "#1a2420",
}

# (key, hex, emission, off hex)
_EMISSIVE: tuple[tuple[str, str, float, str], ...] = (
    ("crt_green", "#5cff7a", 3.0, "#16301b"),
    ("crt_green_dim", "#1f7a33", 1.0, "#0f1f12"),
    ("led_red", "#ff3b2f", 4.0, "#3a1210"),
    ("led_amber", "#ffab2e", 4.0, "#3a2810"),
    ("led_green", "#45ff5c", 4.0, "#123a17"),
    ("led_cyan", "#3cf2ff", 4.0, "#10333a"),
    ("led_magenta", "#ff3fd0", 4.0, "#3a1030"),
    ("led_blue", "#3f7bff", 4.0, "#101d3a"),
    ("dome_cyan", "#8ef4ff", 1.2, "#3a5559"),
    ("dome_amber", "#ffc46b", 1.2, "#594a36"),
    ("dome_green", "#9cffb0", 1.2, "#3c5942"),
    ("eye_red", "#ff2a1a", 5.0, "#2a0a08"),
    ("eye_yellow", "#ffe03a", 5.0, "#2e280c"),
    ("eye_green", "#5cff8a", 5.0, "#0e2a14"),
    ("plasma_orange", "#ff7a1f", 5.0, "#3d220e"),
    ("toxin_green", "#a6ff2e", 2.0, "#2c4210"),
    ("sac_yellow", "#e8d84a", 3.0, "#3a350f"),
    ("eye_white", "#f2f6ff", 5.0, "#2a2c33"),
    ("spark_white", "#f4f8ff", 6.0, "#2e3033"),
    ("mite_glow", "#b6ff5a", 3.0, "#283a12"),
)


def _build() -> tuple[dict[str, PaletteEntry], dict[str, tuple[str, ...]]]:
    palette: dict[str, PaletteEntry] = {}
    ramps: dict[str, tuple[str, ...]] = {}
    for base, hexes in _RAMPS.items():
        shades = tuple(f"{base}_{i}" for i in range(len(hexes)))
        for shade, hex_value in zip(shades, hexes):
            palette[shade] = PaletteEntry(hex_value)
        palette[base] = PaletteEntry(hexes[len(hexes) // 2])
        ramps[base] = shades
    for key, hex_value in _FLAT.items():
        palette[key] = PaletteEntry(hex_value)
    for key, hex_value, emission, off_hex in _EMISSIVE:
        palette[f"{key}_off"] = PaletteEntry(off_hex)
        palette[key] = PaletteEntry(hex_value, emission=emission, off_key=f"{key}_off")
    return palette, ramps


_PALETTE, _SHADE_RAMPS = _build()
PALETTE: Mapping[str, PaletteEntry] = _PALETTE
SHADE_RAMPS: Mapping[str, tuple[str, ...]] = _SHADE_RAMPS
