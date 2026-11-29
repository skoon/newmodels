"""Tests for per-model Unity manifests and their AssetInfo metadata."""

import pytest

from voxelkit.manifest import AssetInfo, LightSpec


def test_asset_info_defaults() -> None:
    info = AssetInfo("crate_small", "shared", "props")
    assert info.mount == "floor"
    assert info.connects == ()
    assert info.lights == ()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("act", "moon"),
        ("rig", "hexapod"),
        ("connects", ("+Z",)),
        ("mount", "ceiling"),
        ("category", "vehicles"),
    ],
)
def test_asset_info_rejects_bad_values(field: str, value: object) -> None:
    kwargs = {"id": "x", "act": "station", "category": "props", field: value}
    with pytest.raises(ValueError, match=field):
        AssetInfo(**kwargs)


def test_light_spec_is_frozen() -> None:
    light = LightSpec("light_screen", "#33ff66", 1.5, 3.0)
    with pytest.raises(AttributeError):
        light.intensity = 2.0  # type: ignore[misc]


# --- manifests -----------------------------------------------------------------

import json  # noqa: E402
from pathlib import Path  # noqa: E402

from voxelkit.grid import VoxelGrid  # noqa: E402
from voxelkit.manifest import (  # noqa: E402
    HUMANOID_PARTS,
    build_manifest,
    manifest_path,
    variant_suffix,
    write_manifest,
)
from voxelkit.model import Marker, ModelSpec, Part  # noqa: E402
from voxelkit.palette import PaletteEntry  # noqa: E402

VOXEL = 0.0275
PAL = {
    "hull": PaletteEntry("#777777"),
    "led_red": PaletteEntry("#ff0000", emission=4.0, off_key="led_off"),
    "crt_green": PaletteEntry("#00ff00", emission=3.0, off_key="led_off"),
    "led_off": PaletteEntry("#220000"),
}
EXPECTED_KEYS = {
    "manifest_version", "id", "base_id", "variant", "theme", "act", "category", "rig",
    "footprint_cells", "connects", "mount", "forward_axis", "up_axis", "voxel_size_m",
    "bounds_m", "parts", "markers", "lights", "emissive_keys", "files",
}


def _box(lo: tuple[int, int, int], hi: tuple[int, int, int], key: str = "hull") -> VoxelGrid:
    grid = VoxelGrid()
    grid.fill_box(lo, hi, key)
    return grid


def _spec(
    name: str = "crate_small_worn_on",
    grid: VoxelGrid | None = None,
    markers: tuple[Marker, ...] = (),
) -> ModelSpec:
    grid = grid if grid is not None else _box((-4, -4, 0), (3, 3, 7))
    return ModelSpec(name, "props", (Part(name, grid),), markers=markers, voxel_size=VOXEL)


def _info(**kw: object) -> AssetInfo:
    base = {"id": "crate_small", "act": "shared", "category": "props", "footprint_cells": (1, 1)}
    base.update(kw)
    return AssetInfo(**base)  # type: ignore[arg-type]


def test_manifest_keys_exact() -> None:
    data = build_manifest(_spec(), _info(), PAL, theme="retro")
    assert set(data) == EXPECTED_KEYS
    assert data["manifest_version"] == 1
    assert data["forward_axis"] == "-Y"
    assert data["up_axis"] == "Z"
    assert data["variant"] == "worn_on"
    assert data["base_id"] == "crate_small"
    assert data["files"] == {"fbx": "crate_small_worn_on.fbx", "glb": "crate_small_worn_on.glb"}


def test_variant_suffix() -> None:
    assert variant_suffix("crate_small_worn_on", "crate_small") == "worn_on"
    assert variant_suffix("crate_small", "crate_small") == ""
    with pytest.raises(ValueError, match="crate_large"):
        variant_suffix("crate_large_clean", "crate_small")


def test_positions_in_metres() -> None:
    spec = _spec(markers=(Marker("m", (10.0, 0.0, 0.0)),))
    data = build_manifest(spec, _info(), PAL, theme="retro")
    assert data["markers"] == [{"name": "m", "parent": None, "position_m": [0.275, 0.0, 0.0]}]


def test_bounds_in_metres() -> None:
    data = build_manifest(_spec(), _info(), PAL, theme="retro")
    assert data["bounds_m"] == {"min": [-0.11, -0.11, 0.0], "max": [0.11, 0.11, 0.22]}


def test_light_marker_must_exist() -> None:
    info = _info(lights=(LightSpec("light_top", "#33ff66", 1.5, 3.0),))
    with pytest.raises(ValueError, match="light_top"):
        build_manifest(_spec(), info, PAL, theme="retro")


def test_lights_serialised() -> None:
    info = _info(lights=(LightSpec("light_top", "#33ff66", 1.5, 3.0),))
    spec = _spec(markers=(Marker("light_top", (0.0, 0.0, 8.0)),))
    data = build_manifest(spec, info, PAL, theme="retro")
    assert data["lights"] == [
        {"marker": "light_top", "color": "#33ff66", "intensity": 1.5, "range_m": 3.0}
    ]


def test_humanoid_requires_all_parts() -> None:
    info = _info(id="soldier", category="characters", rig="humanoid")
    spec = ModelSpec(
        "soldier_clean",
        "characters",
        (Part("pelvis", _box((0, 0, 0), (1, 1, 1))), Part("torso", _box((0, 0, 2), (1, 1, 3)))),
        voxel_size=VOXEL,
    )
    with pytest.raises(ValueError, match="head"):
        build_manifest(spec, info, PAL, theme="retro")


def test_humanoid_parts_list() -> None:
    assert len(HUMANOID_PARTS) == 11
    assert {"pelvis", "torso", "head", "shin_l", "shin_r"} <= set(HUMANOID_PARTS)


def test_footprint_exceeded_raises() -> None:
    wide = _box((-35, -4, 0), (34, 3, 7))
    with pytest.raises(ValueError, match="footprint"):
        build_manifest(_spec(grid=wide), _info(), PAL, theme="retro")


def test_footprint_none_skips_check() -> None:
    wide = _box((-35, -4, 0), (34, 3, 7))
    data = build_manifest(_spec(grid=wide), _info(footprint_cells=None), PAL, theme="retro")
    assert data["footprint_cells"] is None


def test_emissive_keys_sorted() -> None:
    grid = _box((-4, -4, 0), (3, 3, 7))
    grid.set((0, 0, 8), "led_red")
    grid.set((1, 0, 8), "crt_green")
    data = build_manifest(_spec(grid=grid), _info(), PAL, theme="retro")
    assert data["emissive_keys"] == ["crt_green", "led_red"]


def test_category_mismatch_raises() -> None:
    with pytest.raises(ValueError, match="category"):
        build_manifest(_spec(), _info(category="items"), PAL, theme="retro")


def test_write_manifest_roundtrip(tmp_path: Path) -> None:
    data = build_manifest(_spec(), _info(), PAL, theme="retro")
    path = tmp_path / "a" / "x.manifest.json"
    write_manifest(path, data)
    text = path.read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert json.loads(text) == data


def test_build_hd_writes_manifest_path(tmp_path: Path) -> None:
    assert manifest_path(tmp_path, _spec()) == tmp_path / "props" / "crate_small_worn_on.manifest.json"


def test_asset_info_accepts_multileg_rig() -> None:
    assert AssetInfo("spider", "station", "enemies", rig="multileg").rig == "multileg"


def test_asset_info_accepts_readout_rig() -> None:
    assert AssetInfo("sensor", "station", "props", rig="readout").rig == "readout"
