"""Project-wide build settings."""

from pathlib import Path

VOXEL_SIZE_M: float = 0.055
GRID_CELL_VOXELS: int = 16
PERSON_HEIGHT_VOXELS: int = 32
# High-detail weapons subdivide each character-scale voxel this many times,
# so both scales have the same real-world size.
WEAPON_DETAIL_FACTOR: int = 6

EXPORT_FORMATS: tuple[str, ...] = ("glb", "fbx")
PREVIEW_RESOLUTION_PX: int = 800

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
OUT_DIR: Path = PROJECT_ROOT / "out"
