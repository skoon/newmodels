"""Tests for the Deep Space Sci-Fi theme packet and its 2x HD model catalog."""

from functools import lru_cache
from types import ModuleType

import pytest

from digest import spec_digest
from hd_models.common import footprint_half_extents
from hd_models.people import base_body as hd_base_body
from themes import get_theme
from themes.scifi.hd_models import registry as hd_registry
from themes.scifi.hd_models.furniture import airlock_bulkhead as hd_airlock_bulkhead
from themes.scifi.palette import PALETTE
from themes.scifi.templates.base_character import SKELETON
from voxelkit.config import (
    HD_CELL_VOXELS,
    HD_OUT_DIR,
    HD_VOXEL_SIZE_M,
    VOXEL_SIZE_M,
    WEAPON_DETAIL_FACTOR,
)
from voxelkit.glb import read_glb, summarise, validate_glb
from voxelkit.grid import NEIGHBOR_OFFSETS, VoxelGrid, merge_grids
from voxelkit.mesher import build_mesh
from voxelkit.model import ModelSpec, validate_spec
from voxelkit.palette import validate_palette

ALL_SCIFI_HD_SPECS = hd_registry.all_specs()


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


def _merged(spec: ModelSpec) -> VoxelGrid:
    return merge_grids([part.grid for part in spec.parts])


def _greedy_ratio(spec: ModelSpec) -> float:
    naive = sum(
        sum(part.grid.exposed_face_count(pos) for pos, _ in part.grid.items())
        for part in spec.parts
    )
    greedy = sum(len(build_mesh(part.grid, greedy=True).faces) for part in spec.parts)
    return greedy / naive


@lru_cache(maxsize=None)
def _cached_hd_build(module: ModuleType) -> tuple[ModelSpec, ...]:
    return tuple(module.build())


def _assert_no_buried_materials(spec: ModelSpec) -> None:
    for part in spec.parts:
        exposed = {
            key
            for pos, key in part.grid.items()
            if part.grid.exposed_face_count(pos) > 0
        }
        assert part.grid.keys_used() == exposed, (
            f"{spec.name}/{part.name} has buried keys: "
            f"{sorted(part.grid.keys_used() - exposed)}"
        )


def test_scifi_palette_is_valid() -> None:
    validate_palette(PALETTE)


def test_scifi_theme_exposes_hd_models() -> None:
    scifi = get_theme("scifi")
    hd_specs = scifi.all_hd_specs()
    assert len(hd_registry.PEOPLE) == 3
    assert len(hd_registry.FURNITURE) == 3
    assert len(hd_registry.WEAPONS) == 2
    assert len(ALL_SCIFI_HD_SPECS) == 19
    assert [s.name for s in hd_specs] == [s.name for s in ALL_SCIFI_HD_SPECS]


def test_scifi_hd_spec_names_are_unique() -> None:
    names = [spec.name for spec in ALL_SCIFI_HD_SPECS]
    assert len(set(names)) == len(names)


@pytest.mark.parametrize("spec", ALL_SCIFI_HD_SPECS, ids=lambda s: s.name)
def test_scifi_hd_spec_is_valid_greedy_and_unburied(spec: ModelSpec) -> None:
    validate_spec(spec)
    assert spec.greedy_mesh is True
    _assert_no_buried_materials(spec)
    for part in spec.parts:
        assert len(part.grid) > 0
        assert part.grid.keys_used() <= PALETTE.keys()


@pytest.mark.parametrize("module", hd_registry.PEOPLE, ids=_module_id)
class TestSciFiHDPeople:
    def test_builds_one_person_on_hd_skeleton(self, module: ModuleType) -> None:
        (spec,) = _cached_hd_build(module)
        assert spec.category == "people"
        assert spec.voxel_size == HD_VOXEL_SIZE_M
        assert {part.name for part in spec.parts} == hd_base_body.SKELETON.keys()
        for part in spec.parts:
            pivot, parent = hd_base_body.SKELETON[part.name]
            std_pivot, std_parent = SKELETON[part.name]
            assert part.pivot == pivot
            assert part.parent == parent == std_parent
            for axis in range(3):
                assert pivot[axis] * HD_VOXEL_SIZE_M == pytest.approx(
                    std_pivot[axis] * VOXEL_SIZE_M
                )

    def test_stands_on_floor_at_hd_person_height(self, module: ModuleType) -> None:
        body = _merged(_cached_hd_build(module)[0])
        lo, hi = body.bounds()
        assert lo[2] == 0
        assert hi[2] - lo[2] + 1 == hd_base_body.HD_PERSON_HEIGHT_VOXELS

    def test_is_centered_left_to_right(self, module: ModuleType) -> None:
        lo, hi = _merged(_cached_hd_build(module)[0]).bounds()
        assert lo[0] + hi[0] + 1 == 0

    def test_parts_do_not_overlap(self, module: ModuleType) -> None:
        parts = _cached_hd_build(module)[0].parts
        assert len(_merged(_cached_hd_build(module)[0])) == sum(len(part.grid) for part in parts)

    def test_pivots_sit_inside_or_on_their_part(self, module: ModuleType) -> None:
        for part in _cached_hd_build(module)[0].parts:
            lo, hi = part.grid.bounds()
            for axis in range(3):
                assert lo[axis] <= part.pivot[axis] <= hi[axis] + 1

    def test_emissive_glow_is_subtle(self, module: ModuleType) -> None:
        body = _merged(_cached_hd_build(module)[0])
        glowing = sum(1 for _, key in body.items() if PALETTE[key].emission > 0)
        assert 0 < glowing < len(body) * 0.05

    def test_greedy_meshing_reduces_quads(self, module: ModuleType) -> None:
        assert _greedy_ratio(_cached_hd_build(module)[0]) < 0.65

    def test_build_is_reproducible(self, module: ModuleType) -> None:
        first = [spec_digest(spec) for spec in _cached_hd_build(module)]
        assert first == [spec_digest(spec) for spec in module.build()]


@pytest.mark.parametrize("module", hd_registry.FURNITURE, ids=_module_id)
class TestSciFiHDFurniture:
    def test_variants_match_power_state(self, module: ModuleType) -> None:
        specs = _cached_hd_build(module)
        base = _module_id(module)
        names = {spec.name for spec in specs}
        if _emissive_keys(_merged(specs[0])):
            assert names == {f"{base}_{s}" for s in ("clean_on", "clean_off", "worn_on", "worn_off")}
        else:
            assert names == {f"{base}_clean", f"{base}_worn"}

    def test_grounded_inside_footprint(self, module: ModuleType) -> None:
        for spec in _cached_hd_build(module):
            half_x, half_y = footprint_half_extents(
                module.FOOTPRINT_CELLS, voxel_size=spec.voxel_size
            )
            lo, hi = _merged(spec).bounds()
            assert lo[2] == 0
            assert -half_x <= lo[0] and hi[0] < half_x
            assert -half_y <= lo[1] and hi[1] < half_y

    def test_off_variants_do_not_glow_and_on_variants_do(self, module: ModuleType) -> None:
        for spec in _cached_hd_build(module):
            glow = _emissive_keys(_merged(spec))
            if spec.name.endswith("_off"):
                assert not glow
            if spec.name.endswith("_on"):
                assert glow

    def test_worn_variant_is_stained_and_chipped(self, module: ModuleType) -> None:
        specs = {spec.name: _merged(spec) for spec in _cached_hd_build(module)}
        clean = next(grid for name, grid in specs.items() if "_clean" in name)
        worn = next(grid for name, grid in specs.items() if "_worn" in name)
        stains = set().union(*module.WEAR_RULES.stain_map.values())
        assert worn.keys_used() & stains
        assert len(worn) < len(clean)

    def test_greedy_meshing_significantly_reduces_quads(self, module: ModuleType) -> None:
        assert _greedy_ratio(_cached_hd_build(module)[0]) < 0.5

    def test_build_is_reproducible(self, module: ModuleType) -> None:
        first = [spec_digest(spec) for spec in _cached_hd_build(module)]
        assert first == [spec_digest(spec) for spec in module.build()]


def test_scifi_airlock_bulkhead_backs_onto_cell_edge() -> None:
    for spec in _cached_hd_build(hd_airlock_bulkhead):
        assert _merged(spec).bounds()[1][1] == HD_CELL_VOXELS // 2 - 1


@pytest.mark.parametrize("module", hd_registry.WEAPONS, ids=_module_id)
class TestSciFiHDWeapons:
    def test_builds_held_and_detail_versions(self, module: ModuleType) -> None:
        held, detail = _cached_hd_build(module)
        assert held.name == _module_id(module)
        assert detail.name == f"{held.name}_detail"
        assert held.voxel_size == HD_VOXEL_SIZE_M
        assert detail.voxel_size == pytest.approx(HD_VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR)

    def test_both_scales_have_same_real_length(self, module: ModuleType) -> None:
        held, detail = _cached_hd_build(module)
        held_len = held.parts[0].grid.size()[1] * held.voxel_size
        detail_len = detail.parts[0].grid.size()[1] * detail.voxel_size
        assert held_len == pytest.approx(detail_len)

    def test_detail_length_is_in_range(self, module: ModuleType) -> None:
        assert 96 <= _cached_hd_build(module)[1].parts[0].grid.size()[1] <= 128

    def test_single_connected_mesh(self, module: ModuleType) -> None:
        for spec in _cached_hd_build(module):
            assert len(spec.parts) == 1
            assert _is_connected(spec.parts[0].grid)

    def test_muzzle_marker_is_at_barrel_front(self, module: ModuleType) -> None:
        for spec in _cached_hd_build(module):
            (muzzle,) = spec.markers
            lo, hi = spec.parts[0].grid.bounds()
            assert muzzle.name == "muzzle"
            assert muzzle.position[1] == lo[1] == 0
            assert lo[2] <= muzzle.position[2] <= hi[2] + 1

    def test_grip_pivot_is_in_lower_rear(self, module: ModuleType) -> None:
        for spec in _cached_hd_build(module):
            part = spec.parts[0]
            lo, hi = part.grid.bounds()
            assert part.pivot[1] > (lo[1] + hi[1] + 1) / 2
            assert part.pivot[2] < (lo[2] + hi[2] + 1) / 2

    def test_greedy_meshing_reduces_quads(self, module: ModuleType) -> None:
        for spec in _cached_hd_build(module):
            assert _greedy_ratio(spec) < 0.6

    def test_build_is_reproducible(self, module: ModuleType) -> None:
        first = [spec_digest(spec) for spec in _cached_hd_build(module)]
        assert first == [spec_digest(spec) for spec in module.build()]


SCIFI_HD_OUT_DIR = HD_OUT_DIR / "scifi"
SCIFI_HD_SPECS: dict[str, ModelSpec] = {spec.name: spec for spec in ALL_SCIFI_HD_SPECS}
SCIFI_HD_EXPORTS = sorted(SCIFI_HD_OUT_DIR.glob("*/*.glb"))


@pytest.mark.skipif(
    not SCIFI_HD_EXPORTS, reason="no built scifi HD exports yet; run build_hd.py -- --theme scifi"
)
@pytest.mark.parametrize("path", SCIFI_HD_EXPORTS, ids=lambda p: p.stem)
def test_scifi_hd_export_is_a_loadable_glb(path) -> None:
    assert validate_glb(path) == []
    counts = summarise(read_glb(path))
    assert counts["vertices"] > 0
    assert counts["triangles"] > 0
    assert counts["materials"] > 0


@pytest.mark.skipif(
    not SCIFI_HD_EXPORTS, reason="no built scifi HD exports yet; run build_hd.py -- --theme scifi"
)
def test_every_registered_scifi_hd_spec_has_an_export() -> None:
    exported = {path.stem for path in SCIFI_HD_EXPORTS}
    assert set(SCIFI_HD_SPECS) - exported == set()
    assert exported - set(SCIFI_HD_SPECS) == set()


@pytest.mark.skipif(
    not SCIFI_HD_EXPORTS, reason="no built scifi HD exports yet; run build_hd.py -- --theme scifi"
)
@pytest.mark.parametrize("name", sorted(SCIFI_HD_SPECS))
def test_scifi_hd_export_matches_spec_parts_materials_and_extents(name: str) -> None:
    spec = SCIFI_HD_SPECS[name]
    glb = read_glb(SCIFI_HD_OUT_DIR / spec.category / f"{spec.name}.glb")
    assert len(glb.mesh_nodes) == len(spec.parts)
    assert {mesh["name"] for mesh in glb.meshes} == {part.name for part in spec.parts}

    palette_keys: set[str] = set()
    for part in spec.parts:
        palette_keys |= part.grid.keys_used()
    assert glb.material_names == palette_keys

    if spec.rig is not None:
        assert len(glb.skins) >= 1
        assert set(spec.rig.bone_names()) <= set(glb.skin_joint_names(0))
    else:
        assert glb.skins == []
    if spec.animations:
        assert sorted(glb.animation_names) == sorted(clip.name for clip in spec.animations)
    else:
        assert glb.animations == []

    parts = {part.name: part for part in spec.parts}
    for mesh in glb.meshes:
        lows = [float("inf")] * 3
        highs = [float("-inf")] * 3
        for primitive in mesh["primitives"]:
            accessor = glb.accessors[primitive["attributes"]["POSITION"]]
            lows = [min(low, value) for low, value in zip(lows, accessor["min"])]
            highs = [max(high, value) for high, value in zip(highs, accessor["max"])]
        extents = sorted(high - low for low, high in zip(lows, highs))
        lo, hi = parts[mesh["name"]].grid.bounds()
        expected = sorted((hi[axis] + 1 - lo[axis]) * spec.voxel_size for axis in range(3))
        assert [round(value, 5) for value in extents] == [
            round(value, 5) for value in expected
        ], mesh["name"]
