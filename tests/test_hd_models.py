"""Tests for the parallel high-detail / large-scale voxel workflow across all themes."""

from functools import lru_cache
from types import ModuleType

import pytest

from digest import spec_digest
from hd_models.common import footprint_half_extents, hd_variants, hd_wear_rules
from hd_models.people import base_body as hd_base_body
from models.vehicles.common import TYRE
from themes import all_themes, get_theme
from voxelkit.config import HD_OUT_DIR, HD_VOXEL_SIZE_M, WEAPON_DETAIL_FACTOR
from voxelkit.glb import read_glb, summarise, validate_glb
from voxelkit.grid import NEIGHBOR_OFFSETS, VoxelGrid, merge_grids
from voxelkit.mesher import build_mesh
from voxelkit.model import ModelSpec, validate_spec
from voxelkit.palette import PALETTE
from voxelkit.theme import Theme


@lru_cache(maxsize=None)
def _cached_build(module: ModuleType) -> tuple[ModelSpec, ...]:
    return tuple(module.build())


def _module_id(module: ModuleType) -> str:
    return module.__name__.rsplit(".", 1)[-1]


def _merged(spec: ModelSpec) -> VoxelGrid:
    return merge_grids([part.grid for part in spec.parts])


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


def _component_count(grid: VoxelGrid, keys: set[str], max_z: int = 1) -> int:
    cells = {pos for pos, key in grid.items() if key in keys and pos[2] <= max_z}
    seen: set[tuple[int, int, int]] = set()
    count = 0
    for start in cells:
        if start in seen:
            continue
        count += 1
        stack = [start]
        seen.add(start)
        while stack:
            x, y, z = stack.pop()
            for dx, dy, dz in NEIGHBOR_OFFSETS:
                nxt = (x + dx, y + dy, z + dz)
                if nxt in cells and nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
    return count


HD_THEMES: list[Theme] = [
    theme for theme in all_themes().values() if theme.all_specs() and theme.all_hd_specs()
]

ALL_HD_MODULES: list[tuple[Theme, ModuleType]] = [
    (theme, module)
    for theme in HD_THEMES
    for module in (
        *theme.hd_structures,
        *theme.hd_props,
        *theme.hd_furniture,
        *theme.hd_vehicles,
        *theme.hd_people,
        *theme.hd_weapons,
    )
]

ALL_HD_ENV_MODULES: list[tuple[Theme, ModuleType]] = [
    (theme, module)
    for theme in HD_THEMES
    for module in (*theme.hd_structures, *theme.hd_props, *theme.hd_furniture)
]

ALL_HD_PEOPLE_MODULES: list[tuple[Theme, ModuleType]] = [
    (theme, module)
    for theme in HD_THEMES
    for module in theme.hd_people
]

ALL_HD_VEHICLE_MODULES: list[tuple[Theme, ModuleType]] = [
    (theme, module)
    for theme in HD_THEMES
    for module in theme.hd_vehicles
]

ALL_HD_WEAPON_MODULES: list[tuple[Theme, ModuleType]] = [
    (theme, module)
    for theme in HD_THEMES
    for module in theme.hd_weapons
]

ALL_HD_SPECS: list[tuple[Theme, ModelSpec]] = [
    (theme, spec)
    for theme, module in ALL_HD_MODULES
    for spec in _cached_build(module)
]


def test_all_four_themes_expose_expected_hd_counts() -> None:
    cyberpunk = get_theme("cyberpunk")
    assert len(cyberpunk.hd_structures) == 2
    assert len(cyberpunk.hd_props) == 10
    assert len(cyberpunk.hd_furniture) == 22
    assert len(cyberpunk.hd_vehicles) == 5
    assert len(cyberpunk.hd_people) == 24
    assert len(cyberpunk.hd_weapons) == 4
    assert len(cyberpunk.all_hd_specs()) == len(cyberpunk.all_specs()) + 60  # 104 + 60 = 164

    fantasy = get_theme("fantasy")
    assert len(fantasy.hd_structures) == 2
    assert len(fantasy.hd_props) == 1
    assert len(fantasy.hd_furniture) == 4
    assert len(fantasy.hd_people) == 3
    assert len(fantasy.hd_weapons) == 2
    assert len(fantasy.hd_monsters) == 8
    assert len(fantasy.all_hd_specs()) == len(fantasy.all_specs()) + 20  # 19 + 20 = 39

    superhero = get_theme("superhero")
    assert len(superhero.hd_furniture) == 3
    assert len(superhero.hd_people) == 3
    assert len(superhero.hd_weapons) == 2
    assert len(superhero.all_hd_specs()) == len(superhero.all_specs())

    scifi = get_theme("scifi")
    assert len(scifi.hd_furniture) == 3
    assert len(scifi.hd_people) == 3
    assert len(scifi.hd_weapons) == 2
    assert len(scifi.all_hd_specs()) == len(scifi.all_specs())


@pytest.mark.parametrize(
    "theme,spec",
    ALL_HD_SPECS,
    ids=[f"{t.name}:{s.name}" for t, s in ALL_HD_SPECS],
)
def test_hd_spec_is_valid_greedy_and_uses_theme_palette(theme: Theme, spec: ModelSpec) -> None:
    validate_spec(spec)
    assert spec.greedy_mesh is True
    assert spec.voxel_size > 0
    palette_keys = set(theme.palette.keys())
    for part in spec.parts:
        assert len(part.grid) > 0
        assert part.grid.keys_used() <= palette_keys, (
            f"{theme.name}:{spec.name} used unknown keys {part.grid.keys_used() - palette_keys}"
        )


@pytest.mark.parametrize("theme", HD_THEMES, ids=lambda t: t.name)
def test_hd_spec_names_are_unique_per_theme(theme: Theme) -> None:
    names = [spec.name for spec in theme.all_hd_specs()]
    assert len(set(names)) == len(names)


@pytest.mark.parametrize(
    "theme,module",
    ALL_HD_ENV_MODULES,
    ids=[f"{t.name}:{_module_id(m)}" for t, m in ALL_HD_ENV_MODULES],
)
class TestHDStructuresPropsAndFurniture:
    def test_variants_match_power_state(self, theme: Theme, module: ModuleType) -> None:
        specs = _cached_build(module)
        base = _module_id(module)
        names = {spec.name for spec in specs}
        clean_grid = _merged(specs[0])
        powered = any(theme.palette[k].emission > 0 for k in clean_grid.keys_used())
        if powered:
            assert names == {f"{base}_{s}" for s in ("clean_on", "clean_off", "worn_on", "worn_off")}
        else:
            assert names == {f"{base}_clean", f"{base}_worn"}

    def test_grounded_inside_footprint(self, theme: Theme, module: ModuleType) -> None:
        for spec in _cached_build(module):
            half_x, half_y = footprint_half_extents(
                module.FOOTPRINT_CELLS, voxel_size=spec.voxel_size
            )
            lo, hi = _merged(spec).bounds()
            assert lo[2] == 0, f"{spec.name} must rest on floor z=0"
            assert -half_x <= lo[0] and hi[0] < half_x, f"{spec.name} exceeds X footprint"
            assert -half_y <= lo[1] and hi[1] < half_y, f"{spec.name} exceeds Y footprint"

    def test_off_variants_have_no_emissives_and_on_variants_do(
        self, theme: Theme, module: ModuleType
    ) -> None:
        for spec in _cached_build(module):
            glow = {k for k in _merged(spec).keys_used() if theme.palette[k].emission > 0}
            if spec.name.endswith("_off"):
                assert not glow
            if spec.name.endswith("_on"):
                assert glow

    def test_worn_variant_is_stained_and_chipped(
        self, theme: Theme, module: ModuleType
    ) -> None:
        specs = {spec.name: _merged(spec) for spec in _cached_build(module)}
        clean = next(grid for name, grid in specs.items() if "_clean" in name)
        worn = next(grid for name, grid in specs.items() if "_worn" in name)
        stains = set().union(*module.WEAR_RULES.stain_map.values())
        assert worn.keys_used() & stains
        assert len(worn) < len(clean)

    def test_greedy_meshing_significantly_reduces_quads(
        self, theme: Theme, module: ModuleType
    ) -> None:
        spec = _cached_build(module)[0]
        grid = spec.parts[0].grid
        naive_faces = sum(grid.exposed_face_count(pos) for pos, _ in grid.items())
        greedy_faces = len(build_mesh(grid, greedy=True).faces)
        assert greedy_faces < naive_faces * 0.5

    def test_build_is_reproducible(self, theme: Theme, module: ModuleType) -> None:
        first = [spec_digest(spec) for spec in _cached_build(module)]
        assert first == [spec_digest(spec) for spec in module.build()]


@pytest.mark.parametrize(
    "theme,module",
    ALL_HD_PEOPLE_MODULES,
    ids=[f"{t.name}:{_module_id(m)}" for t, m in ALL_HD_PEOPLE_MODULES],
)
class TestHDPeople:
    def test_builds_one_person_on_the_hd_skeleton(
        self, theme: Theme, module: ModuleType
    ) -> None:
        (spec,) = _cached_build(module)
        assert spec.category == "people"
        assert spec.greedy_mesh is True
        assert {part.name for part in spec.parts} == hd_base_body.SKELETON.keys()
        for part in spec.parts:
            pivot, parent = hd_base_body.SKELETON[part.name]
            assert part.pivot == pivot
            assert part.parent == parent

    def test_stands_on_floor_at_hd_person_height(
        self, theme: Theme, module: ModuleType
    ) -> None:
        body = _merged(_cached_build(module)[0])
        lo, hi = body.bounds()
        assert lo[2] == 0
        assert hi[2] - lo[2] + 1 == hd_base_body.HD_PERSON_HEIGHT_VOXELS

    def test_is_centered_left_to_right(self, theme: Theme, module: ModuleType) -> None:
        body = _merged(_cached_build(module)[0])
        lo, hi = body.bounds()
        if theme.name == "cyberpunk":
            assert lo[0] + hi[0] + 1 == 0
        else:
            assert abs(lo[0] + hi[0] + 1) <= 2

    def test_parts_do_not_overlap(self, theme: Theme, module: ModuleType) -> None:
        parts = _cached_build(module)[0].parts
        body = merge_grids([part.grid for part in parts])
        assert len(body) == sum(len(part.grid) for part in parts)

    def test_pivots_sit_inside_or_on_their_part(
        self, theme: Theme, module: ModuleType
    ) -> None:
        for part in _cached_build(module)[0].parts:
            lo, hi = part.grid.bounds()
            for axis in range(3):
                assert lo[axis] <= part.pivot[axis] <= hi[axis] + 1

    def test_has_subtle_emissive_glow(
        self, theme: Theme, module: ModuleType
    ) -> None:
        body = _merged(_cached_build(module)[0])
        glowing = sum(1 for _, key in body.items() if theme.palette[key].emission > 0)
        if theme.name == "cyberpunk":
            assert 0 < glowing < len(body) * 0.05
        else:
            assert 0 <= glowing < len(body) * 0.05


@pytest.mark.parametrize(
    "theme,module",
    ALL_HD_VEHICLE_MODULES,
    ids=[f"{t.name}:{_module_id(m)}" for t, m in ALL_HD_VEHICLE_MODULES],
)
class TestHDVehicles:
    def test_variants_match_power_state(self, theme: Theme, module: ModuleType) -> None:
        names = {spec.name for spec in _cached_build(module)}
        assert names == {
            f"{_module_id(module)}_{state}"
            for state in ("clean_on", "clean_off", "worn_on", "worn_off")
        }

    def test_fits_its_footprint_on_the_floor(
        self, theme: Theme, module: ModuleType
    ) -> None:
        for spec in _cached_build(module):
            half_x, half_y = footprint_half_extents(
                module.FOOTPRINT_CELLS, voxel_size=spec.voxel_size
            )
            lo, hi = _merged(spec).bounds()
            assert lo[2] == 0, "wheels must touch the floor"
            assert -half_x <= lo[0] and hi[0] < half_x
            assert -half_y <= lo[1] and hi[1] < half_y

    def test_each_wheel_is_its_own_part_pivoted_on_its_axle(
        self, theme: Theme, module: ModuleType
    ) -> None:
        for spec in _cached_build(module):
            tyres = [part for part in spec.parts if part.name.startswith("wheel_")]
            assert len(tyres) == module.WHEEL_COUNT
            assert {part.parent for part in tyres} == {"body"}
            for part in tyres:
                lo, hi = part.grid.bounds()
                centre = (
                    (lo[0] + hi[0] + 1) / 2,
                    (lo[1] + hi[1] + 1) / 2,
                    (lo[2] + hi[2] + 1) / 2,
                )
                assert part.pivot == centre
                assert lo[2] == 0

    def test_wheels_are_separate_contact_patches_and_never_overlap_body(
        self, theme: Theme, module: ModuleType
    ) -> None:
        for spec in _cached_build(module):
            body_coords = {pos for pos, _ in spec.part("body").grid.items()}
            tyres = [part.grid for part in spec.parts if part.name.startswith("wheel_")]
            assert sum(_component_count(g, {TYRE}) for g in tyres) == module.WHEEL_COUNT
            for tyre in tyres:
                assert not body_coords & {pos for pos, _ in tyre.items()}


@pytest.mark.parametrize(
    "theme,module",
    ALL_HD_WEAPON_MODULES,
    ids=[f"{t.name}:{_module_id(m)}" for t, m in ALL_HD_WEAPON_MODULES],
)
class TestHDWeapons:
    def test_builds_held_and_detail_versions(
        self, theme: Theme, module: ModuleType
    ) -> None:
        held, detail = _cached_build(module)
        assert held.name == _module_id(module)
        assert detail.name == f"{held.name}_detail"
        assert held.voxel_size == pytest.approx(HD_VOXEL_SIZE_M)
        assert detail.voxel_size == pytest.approx(HD_VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR)

    def test_both_scales_have_same_real_length_and_hd_detail_span(
        self, theme: Theme, module: ModuleType
    ) -> None:
        held, detail = _cached_build(module)
        held_len = held.parts[0].grid.size()[1] * held.voxel_size
        detail_len = detail.parts[0].grid.size()[1] * detail.voxel_size
        assert held_len == pytest.approx(detail_len)
        assert 96 <= detail.parts[0].grid.size()[1] <= 128

    def test_single_connected_mesh_with_front_muzzle_and_rear_grip(
        self, theme: Theme, module: ModuleType
    ) -> None:
        for spec in _cached_build(module):
            assert len(spec.parts) == 1
            part = spec.parts[0]
            assert _is_connected(part.grid)
            (muzzle,) = spec.markers
            lo, hi = part.grid.bounds()
            assert muzzle.name == "muzzle"
            assert muzzle.position[1] == lo[1] == 0
            assert lo[2] <= muzzle.position[2] <= hi[2] + 1
            assert part.pivot[1] > (lo[1] + hi[1] + 1) / 2
            assert part.pivot[2] < (lo[2] + hi[2] + 1) / 2


def test_hd_variants_supports_multi_part_models() -> None:
    base = VoxelGrid()
    base.fill_box((0, 0, 0), (7, 7, 3), "steel")
    top = VoxelGrid()
    top.fill_box((2, 2, 4), (5, 5, 7), "vend_body")
    top.set((2, 2, 7), "neon_cyan")

    rules = hd_wear_rules({"steel": ("rust",), "vend_body": ("grime",)}, stain_count=4)
    specs = hd_variants(
        "tower",
        "structures",
        {"base": base, "top": top},
        rules,
        pivots={"base": (0.0, 0.0, 0.0), "top": (4.0, 4.0, 4.0)},
        parents={"top": "base"},
    )
    assert [s.name for s in specs] == [
        "tower_clean_on",
        "tower_clean_off",
        "tower_worn_on",
        "tower_worn_off",
    ]
    assert all(s.voxel_size == HD_VOXEL_SIZE_M and s.greedy_mesh for s in specs)
    assert specs[0].part("top").parent == "base"
    assert not any(
        PALETTE[k].emission > 0 for k in _merged(specs[1]).keys_used()
    )


HD_EXPORTS = sorted([*HD_OUT_DIR.glob("*/*.glb"), *HD_OUT_DIR.glob("*/*/*.glb")])


@pytest.mark.skipif(not HD_EXPORTS, reason="no built HD exports yet; run scripts/build_hd.py")
@pytest.mark.parametrize(
    "path",
    HD_EXPORTS,
    ids=lambda p: str(p.relative_to(HD_OUT_DIR)),
)
def test_hd_export_is_a_loadable_glb(path) -> None:
    assert validate_glb(path) == []
    counts = summarise(read_glb(path))
    assert counts["vertices"] > 0
    assert counts["triangles"] > 0
    assert counts["materials"] > 0


@pytest.mark.skipif(not HD_EXPORTS, reason="no built HD exports yet; run scripts/build_hd.py")
def test_built_hd_rigged_exports_carry_full_skeleton_skins() -> None:
    from themes import all_themes

    for theme_name, theme in all_themes().items():
        theme_dir = HD_OUT_DIR if theme_name == "cyberpunk" else HD_OUT_DIR / theme_name
        for spec in theme.all_hd_specs():
            path = theme_dir / spec.category / f"{spec.name}.glb"
            if not path.exists():
                continue
            glb = read_glb(path)
            if spec.rig is not None:
                assert len(glb.skins) >= 1, f"{path} missing glTF skin"
                assert set(spec.rig.bone_names()) <= set(glb.skin_joint_names(0)), (
                    f"{path} missing bones: {set(spec.rig.bone_names()) - set(glb.skin_joint_names(0))}"
                )
            else:
                assert glb.skins == [], f"{path} unexpectedly has skin"
            if spec.animations:
                assert sorted(glb.animation_names) == sorted(
                    clip.name for clip in spec.animations
                ), f"{path} animation mismatch"
            else:
                assert glb.animations == [], f"{path} unexpectedly has animations"
