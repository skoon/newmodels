"""Tests for the parallel high-detail / large-scale voxel workflow."""

from functools import lru_cache
from types import ModuleType

import pytest

from digest import spec_digest
from hd_models import registry as hd_registry
from hd_models.common import footprint_half_extents, hd_variants, hd_wear_rules
from themes import all_themes, get_theme
from voxelkit.config import HD_OUT_DIR, HD_VOXEL_SIZE_M
from voxelkit.glb import read_glb, summarise, validate_glb
from voxelkit.grid import VoxelGrid, merge_grids
from voxelkit.mesher import build_mesh
from voxelkit.model import ModelSpec, validate_spec
from voxelkit.palette import PALETTE

HD_THEMES = [theme for theme in all_themes().values() if theme.all_hd_specs()]
ALL_HD_SPECS = [
    (theme, spec)
    for theme in HD_THEMES
    for spec in theme.all_hd_specs()
]


def _module_id(module: ModuleType) -> str:
    return module.__name__.rsplit(".", 1)[-1]


def _merged(spec: ModelSpec) -> VoxelGrid:
    return merge_grids([part.grid for part in spec.parts])


def test_cyberpunk_theme_exposes_hd_models() -> None:
    cyberpunk = get_theme("cyberpunk")
    hd_specs = cyberpunk.all_hd_specs()
    assert hd_specs
    assert [s.name for s in hd_specs] == [s.name for s in hd_registry.all_specs()]


@pytest.mark.parametrize(
    "theme,spec",
    ALL_HD_SPECS,
    ids=[f"{t.name}:{s.name}" for t, s in ALL_HD_SPECS],
)
def test_hd_spec_is_valid_greedy_and_uses_theme_palette(theme, spec: ModelSpec) -> None:
    validate_spec(spec)
    assert spec.greedy_mesh is True
    assert spec.voxel_size > 0
    for part in spec.parts:
        assert len(part.grid) > 0
        assert part.grid.keys_used() <= set(theme.palette.keys())


@pytest.mark.parametrize("theme", HD_THEMES, ids=lambda t: t.name)
def test_hd_spec_names_are_unique_per_theme(theme) -> None:
    names = [spec.name for spec in theme.all_hd_specs()]
    assert len(set(names)) == len(names)


@lru_cache(maxsize=None)
def _cached_build(module: ModuleType) -> tuple[ModelSpec, ...]:
    return tuple(module.build())


@pytest.mark.parametrize(
    "module",
    hd_registry.STRUCTURES,
    ids=_module_id,
)
class TestHDStructures:
    def test_variants_match_power_state(self, module: ModuleType) -> None:
        specs = _cached_build(module)
        base = _module_id(module)
        names = {spec.name for spec in specs}
        clean_grid = _merged(specs[0])
        powered = any(PALETTE[k].emission > 0 for k in clean_grid.keys_used())
        if powered:
            assert names == {f"{base}_{s}" for s in ("clean_on", "clean_off", "worn_on", "worn_off")}
        else:
            assert names == {f"{base}_clean", f"{base}_worn"}

    def test_grounded_inside_footprint(self, module: ModuleType) -> None:
        for spec in _cached_build(module):
            half_x, half_y = footprint_half_extents(
                module.FOOTPRINT_CELLS, voxel_size=spec.voxel_size
            )
            lo, hi = _merged(spec).bounds()
            assert lo[2] == 0, f"{spec.name} must rest on floor z=0"
            assert -half_x <= lo[0] and hi[0] < half_x, f"{spec.name} exceeds X footprint"
            assert -half_y <= lo[1] and hi[1] < half_y, f"{spec.name} exceeds Y footprint"

    def test_off_variants_have_no_emissives_and_on_variants_do(self, module: ModuleType) -> None:
        for spec in _cached_build(module):
            glow = {k for k in _merged(spec).keys_used() if PALETTE[k].emission > 0}
            if spec.name.endswith("_off"):
                assert not glow
            if spec.name.endswith("_on"):
                assert glow

    def test_worn_variant_is_stained_and_chipped(self, module: ModuleType) -> None:
        specs = {spec.name: _merged(spec) for spec in _cached_build(module)}
        clean = next(grid for name, grid in specs.items() if "_clean" in name)
        worn = next(grid for name, grid in specs.items() if "_worn" in name)
        stains = set().union(*module.WEAR_RULES.stain_map.values())
        assert worn.keys_used() & stains
        assert len(worn) < len(clean)

    def test_greedy_meshing_significantly_reduces_quads(self, module: ModuleType) -> None:
        spec = _cached_build(module)[0]
        grid = spec.parts[0].grid
        naive_faces = sum(grid.exposed_face_count(pos) for pos, _ in grid.items())
        greedy_faces = len(build_mesh(grid, greedy=True).faces)
        assert greedy_faces < naive_faces * 0.5

    def test_build_is_reproducible(self, module: ModuleType) -> None:
        first = [spec_digest(spec) for spec in _cached_build(module)]
        assert first == [spec_digest(spec) for spec in module.build()]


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


HD_EXPORTS = sorted(HD_OUT_DIR.glob("*/*.glb"))


@pytest.mark.skipif(not HD_EXPORTS, reason="no built HD exports yet; run scripts/build_hd.py")
@pytest.mark.parametrize("path", HD_EXPORTS, ids=lambda p: p.stem)
def test_hd_export_is_a_loadable_glb(path) -> None:
    assert validate_glb(path) == []
    counts = summarise(read_glb(path))
    assert counts["vertices"] > 0
    assert counts["triangles"] > 0
    assert counts["materials"] > 0
