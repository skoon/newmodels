"""Per-model metadata and the JSON manifest that Unity reads next to each export."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from voxelkit.model import ModelSpec, Vec3
from voxelkit.palette import PaletteEntry

MANIFEST_VERSION = 1
HUMANOID_PARTS: tuple[str, ...] = (
    "pelvis", "torso", "head",
    "arm_l", "arm_r", "forearm_l", "forearm_r",
    "leg_l", "leg_r", "shin_l", "shin_r",
)

ACTS = frozenset({"station", "derelict", "planet", "shared"})
CATEGORIES = frozenset({"tiles", "props", "characters", "enemies", "weapons", "items"})
RIGS = frozenset(
    {"humanoid", "quadruped", "multileg", "hover", "turret", "mech", "door", "readout", "drone", "wheeled", "alien", "swarm"}
)
SIDES = frozenset({"+X", "-X", "+Y", "-Y"})
MOUNTS = frozenset({"floor", "wall"})


@dataclass(frozen=True)
class LightSpec:
    marker: str
    color_hex: str
    intensity: float
    range_m: float


@dataclass(frozen=True)
class AssetInfo:
    id: str
    act: str
    category: str
    footprint_cells: tuple[int, int] | None = None
    rig: str | None = None
    connects: tuple[str, ...] = ()
    lights: tuple[LightSpec, ...] = ()
    mount: str = "floor"

    def __post_init__(self) -> None:
        if self.act not in ACTS:
            raise ValueError(f"{self.id}: act {self.act!r} not in {sorted(ACTS)}")
        if self.category not in CATEGORIES:
            raise ValueError(f"{self.id}: category {self.category!r} not in {sorted(CATEGORIES)}")
        if self.rig is not None and self.rig not in RIGS:
            raise ValueError(f"{self.id}: rig {self.rig!r} not in {sorted(RIGS)}")
        bad_sides = set(self.connects) - SIDES
        if bad_sides:
            raise ValueError(f"{self.id}: connects has invalid sides {sorted(bad_sides)}")
        if self.mount not in MOUNTS:
            raise ValueError(f"{self.id}: mount {self.mount!r} not in {sorted(MOUNTS)}")


def variant_suffix(spec_name: str, base_id: str) -> str:
    """Return the variant part of a spec name, e.g. ``"worn_on"``; ``""`` for the bare id."""
    if spec_name == base_id:
        return ""
    if not spec_name.startswith(f"{base_id}_"):
        raise ValueError(f"spec {spec_name!r} does not belong to asset {base_id!r}")
    return spec_name[len(base_id) + 1 :]


def _origin(spec: ModelSpec) -> Vec3:
    # a single-part model is exported with its pivot at the origin (see blender_build)
    return spec.parts[0].pivot if len(spec.parts) == 1 else (0.0, 0.0, 0.0)


def _metres(position: Vec3, origin: Vec3, voxel_size: float) -> list[float]:
    return [round((position[i] - origin[i]) * voxel_size, 6) for i in range(3)]


def _voxel_bounds(spec: ModelSpec) -> tuple[tuple[int, ...], tuple[int, ...]]:
    lows, highs = zip(*(part.grid.bounds() for part in spec.parts))
    return tuple(min(axis) for axis in zip(*lows)), tuple(max(axis) for axis in zip(*highs))


def _check_footprint(spec: ModelSpec, info: AssetInfo, origin: Vec3, cell_voxels: int) -> None:
    if info.footprint_cells is None:
        return
    lo, hi = _voxel_bounds(spec)
    for axis, cells in enumerate(info.footprint_cells):
        half = cells * cell_voxels / 2
        if lo[axis] - origin[axis] < -half or hi[axis] + 1 - origin[axis] > half:
            raise ValueError(
                f"{spec.name}: axis {'xy'[axis]} spans {lo[axis]}..{hi[axis]}, "
                f"outside its {info.footprint_cells} footprint (+/-{half:g} voxels)"
            )


def _check_parts(spec: ModelSpec, info: AssetInfo) -> None:
    if info.rig != "humanoid":
        return
    missing = [name for name in HUMANOID_PARTS if name not in {p.name for p in spec.parts}]
    if missing:
        raise ValueError(f"{spec.name}: humanoid rig is missing parts {missing}")


def _check_lights(spec: ModelSpec, info: AssetInfo) -> None:
    marker_names = {m.name for m in spec.markers}
    for light in info.lights:
        if light.marker not in marker_names:
            raise ValueError(f"{spec.name}: light marker {light.marker!r} is not a marker of the spec")


def build_manifest(
    spec: ModelSpec,
    info: AssetInfo,
    palette: Mapping[str, PaletteEntry],
    *,
    theme: str,
    level_cell_voxels: int = 64,
) -> dict[str, Any]:
    """Describe one exported variant for Unity: placement, rig parts, markers and lights."""
    if spec.category != info.category:
        raise ValueError(f"{spec.name}: spec category {spec.category!r} != asset category {info.category!r}")
    origin = _origin(spec)
    _check_footprint(spec, info, origin, level_cell_voxels)
    _check_parts(spec, info)
    _check_lights(spec, info)
    lo, hi = _voxel_bounds(spec)
    vs = spec.voxel_size
    keys = {key for part in spec.parts for key in part.grid.keys_used()}
    return {
        "manifest_version": MANIFEST_VERSION,
        "id": spec.name,
        "base_id": info.id,
        "variant": variant_suffix(spec.name, info.id),
        "theme": theme,
        "act": info.act,
        "category": info.category,
        "rig": info.rig,
        "footprint_cells": list(info.footprint_cells) if info.footprint_cells else None,
        "connects": list(info.connects),
        "mount": info.mount,
        "forward_axis": "-Y",
        "up_axis": "Z",
        "voxel_size_m": vs,
        "bounds_m": {
            "min": _metres(tuple(float(v) for v in lo), origin, vs),
            "max": _metres(tuple(float(v + 1) for v in hi), origin, vs),
        },
        "parts": [
            {"name": p.name, "parent": p.parent, "pivot_m": _metres(p.pivot, origin, vs)}
            for p in spec.parts
        ],
        "markers": [
            {"name": m.name, "parent": m.parent, "position_m": _metres(m.position, origin, vs)}
            for m in spec.markers
        ],
        "lights": [
            {"marker": l.marker, "color": l.color_hex, "intensity": l.intensity, "range_m": l.range_m}
            for l in info.lights
        ],
        "emissive_keys": sorted(k for k in keys if palette[k].emission > 0),
        "files": {"fbx": f"{spec.name}.fbx", "glb": f"{spec.name}.glb"},
    }


def manifest_path(out_dir: Path, spec: ModelSpec) -> Path:
    return out_dir / spec.category / f"{spec.name}.manifest.json"


def write_manifest(path: Path, data: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
