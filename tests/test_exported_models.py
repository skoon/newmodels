"""Checks on the files the build actually exported, not just on the voxel grids.

These are the import-facing tests: every registered spec must have a GLB, the
file must survive a loader-grade structural check, and the meshes inside it must
line up with the parts and palette keys that produced it.
"""

import pytest

from models.registry import all_specs
from voxelkit.config import OUT_DIR
from voxelkit.glb import read_glb, summarise, validate_glb
from voxelkit.model import ModelSpec

SPECS: dict[str, ModelSpec] = {spec.name: spec for spec in all_specs()}
EXPORTS = sorted(OUT_DIR.glob("*/*.glb"))

pytestmark = pytest.mark.skipif(
    not EXPORTS, reason="no built exports yet; run scripts/build_all.py"
)


def _export_path(spec: ModelSpec):
    return OUT_DIR / spec.category / f"{spec.name}.glb"


def _part_extents(part, voxel_size: float) -> list[float]:
    lo, hi = part.grid.bounds()
    return sorted((hi[axis] + 1 - lo[axis]) * voxel_size for axis in range(3))


@pytest.mark.parametrize("path", EXPORTS, ids=lambda path: path.stem)
def test_export_is_a_loadable_glb(path) -> None:
    assert validate_glb(path) == []
    counts = summarise(read_glb(path))
    assert counts["vertices"] > 0
    assert counts["triangles"] > 0
    assert counts["materials"] > 0


def test_every_registered_spec_has_an_export() -> None:
    exported = {path.stem for path in EXPORTS}
    assert set(SPECS) - exported == set(), "specs with no GLB in out/"
    assert exported - set(SPECS) == set(), "GLBs left behind by a removed spec"


@pytest.mark.parametrize("name", sorted(SPECS))
def test_export_matches_the_model_it_came_from(name: str) -> None:
    spec = SPECS[name]
    glb = read_glb(_export_path(spec))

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


@pytest.mark.parametrize("name", sorted(SPECS))
def test_exported_meshes_keep_the_voxel_scale(name: str) -> None:
    spec = SPECS[name]
    glb = read_glb(_export_path(spec))
    parts = {part.name: part for part in spec.parts}

    for mesh in glb.meshes:
        # one primitive per material, so the mesh bounds are the union of them
        lows = [float("inf")] * 3
        highs = [float("-inf")] * 3
        for primitive in mesh["primitives"]:
            accessor = glb.accessors[primitive["attributes"]["POSITION"]]
            lows = [min(low, value) for low, value in zip(lows, accessor["min"])]
            highs = [max(high, value) for high, value in zip(highs, accessor["max"])]
        extents = sorted(high - low for low, high in zip(lows, highs))
        expected = _part_extents(parts[mesh["name"]], spec.voxel_size)
        # extents are compared as a sorted triple so glTF's Y-up axis swap is a non-issue
        assert [round(value, 5) for value in extents] == [
            round(value, 5) for value in expected
        ], mesh["name"]
