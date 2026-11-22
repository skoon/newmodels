import pytest

from voxelkit.grid import VoxelGrid
from voxelkit.palette import (
    PALETTE,
    PaletteEntry,
    hex_to_linear_rgb,
    validate_palette,
)
from voxelkit.variants import WearRules, apply_wear, power_off

TEST_PALETTE = {
    "body": PaletteEntry("#202020"),
    "stain": PaletteEntry("#402010"),
    "lamp": PaletteEntry("#00ffff", emission=5.0, off_key="lamp_off"),
    "lamp_off": PaletteEntry("#003333"),
}


def _lit_box() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (7, 7, 7), "body")
    g.recolor_box((0, 0, 0), (7, 0, 7), "lamp")
    return g


def _rules(**overrides: float) -> WearRules:
    values = {"stain_count": 5, "chip_chance": 0.2, "dead_chance": 0.3} | overrides
    return WearRules(stain_map={"body": ("stain",)}, **values)


def test_project_palette_is_valid() -> None:
    validate_palette(PALETTE)


def test_validate_rejects_emissive_without_off_twin() -> None:
    with pytest.raises(ValueError):
        validate_palette({"lamp": PaletteEntry("#ffffff", emission=1.0)})


def test_validate_rejects_emissive_off_twin() -> None:
    palette = {
        "a": PaletteEntry("#ffffff", emission=1.0, off_key="b"),
        "b": PaletteEntry("#ffffff", emission=1.0, off_key="a"),
    }
    with pytest.raises(ValueError):
        validate_palette(palette)


def test_hex_to_linear_rgb() -> None:
    assert hex_to_linear_rgb("#000000") == (0.0, 0.0, 0.0)
    assert hex_to_linear_rgb("#ffffff") == pytest.approx((1.0, 1.0, 1.0))
    assert hex_to_linear_rgb("#808080")[0] == pytest.approx(0.2158, abs=1e-3)
    with pytest.raises(ValueError):
        hex_to_linear_rgb("808080")


def test_power_off_replaces_every_emissive_voxel() -> None:
    grid = _lit_box()
    off = power_off(grid, TEST_PALETTE)
    assert "lamp" not in off.keys_used()
    assert "lamp_off" in off.keys_used()
    assert len(off) == len(grid)
    assert "lamp" in grid.keys_used()


def test_wear_is_deterministic_per_seed() -> None:
    first = apply_wear(_lit_box(), _rules(), TEST_PALETTE, seed=1)
    second = apply_wear(_lit_box(), _rules(), TEST_PALETTE, seed=1)
    other = apply_wear(_lit_box(), _rules(), TEST_PALETTE, seed=2)
    assert dict(first.items()) == dict(second.items())
    assert dict(first.items()) != dict(other.items())


def test_wear_stains_chips_and_kills_lamps_without_mutating_input() -> None:
    grid = _lit_box()
    worn = apply_wear(grid, _rules(), TEST_PALETTE, seed=3)
    assert "stain" in worn.keys_used()
    assert "lamp_off" in worn.keys_used()
    assert len(worn) < len(grid)
    assert grid.keys_used() == {"body", "lamp"}
    assert len(grid) == 512


def test_wear_never_chips_emissive_voxels() -> None:
    grid = _lit_box()
    worn = apply_wear(grid, _rules(chip_chance=1.0), TEST_PALETTE, seed=4)
    lamp_positions = [pos for pos, key in grid.items() if key == "lamp"]
    assert all(pos in worn for pos in lamp_positions)


def test_chip_keys_restrict_which_voxels_are_chipped() -> None:
    grid = _lit_box()
    grid.fill_box((0, 0, 8), (7, 7, 8), "stain")
    rules = WearRules(
        stain_map={"body": ("stain",), "stain": ("body",)},
        stain_count=0,
        chip_chance=1.0,
        dead_chance=0.0,
        chip_keys=frozenset({"stain"}),
    )
    worn = apply_wear(grid, rules, TEST_PALETTE, seed=1)
    body_positions = [pos for pos, key in grid.items() if key == "body"]
    assert all(pos in worn for pos in body_positions)
    assert len(worn) < len(grid)


def test_wear_with_no_matching_voxels_raises() -> None:
    grid = VoxelGrid()
    grid.set((0, 0, 0), "lamp")
    with pytest.raises(ValueError):
        apply_wear(grid, _rules(), TEST_PALETTE, seed=1)


def test_wear_supports_custom_stain_radius() -> None:
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (15, 15, 1), "body")
    small = apply_wear(
        grid,
        WearRules(
            stain_map={"body": ("stain",)},
            stain_count=2,
            chip_chance=0.0,
            dead_chance=0.0,
            stain_radius=(1, 1),
        ),
        TEST_PALETTE,
        seed=7,
    )
    large = apply_wear(
        grid,
        WearRules(
            stain_map={"body": ("stain",)},
            stain_count=2,
            chip_chance=0.0,
            dead_chance=0.0,
            stain_radius=(4, 4),
        ),
        TEST_PALETTE,
        seed=7,
    )
    small_stains = sum(1 for _, k in small.items() if k == "stain")
    large_stains = sum(1 for _, k in large.items() if k == "stain")
    assert 0 < small_stains < large_stains


def test_wear_rejects_invalid_stain_radius() -> None:
    with pytest.raises(ValueError):
        apply_wear(
            _lit_box(),
            WearRules(
                stain_map={"body": ("stain",)},
                stain_count=1,
                chip_chance=0.0,
                dead_chance=0.0,
                stain_radius=(3, 1),
            ),
            TEST_PALETTE,
            seed=1,
        )
