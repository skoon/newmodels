"""Tests for the per-voxel shade-noise pass and its hd_variants hook."""

from collections.abc import Mapping

import pytest

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.palette import PaletteEntry
from voxelkit.shade import apply_shade_noise, validate_shade_ramps

RAMPS: Mapping[str, tuple[str, ...]] = {"hull": ("hull_0", "hull_1", "hull_2", "hull_3")}

TEST_PALETTE: Mapping[str, PaletteEntry] = {
    "hull": PaletteEntry("#707070"),
    "hull_0": PaletteEntry("#505050"),
    "hull_1": PaletteEntry("#606060"),
    "hull_2": PaletteEntry("#707070"),
    "hull_3": PaletteEntry("#808080"),
    "rust": PaletteEntry("#8a4a20"),
    "led_red": PaletteEntry("#ff2020", emission=4.0, off_key="led_red_off"),
    "led_red_off": PaletteEntry("#401010"),
}


def _cube(size: int, key: str = "hull") -> VoxelGrid:
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (size - 1, size - 1, size - 1), key)
    return grid


def test_noise_is_deterministic() -> None:
    a = apply_shade_noise(_cube(8), RAMPS, seed=7)
    b = apply_shade_noise(_cube(8), RAMPS, seed=7)
    assert sorted(a.items()) == sorted(b.items())


def test_noise_depends_only_on_position() -> None:
    small = VoxelGrid({(3, 4, 5): "hull"})
    big = _cube(10)
    assert apply_shade_noise(small, RAMPS, seed=11).get((3, 4, 5)) == apply_shade_noise(
        big, RAMPS, seed=11
    ).get((3, 4, 5))


def test_non_ramp_keys_untouched() -> None:
    grid = _cube(4)
    grid.set((0, 0, 0), "led_red")
    grid.set((1, 0, 0), "rust")
    out = apply_shade_noise(grid, RAMPS, seed=3)
    assert out.get((0, 0, 0)) == "led_red"
    assert out.get((1, 0, 0)) == "rust"


def test_ramp_keys_map_into_own_ramp() -> None:
    out = apply_shade_noise(_cube(6), RAMPS, seed=5)
    assert out.keys_used() <= set(RAMPS["hull"])
    assert len(out) == 6**3


def test_all_shades_used_with_blotch_1() -> None:
    out = apply_shade_noise(_cube(10), RAMPS, seed=1, blotch_size=1)
    assert out.keys_used() == set(RAMPS["hull"])


def _equal_neighbour_fraction(grid: VoxelGrid, width: int) -> float:
    same = total = 0
    for y in range(width):
        for x in range(width - 1):
            total += 1
            same += grid.get((x, y, 0)) == grid.get((x + 1, y, 0))
    return same / total


def test_blotches_cluster() -> None:
    slab = VoxelGrid()
    slab.fill_box((0, 0, 0), (31, 31, 0), "hull")
    fine = apply_shade_noise(slab, RAMPS, seed=9, blotch_size=1)
    coarse = apply_shade_noise(slab, RAMPS, seed=9, blotch_size=4)
    assert _equal_neighbour_fraction(coarse, 32) > _equal_neighbour_fraction(fine, 32)


def test_blotch_size_must_be_positive() -> None:
    with pytest.raises(ValueError, match="blotch_size"):
        apply_shade_noise(_cube(2), RAMPS, seed=1, blotch_size=0)


def test_validate_rejects_missing_shade_key() -> None:
    palette = {k: v for k, v in TEST_PALETTE.items() if k != "hull_2"}
    with pytest.raises(ValueError, match="hull_2"):
        validate_shade_ramps(RAMPS, palette)


def test_validate_rejects_emissive_shade() -> None:
    with pytest.raises(ValueError, match="led_red"):
        validate_shade_ramps({"hull": ("hull_0", "led_red")}, TEST_PALETTE)


def test_validate_rejects_empty_ramp() -> None:
    with pytest.raises(ValueError, match="hull"):
        validate_shade_ramps({"hull": ()}, TEST_PALETTE)


def test_validate_accepts_good_ramps() -> None:
    validate_shade_ramps(RAMPS, TEST_PALETTE)


def _powered_grid() -> VoxelGrid:
    grid = _cube(6)
    grid.set((0, 0, 5), "led_red")
    return grid


_RULES = hd_wear_rules({"hull": ("rust",)}, stain_count=4)


def test_hd_variants_power_variants_false_returns_clean_and_worn() -> None:
    specs = hd_variants(
        "x", "props", _powered_grid(), _RULES, palette=TEST_PALETTE, power_variants=False
    )
    assert [s.name for s in specs] == ["x_clean", "x_worn"]


def test_hd_variants_applies_shade_ramps_to_clean_and_worn() -> None:
    specs = hd_variants(
        "x", "props", _powered_grid(), _RULES, palette=TEST_PALETTE, shade_ramps=RAMPS
    )
    assert [s.name for s in specs] == ["x_clean_on", "x_clean_off", "x_worn_on", "x_worn_off"]
    for spec in specs:
        assert "hull" not in spec.parts[0].grid.keys_used(), spec.name


def test_hd_variants_shade_ramps_apply_to_multi_part() -> None:
    a = _cube(4)
    b = VoxelGrid()
    b.fill_box((0, 0, 4), (3, 3, 7), "hull")
    specs = hd_variants(
        "m",
        "props",
        {"a": a, "b": b},
        _RULES,
        palette=TEST_PALETTE,
        shade_ramps=RAMPS,
    )
    for spec in specs:
        for part in spec.parts:
            assert "hull" not in part.grid.keys_used(), (spec.name, part.name)


def test_hd_variants_defaults_unchanged() -> None:
    specs = hd_variants("x", "props", _powered_grid(), _RULES, palette=TEST_PALETTE)
    assert "hull" in specs[0].parts[0].grid.keys_used()


def test_contrast_narrows_to_middle_shades() -> None:
    out = apply_shade_noise(_cube(10), RAMPS, seed=1, blotch_size=1, contrast=0.4)
    assert out.keys_used() == {"hull_1", "hull_2"}


def test_contrast_one_matches_default() -> None:
    a = apply_shade_noise(_cube(8), RAMPS, seed=4)
    b = apply_shade_noise(_cube(8), RAMPS, seed=4, contrast=1.0)
    assert sorted(a.items()) == sorted(b.items())


@pytest.mark.parametrize("contrast", [0.0, -0.5, 1.5])
def test_contrast_must_be_in_range(contrast: float) -> None:
    with pytest.raises(ValueError, match="contrast"):
        apply_shade_noise(_cube(2), RAMPS, seed=1, contrast=contrast)


_MIDDLE = {"hull_1", "hull_2"}


def test_hd_variants_clean_shade_contrast_only_affects_clean() -> None:
    specs = hd_variants(
        "x",
        "props",
        _cube(10),
        _RULES,
        palette=TEST_PALETTE,
        shade_ramps=RAMPS,
        clean_shade_contrast=0.4,
    )
    clean, worn = (s.parts[0].grid.keys_used() for s in specs)
    assert clean & set(RAMPS["hull"]) <= _MIDDLE
    assert worn & {"hull_0", "hull_3"}


def test_hd_variants_clean_shade_contrast_multi_part() -> None:
    b = VoxelGrid()
    b.fill_box((0, 0, 10), (9, 9, 19), "hull")
    specs = hd_variants(
        "m",
        "props",
        {"a": _cube(10), "b": b},
        _RULES,
        palette=TEST_PALETTE,
        shade_ramps=RAMPS,
        clean_shade_contrast=0.4,
    )
    clean_keys = set().union(*(p.grid.keys_used() for p in specs[0].parts))
    worn_keys = set().union(*(p.grid.keys_used() for p in specs[1].parts))
    assert clean_keys & set(RAMPS["hull"]) <= _MIDDLE
    assert worn_keys & {"hull_0", "hull_3"}
