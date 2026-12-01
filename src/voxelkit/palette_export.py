"""Write a theme palette as JSON so engines can build one shared material per palette key.

The entries are a sorted list rather than a key-indexed object so Unity's JsonUtility can read it.
"""

import json
from collections.abc import Mapping
from pathlib import Path

from voxelkit.palette import PaletteEntry

PALETTE_FILE = "palette.json"


def palette_json(palette: Mapping[str, PaletteEntry]) -> dict[str, list[dict[str, object]]]:
    entries = [
        {"key": key, "hex": entry.hex, "emission": float(entry.emission), "off_key": entry.off_key}
        for key, entry in sorted(palette.items())
    ]
    return {"entries": entries}


def write_palette_json(path: Path, palette: Mapping[str, PaletteEntry]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(palette_json(palette), indent=2) + "\n", encoding="utf-8")
