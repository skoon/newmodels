"""Comprehensive test suite for all theme packets: Fantasy, Superhero, and Sci-Fi."""

from types import ModuleType

import pytest

from themes import get_theme
from themes.fantasy.templates.base_character import SKELETON
from voxelkit.config import (
    GRID_CELL_VOXELS,
    PERSON_HEIGHT_VOXELS,
    VOXEL_SIZE_M,
    WEAPON_DETAIL_FACTOR,
)
from voxelkit.grid import NEIGHBOR_OFFSETS, VoxelGrid, merge_grids
from voxelkit.model import ModelSpec, validate_spec
from voxelkit.palette import PaletteEntry, validate_palette
from voxelkit.theme import Theme

THEME_NAMES = ("fantasy", "superhero", "scifi")
THEMES = [get_theme(name) for name in THEME_NAMES]


def _module_id(module: ModuleType) -> str:
    return module.__name__.rsplit(".", 1)[-1]


def _emissive_keys(grid: VoxelGrid, palette: dict[str, PaletteEntry]) -> set[str]:
    return {key for key in grid.keys_used() if palette[key].emission > 0}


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


@pytest.mark.parametrize("theme", THEMES, ids=lambda t: t.name)
class TestThemeIntegrity:
    def test_palette_is_valid(self, theme: Theme) -> None:
        validate_palette(theme.palette)

    def test_spec_names_are_unique(self, theme: Theme) -> None:
        names = [spec.name for spec in theme.all_specs()]
        assert len(set(names)) == len(names)

    def test_specs_use_only_theme_palette_keys(self, theme: Theme) -> None:
        palette_keys = set(theme.palette.keys())
        for spec in theme.all_specs():
            validate_spec(spec)
            for part in spec.parts:
                assert len(part.grid) > 0
                assert part.grid.keys_used() <= palette_keys, f"{spec.name}/{part.name} used unmapped keys"


@pytest.mark.parametrize("theme", THEMES, ids=lambda t: t.name)
class TestThemePeople:
    def test_people_on_shared_skeleton(self, theme: Theme) -> None:
        for module in theme.people:
            (spec,) = module.build()
            assert spec.category == "people"
            assert {part.name for part in spec.parts} == SKELETON.keys()
            for part in spec.parts:
                pivot, parent = SKELETON[part.name]
                assert part.pivot == pivot
                assert part.parent == parent

    def test_people_stand_on_floor_at_person_height(self, theme: Theme) -> None:
        for module in theme.people:
            body = merge_grids([part.grid for part in module.build()[0].parts])
            lo, hi = body.bounds()
            assert lo[2] == 0, f"{module.__name__} must stand on floor (z=0)"
            assert hi[2] - lo[2] + 1 == PERSON_HEIGHT_VOXELS, f"{module.__name__} height violation"

    def test_people_are_centered(self, theme: Theme) -> None:
        for module in theme.people:
            body = merge_grids([part.grid for part in module.build()[0].parts])
            lo, hi = body.bounds()
            assert abs(lo[0] + hi[0]) <= 1

    def test_people_parts_never_overlap(self, theme: Theme) -> None:
        for module in theme.people:
            spec = module.build()[0]
            seen: set[tuple[int, int, int]] = set()
            for part in spec.parts:
                coords = set(pos for pos, _ in part.grid.items())
                assert not coords & seen, f"{spec.name}: parts overlap on {coords & seen}"
                seen |= coords

    def test_people_emissive_glow_is_subtle(self, theme: Theme) -> None:
        for module in theme.people:
            body = merge_grids([part.grid for part in module.build()[0].parts])
            emissives = sum(1 for _, k in body.items() if theme.palette[k].emission > 0)
            assert emissives / len(body) < 0.05, f"{module.__name__} glow exceeds 5%"


@pytest.mark.parametrize("theme", THEMES, ids=lambda t: t.name)
class TestThemeFurniture:
    def test_furniture_variants_match_power_state(self, theme: Theme) -> None:
        for module in theme.furniture:
            specs = module.build()
            base = _module_id(module)
            names = {spec.name for spec in specs}
            if _emissive_keys(specs[0].parts[0].grid, theme.palette):
                assert names == {f"{base}_{s}" for s in ("clean_on", "clean_off", "worn_on", "worn_off")}
            else:
                assert names == {f"{base}_clean", f"{base}_worn"}

    def test_furniture_fits_footprint_on_floor(self, theme: Theme) -> None:
        for module in theme.furniture:
            half_x = module.FOOTPRINT_CELLS[0] * GRID_CELL_VOXELS // 2
            half_y = module.FOOTPRINT_CELLS[1] * GRID_CELL_VOXELS // 2
            for spec in module.build():
                lo, hi = spec.parts[0].grid.bounds()
                assert lo[2] == 0, f"{spec.name} must rest on floor (z=0)"
                assert -half_x <= lo[0] and hi[0] < half_x, f"{spec.name} X bounds exceed footprint"
                assert -half_y <= lo[1] and hi[1] < half_y, f"{spec.name} Y bounds exceed footprint"

    def test_furniture_off_variants_do_not_glow(self, theme: Theme) -> None:
        for module in theme.furniture:
            for spec in module.build():
                glow = _emissive_keys(spec.parts[0].grid, theme.palette)
                assert (not glow) if spec.name.endswith("_off") else bool(glow or not spec.name.endswith("_on"))

    def test_furniture_worn_differs_from_clean(self, theme: Theme) -> None:
        for module in theme.furniture:
            specs = {spec.name: spec.parts[0].grid for spec in module.build()}
            clean = next(grid for name, grid in specs.items() if "_clean" in name)
            worn = next(grid for name, grid in specs.items() if "_worn" in name)
            assert dict(clean.items()) != dict(worn.items()), f"{module.__name__} worn identical to clean"


@pytest.mark.parametrize("theme", THEMES, ids=lambda t: t.name)
class TestThemeWeapons:
    def test_weapons_held_and_detail(self, theme: Theme) -> None:
        for module in theme.weapons:
            held, detail = module.build()
            assert held.name == _module_id(module)
            assert detail.name == f"{held.name}_detail"
            assert held.voxel_size == VOXEL_SIZE_M
            assert detail.voxel_size == pytest.approx(VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR)

    def test_weapons_same_real_length(self, theme: Theme) -> None:
        for module in theme.weapons:
            held, detail = module.build()
            held_len = held.parts[0].grid.size()[1] * held.voxel_size
            detail_len = detail.parts[0].grid.size()[1] * detail.voxel_size
            assert held_len == pytest.approx(detail_len)

    def test_weapons_detail_length_in_range(self, theme: Theme) -> None:
        for module in theme.weapons:
            assert 48 <= module.build()[1].parts[0].grid.size()[1] <= 64

    def test_weapons_single_connected_mesh(self, theme: Theme) -> None:
        for module in theme.weapons:
            for spec in module.build():
                assert len(spec.parts) == 1
                assert _is_connected(spec.parts[0].grid), f"{spec.name} mesh is not fully connected"

    def test_weapons_muzzle_marker_at_front(self, theme: Theme) -> None:
        for module in theme.weapons:
            for spec in module.build():
                (muzzle,) = spec.markers
                lo, hi = spec.parts[0].grid.bounds()
                assert muzzle.name == "muzzle"
                assert muzzle.position[1] == lo[1] == 0
                assert lo[2] <= muzzle.position[2] <= hi[2] + 1

    def test_weapons_grip_pivot_lower_rear(self, theme: Theme) -> None:
        for module in theme.weapons:
            for spec in module.build():
                part = spec.parts[0]
                lo, hi = part.grid.bounds()
                assert part.pivot[1] > (lo[1] + hi[1] + 1) / 2
                assert part.pivot[2] < (lo[2] + hi[2] + 1) / 2
