"""Tests for the High Fantasy theme packet: invariants, skeletons, footprints, and scales."""

from types import ModuleType

import pytest

from themes.fantasy.models import registry
from themes.fantasy.palette import PALETTE
from themes.fantasy.templates.base_character import SKELETON
from voxelkit.config import (
    GRID_CELL_VOXELS,
    PERSON_HEIGHT_VOXELS,
    VOXEL_SIZE_M,
    WEAPON_DETAIL_FACTOR,
)
from voxelkit.grid import NEIGHBOR_OFFSETS, VoxelGrid, merge_grids
from voxelkit.model import ModelSpec, validate_spec
from voxelkit.palette import validate_palette

ALL_FANTASY_SPECS = registry.all_specs()


def _module_id(module: ModuleType) -> str:
    return module.__name__.rsplit(".", 1)[-1]


def _emissive_keys(grid: VoxelGrid) -> set[str]:
    return {key for key in grid.keys_used() if PALETTE[key].emission > 0}


def _is_connected(grid: VoxelGrid) -> bool:
    start = next(iter(grid.items()))[0]
    seen, stack = {start}, [start]
    while stack:
        x, y, z = stack.pop()
        for dx, dy, dz in NEIGHBOR_OFFSETS:
            nxt = (x + dx, y + dy, z + dz)
            if nxt in grid and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return len(seen) == len(grid)


def test_fantasy_palette_is_valid() -> None:
    validate_palette(PALETTE)


@pytest.mark.parametrize("spec", ALL_FANTASY_SPECS, ids=lambda spec: spec.name)
def test_spec_is_valid_and_uses_fantasy_palette_keys(spec: ModelSpec) -> None:
    validate_spec(spec)
    for part in spec.parts:
        assert len(part.grid) > 0
        assert part.grid.keys_used() <= PALETTE.keys()


def test_fantasy_spec_names_are_unique() -> None:
    names = [spec.name for spec in ALL_FANTASY_SPECS]
    assert len(set(names)) == len(names)


@pytest.mark.parametrize("module", registry.PEOPLE, ids=_module_id)
class TestFantasyPeople:
    def test_builds_one_person_on_the_shared_skeleton(self, module: ModuleType) -> None:
        (spec,) = module.build()
        assert spec.category == "people"
        assert {part.name for part in spec.parts} == SKELETON.keys()
        for part in spec.parts:
            pivot, parent = SKELETON[part.name]
            assert part.pivot == pivot
            assert part.parent == parent

    def test_stands_on_floor_at_person_height(self, module: ModuleType) -> None:
        body = merge_grids([part.grid for part in module.build()[0].parts])
        lo, hi = body.bounds()
        assert lo[2] == 0
        assert hi[2] - lo[2] + 1 == PERSON_HEIGHT_VOXELS

    def test_is_centered_left_to_right(self, module: ModuleType) -> None:
        body = merge_grids([part.grid for part in module.build()[0].parts])
        lo, hi = body.bounds()
        assert abs(lo[0] + hi[0]) <= 1

    def test_body_parts_never_overlap(self, module: ModuleType) -> None:
        spec = module.build()[0]
        seen: set[tuple[int, int, int]] = set()
        for part in spec.parts:
            coords = set(pos for pos, _ in part.grid.items())
            assert not coords & seen
            seen |= coords

    def test_emissive_glow_is_subtle(self, module: ModuleType) -> None:
        body = merge_grids([part.grid for part in module.build()[0].parts])
        emissive_count = sum(1 for _, k in body.items() if PALETTE[k].emission > 0)
        assert emissive_count / len(body) < 0.05


@pytest.mark.parametrize("module", registry.FURNITURE, ids=_module_id)
class TestFantasyFurniture:
    def test_variants_match_power_state(self, module: ModuleType) -> None:
        specs = module.build()
        base = _module_id(module)
        names = {spec.name for spec in specs}
        if _emissive_keys(specs[0].parts[0].grid):
            assert names == {f"{base}_{s}" for s in ("clean_on", "clean_off", "worn_on", "worn_off")}
        else:
            assert names == {f"{base}_clean", f"{base}_worn"}

    def test_fits_its_footprint_on_the_floor(self, module: ModuleType) -> None:
        half_x = module.FOOTPRINT_CELLS[0] * GRID_CELL_VOXELS // 2
        half_y = module.FOOTPRINT_CELLS[1] * GRID_CELL_VOXELS // 2
        for spec in module.build():
            lo, hi = spec.parts[0].grid.bounds()
            assert lo[2] == 0
            assert -half_x <= lo[0] and hi[0] < half_x
            assert -half_y <= lo[1] and hi[1] < half_y

    def test_off_variants_do_not_glow_and_on_variants_do(self, module: ModuleType) -> None:
        for spec in module.build():
            glow = _emissive_keys(spec.parts[0].grid)
            assert (not glow) if spec.name.endswith("_off") else bool(glow or not spec.name.endswith("_on"))

    def test_worn_variant_differs_from_clean(self, module: ModuleType) -> None:
        specs = {spec.name: spec.parts[0].grid for spec in module.build()}
        clean = next(grid for name, grid in specs.items() if "_clean" in name)
        worn = next(grid for name, grid in specs.items() if "_worn" in name)
        assert dict(clean.items()) != dict(worn.items())


@pytest.mark.parametrize("module", registry.WEAPONS, ids=_module_id)
class TestFantasyWeapons:
    def test_builds_held_and_detail_versions(self, module: ModuleType) -> None:
        held, detail = module.build()
        assert held.name == _module_id(module)
        assert detail.name == f"{held.name}_detail"
        assert held.voxel_size == VOXEL_SIZE_M
        assert detail.voxel_size == pytest.approx(VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR)

    def test_both_scales_have_same_real_length(self, module: ModuleType) -> None:
        held, detail = module.build()
        held_len = held.parts[0].grid.size()[1] * held.voxel_size
        detail_len = detail.parts[0].grid.size()[1] * detail.voxel_size
        assert held_len == pytest.approx(detail_len)

    def test_detail_length_is_in_range(self, module: ModuleType) -> None:
        assert 48 <= module.build()[1].parts[0].grid.size()[1] <= 64

    def test_single_connected_mesh(self, module: ModuleType) -> None:
        for spec in module.build():
            assert len(spec.parts) == 1
            assert _is_connected(spec.parts[0].grid)

    def test_muzzle_marker_is_at_barrel_front(self, module: ModuleType) -> None:
        for spec in module.build():
            (muzzle,) = spec.markers
            lo, hi = spec.parts[0].grid.bounds()
            assert muzzle.name == "muzzle"
            assert muzzle.position[1] == lo[1] == 0
            assert lo[2] <= muzzle.position[2] <= hi[2] + 1

    def test_grip_pivot_is_in_lower_rear(self, module: ModuleType) -> None:
        for spec in module.build():
            part = spec.parts[0]
            lo, hi = part.grid.bounds()
            assert part.pivot[1] > (lo[1] + hi[1] + 1) / 2
            assert part.pivot[2] < (lo[2] + hi[2] + 1) / 2
