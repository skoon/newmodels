"""Project-wide build settings."""

from pathlib import Path

VOXEL_SIZE_M: float = 0.055
GRID_CELL_VOXELS: int = 16
PERSON_HEIGHT_VOXELS: int = 32
# High-detail weapons subdivide each character-scale voxel this many times,
# so both scales have the same real-world size.
WEAPON_DETAIL_FACTOR: int = 6

# High-detail / large-scale workflow defaults: 2x linear resolution (2.75 cm/voxel)
# so 32 HD voxels match the exact same 0.88 m world grid cell as 16 standard voxels.
HD_DETAIL_FACTOR: int = 2
HD_VOXEL_SIZE_M: float = VOXEL_SIZE_M / HD_DETAIL_FACTOR
HD_CELL_VOXELS: int = GRID_CELL_VOXELS * HD_DETAIL_FACTOR

EXPORT_FORMATS: tuple[str, ...] = ("glb", "fbx")
PREVIEW_RESOLUTION_PX: int = 800
HD_PREVIEW_RESOLUTION_PX: int = 1024

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
OUT_DIR: Path = PROJECT_ROOT / "out"
HD_OUT_DIR: Path = OUT_DIR / "hd"
