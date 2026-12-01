import json

from themes.retro.palette import PALETTE as RETRO_PALETTE
from voxelkit.palette import PaletteEntry
from voxelkit.palette_export import palette_json, write_palette_json


def test_palette_json_round_trips_every_key() -> None:
    entries = palette_json(RETRO_PALETTE)["entries"]
    assert [e["key"] for e in entries] == sorted(RETRO_PALETTE)
    assert all(e["hex"] == RETRO_PALETTE[e["key"]].hex for e in entries)


def test_palette_json_keeps_emission_and_off_key() -> None:
    palette = {
        "lamp": PaletteEntry("#ffcc00", emission=3.5, off_key="lamp_off"),
        "lamp_off": PaletteEntry("#332200"),
    }
    assert palette_json(palette) == {
        "entries": [
            {"key": "lamp", "hex": "#ffcc00", "emission": 3.5, "off_key": "lamp_off"},
            {"key": "lamp_off", "hex": "#332200", "emission": 0.0, "off_key": None},
        ]
    }


def test_write_palette_json_writes_sorted_json(tmp_path) -> None:
    path = tmp_path / "retro" / "palette.json"
    write_palette_json(path, {"b": PaletteEntry("#000000"), "a": PaletteEntry("#ffffff")})
    entries = json.loads(path.read_text(encoding="utf-8"))["entries"]
    assert [e["key"] for e in entries] == ["a", "b"]
