"""Engine-agnostic description of a model: rigid voxel parts, pivots and markers."""

from dataclasses import dataclass

from voxelkit.animation import AnimationClip, validate_clip
from voxelkit.config import VOXEL_SIZE_M
from voxelkit.grid import VoxelGrid
from voxelkit.rig import RigSpec, validate_rig

Vec3 = tuple[float, float, float]


@dataclass(frozen=True)
class Part:
    """A rigid mesh. Grid and pivot are in model voxel space; pivot becomes the object origin."""

    name: str
    grid: VoxelGrid
    pivot: Vec3 = (0.0, 0.0, 0.0)
    parent: str | None = None


@dataclass(frozen=True)
class Marker:
    """An empty attachment point, e.g. a muzzle, in model voxel space."""

    name: str
    position: Vec3
    parent: str | None = None


@dataclass(frozen=True)
class ModelSpec:
    name: str
    category: str
    parts: tuple[Part, ...]
    markers: tuple[Marker, ...] = ()
    voxel_size: float = VOXEL_SIZE_M
    # direction from the model toward the preview camera
    preview_dir: Vec3 = (0.8, -1.0, 0.6)
    # when True, adjacent coplanar same-material faces are merged into larger quads
    greedy_mesh: bool = False
    rig: RigSpec | None = None
    animations: tuple[AnimationClip, ...] = ()

    def part(self, name: str) -> Part:
        for part in self.parts:
            if part.name == name:
                return part
        raise KeyError(f"{self.name} has no part {name!r}")


def validate_spec(spec: ModelSpec) -> None:
    names = [part.name for part in spec.parts]
    if not names:
        raise ValueError(f"{spec.name} has no parts")
    if len(set(names)) != len(names):
        raise ValueError(f"{spec.name} has duplicate part names")
    for item in (*spec.parts, *spec.markers):
        if item.parent is not None and item.parent not in names:
            raise ValueError(f"{spec.name}: {item.name} has unknown parent {item.parent!r}")
    if spec.rig is not None:
        validate_rig(spec.rig, names)
    if spec.animations:
        if spec.rig is None:
            raise ValueError(f"{spec.name}: animations require a rig")
        clip_names = [clip.name for clip in spec.animations]
        if len(set(clip_names)) != len(clip_names):
            raise ValueError(f"{spec.name}: duplicate animation clip names")
        for clip in spec.animations:
            validate_clip(clip, spec.rig)
